#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MAFLYA Cloudflare IP 本地网络优选工具（Windows / macOS / Linux）

在用户自己的电脑上运行，TCP 连接直接绑定候选 IP，同时保留 speed.cloudflare.com 的 HTTPS Host / TLS SNI。
仅使用 Python 标准库，不需要管理员权限、curl、requests 或第三方依赖。
"""
import csv
import datetime
import http.client
import ipaddress
import os
import socket
import ssl
import sys
import time
import urllib.request
from collections import defaultdict

HOST = 'speed.cloudflare.com'
PATH = '/__down?bytes=99999999'
TEST_BYTES = 99999999
TIMEOUT = 25
CONNECT_TIMEOUT = 6
SPEED_WINDOW_SECONDS = 10
MAX_TEST_BYTES = 200 * 1024 * 1024
MIN_MBPS = 3.0
TOP_PER_REGION = 30


def stamp():
    return datetime.datetime.now().astimezone().strftime('%Y-%m-%d %H:%M:%S %Z')


def normalize_region(value):
    value = (value or 'UN').strip().upper()
    allowed = {'HK','SG','JP','KR','TW','US','CA','GB','DE','FR','NL','AU','IN','ID','MY','TH','VN','PH','BR','AR','MX','TR','RU','PL','CH','SE','FI','NO','IT','ES'}
    return value if value in allowed else 'UN'


def parse_source(text, default_region='UN'):
    out = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith(';') or line.startswith('//'):
            continue
        if line.startswith('#'):
            continue
        region = normalize_region(default_region)
        # IP#HK / IP|HK / IP,HK / HK,IP / HK|IP / HK IP
        import re
        m = re.match(r'^(.*?)\s*(?:#|\||,)\s*([A-Za-z]{2})$', line)
        if m:
            line, region = m.group(1).strip(), normalize_region(m.group(2))
        else:
            m = re.match(r'^([A-Za-z]{2})\s*(?:\||,)\s*(.+)$', line) or re.match(r'^([A-Za-z]{2})\s+(.+)$', line)
            if m:
                try:
                    ipaddress.ip_address(m.group(2).split('/')[0])
                    region, line = normalize_region(m.group(1)), m.group(2).strip()
                except ValueError:
                    pass
        line = line.split('#', 1)[0].strip()
        
        if line.startswith('https://'):
            line = line[8:]
        elif line.startswith('http://'):
            line = line[7:]
        line = line.split(':')[0].strip()
        try:
            if '/' in line:
                network = ipaddress.ip_network(line, strict=False)
                if network.version != 4:
                    continue
                candidates = list(network.hosts())[:256]
            else:
                candidates = [ipaddress.ip_address(line)]
            for candidate in candidates:
                if candidate.version == 4 and candidate.is_global:
                    out.append((str(candidate), region))
        except ValueError:
            continue
    return out[:512]


def fetch_sources():
    print('\n请输入 Cloudflare IP TXT 来源。格式：地区代码=URL，例如 HK=https://example.com/hk.txt')
    print('可输入多个来源；直接回车结束。来源必须能从你的电脑直接访问。\n')
    sources = []
    while True:
        line = input('来源> ').strip()
        if not line:
            break
        if '=' in line:
            region, url = line.split('=', 1)
            region, url = normalize_region(region), url.strip()
        else:
            region, url = 'UN', line
        if not url.startswith(('https://', 'http://')):
            print('忽略：来源必须以 http:// 或 https:// 开头。')
            continue
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'MAFLYA-CF-Local/1.0'})
            with urllib.request.urlopen(req, timeout=20) as response:
                body = response.read(2 * 1024 * 1024).decode('utf-8', 'replace')
            entries = parse_source(body, region)
            print('  读取到 {} 个有效公网 IPv4'.format(len(entries)))
            sources.extend(entries)
        except Exception as exc:
            print('  来源读取失败：{}'.format(exc))
    dedup = {}
    for ip, region in sources:
        if ip not in dedup or dedup[ip] == 'UN':
            dedup[ip] = region
    return [(ip, region) for ip, region in dedup.items()]


class BoundHTTPSConnection(http.client.HTTPSConnection):
    def __init__(self, ip, host, timeout):
        self.target_ip = ip
        self.connect_ms = None
        self.tls_ms = None
        self._started = time.perf_counter()
        context = ssl.create_default_context()
        super().__init__(host, 443, timeout=timeout, context=context)

    def connect(self):
        sock = socket.create_connection((self.target_ip, self.port), timeout=CONNECT_TIMEOUT)
        self.connect_ms = (time.perf_counter() - self._started) * 1000
        self.sock = self._context.wrap_socket(sock, server_hostname=self.host)
        self.tls_ms = (time.perf_counter() - self._started) * 1000


def test_one(ip, region, round_name):
    started = time.perf_counter()
    result = {'ip': ip, 'region': region, 'round': round_name, 'status': 0, 'bytes': 0,
              'ratio': 0.0, 'speed_mbps': 0.0, 'connect_ms': None, 'tls_ms': None,
              'ttfb_ms': None, 'total_ms': 0.0, 'error': ''}
    conn = None
    try:
        conn = BoundHTTPSConnection(ip, HOST, TIMEOUT)
        conn.request('GET', PATH, headers={
            'User-Agent': 'MAFLYA-CF-Local/1.0',
            'Accept-Encoding': 'identity',
            'Cache-Control': 'no-cache'
        })
        response = conn.getresponse()
        result['status'] = response.status
        result['connect_ms'] = conn.connect_ms
        result['tls_ms'] = conn.tls_ms
        result['ttfb_ms'] = (time.perf_counter() - started) * 1000
        if response.status != 200:
            result['error'] = 'HTTP {}'.format(response.status)
        else:
            # CFData-WEB 风格的持续流采样：最多 10 秒或 200MB，不要求下载完整文件。
            deadline = time.perf_counter() + SPEED_WINDOW_SECONDS
            if conn.sock is not None:
                conn.sock.settimeout(2.0)
            while time.perf_counter() < deadline and result['bytes'] < MAX_TEST_BYTES:
                try:
                    chunk = response.read1(65536)
                except socket.timeout:
                    result['error'] = '下载数据读取超时'
                    break
                if not chunk:
                    break
                result['bytes'] += len(chunk)
        result['total_ms'] = max(1.0, (time.perf_counter() - started) * 1000)
        result['ratio'] = min(1.0, result['bytes'] / float(TEST_BYTES))
        result['speed_mbps'] = result['bytes'] * 8 / (result['total_ms'] / 1000.0) / 1000000.0
    except Exception as exc:
        result['total_ms'] = max(1.0, (time.perf_counter() - started) * 1000)
        result['error'] = str(exc)[:240]
        if conn is not None:
            result['connect_ms'] = conn.connect_ms
            result['tls_ms'] = conn.tls_ms
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass
    return result

def passes(row):
    return row['status'] == 200 and row['speed_mbps'] >= MIN_MBPS


def main():
    print('MAFLYA Cloudflare IP 本地网络优选')
    print('测试位置：本机当前网络 / ISP；目标：{}{}'.format(HOST, PATH))
    print('规则：候选 IP 直连 HTTPS 持续下载最多 {} 秒；两轮 HTTP 200 且速度均 >= {:.1f} Mbps；每地区首轮前 {} 名复测。'.format(SPEED_WINDOW_SECONDS, MIN_MBPS, TOP_PER_REGION))
    pairs = fetch_sources()
    if not pairs:
        print('\n没有取得 IP。请检查 TXT 来源是否可访问，以及内容是否为公网 IPv4 / CIDR 列表。')
        input('按回车退出...')
        return 2
    print('\n本地网络开始首轮测试：{} 个 IP'.format(len(pairs)))
    initial = []
    for i, (ip, region) in enumerate(pairs, 1):
        row = test_one(ip, region, 'initial')
        initial.append(row)
        print('[{}/{}] {} {} {:.2f} Mbps HTTP {} {}'.format(i, len(pairs), region, ip, row['speed_mbps'], row['status'], row['error']))
    grouped = defaultdict(list)
    for row in initial:
        grouped[row['region']].append(row)
    selected = []
    for region, rows in grouped.items():
        selected.extend(sorted(rows, key=lambda x: x['speed_mbps'], reverse=True)[:TOP_PER_REGION])
    print('\n第二轮复测：{} 个 IP'.format(len(selected)))
    retests = {}
    for i, row in enumerate(selected, 1):
        second = test_one(row['ip'], row['region'], 'retest')
        retests[row['ip']] = second
        print('[{}/{}] {} {} {:.2f} Mbps HTTP {}'.format(i, len(selected), row['region'], row['ip'], second['speed_mbps'], second['status']))
    results = []
    selected_ips = set(retests)
    for first in initial:
        second = retests.get(first['ip'])
        ok = bool(second and passes(first) and passes(second))
        avg = (first['speed_mbps'] + second['speed_mbps']) / 2 if second else 0.0
        reason = '' if ok else ('首轮不合格' if not passes(first) else '首轮地区排名未进入前30' if second is None else '复测不合格')
        results.append({'region': first['region'], 'ip': first['ip'], 'initial': first, 'retest': second, 'average': avg, 'passed': ok, 'reason': reason})
    valid = sorted([x for x in results if x['passed']], key=lambda x: (x['region'], -x['average']))
    counts = defaultdict(int)
    for row in valid:
        counts[row['region']] += 1
        row['rank'] = '{}{:02d}'.format(row['region'], counts[row['region']])
    for row in results:
        row.setdefault('rank', '')
    stamp_text = stamp()
    txt_lines = ['# MAFLYA Cloudflare 本地网络优选 IP', '# 测试位置：本机当前网络 / ISP', '# 生成时间：' + stamp_text, '# 合格数量：{}'.format(len(valid))]
    for row in valid:
        txt_lines.extend(['# {} | {} | 首轮 {:.2f} Mbps | 复测 {:.2f} Mbps | 平均 {:.2f} Mbps'.format(row['rank'], row['region'], row['initial']['speed_mbps'], row['retest']['speed_mbps'], row['average']), row['ip'] + ':443#' + row['rank']])
    with open('cfyxip-local.txt', 'w', encoding='utf-8') as f:
        f.write('\n'.join(txt_lines) + '\n')
    fields = ['Rank','Region','IP','InitialStatus','InitialBytes','InitialRatio','InitialMbps','InitialConnectMs','InitialTlsMs','InitialTtfbMs','InitialTotalMs','RetestStatus','RetestBytes','RetestRatio','RetestMbps','RetestConnectMs','RetestTlsMs','RetestTtfbMs','RetestTotalMs','AverageMbps','Passed','FailureReason']
    with open('cfyxip-local.csv', 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in results:
            a, b = row['initial'], row['retest'] or {}
            writer.writerow({'Rank':row['rank'],'Region':row['region'],'IP':row['ip'],'InitialStatus':a['status'],'InitialBytes':a['bytes'],'InitialRatio':round(a['ratio'],4),'InitialMbps':round(a['speed_mbps'],3),'InitialConnectMs':a['connect_ms'],'InitialTlsMs':a['tls_ms'],'InitialTtfbMs':a['ttfb_ms'],'InitialTotalMs':round(a['total_ms'],1),'RetestStatus':b.get('status',''),'RetestBytes':b.get('bytes',''),'RetestRatio':round(b.get('ratio',0),4) if b else '', 'RetestMbps':round(b.get('speed_mbps',0),3) if b else '', 'RetestConnectMs':b.get('connect_ms',''),'RetestTlsMs':b.get('tls_ms',''),'RetestTtfbMs':b.get('ttfb_ms',''),'RetestTotalMs':round(b.get('total_ms',0),1) if b else '', 'AverageMbps':round(row['average'],3),'Passed':'YES' if row['passed'] else 'NO','FailureReason':row['reason']})
    with open('cfyxip-local-report.txt', 'w', encoding='utf-8') as f:
        f.write('MAFLYA Cloudflare 本地网络优选报告\n测试位置：本机当前网络 / ISP\n生成时间：{}\n来源 IP 数：{}\n首轮地区前{}复测\n合格 IP：{}\n\n'.format(stamp_text, len(pairs), TOP_PER_REGION, len(valid)))
        for row in sorted(results, key=lambda x:(x['region'],-x['average'])):
            a,b=row['initial'],row['retest'] or {}
            f.write('{} {} | 初测 HTTP {} {:.2f}Mbps | 复测 HTTP {} {:.2f}Mbps | 平均 {:.2f}Mbps | {} {}\n'.format(row['region'],row['ip'],a['status'],a['speed_mbps'],b.get('status','-'),b.get('speed_mbps',0),row['average'],'通过' if row['passed'] else '淘汰',row['reason']))
    print('\n完成！测试位置：本机当前网络 / ISP')
    print('合格 IP：{} 个'.format(len(valid)))
    print('已生成：cfyxip-local.txt、cfyxip-local-report.txt、cfyxip-local.csv')
    input('按回车退出...')
    return 0


if __name__ == '__main__':
    sys.exit(main())
