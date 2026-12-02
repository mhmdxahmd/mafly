# coding=utf-8
import re
import sys
import time
import hashlib
import requests
import threading
from urllib.parse import quote, urljoin, urlparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from base.spider import Spider as BaseSpider

sys.path.append('..')

# ============================================================
# 🌐 代理池配置
# ============================================================
USE_SOCKS5 = False

# 非 m3u8 直播流(flv/ts/mp4)是否走本地流式代理
# 重要：当前版本为兼容 Android 9 / NanoHTTPD，默认关闭。
# 原因：旧版 Python Spider 的 localProxy 不一定支持 Generator 响应，
# 可能导致 NanoHTTPD 报 sendResponse(): Status can't be null。
# m3u8 主播放列表及其 TS 分片仍然通过本地代理处理。
# 如确认你的 TVBox/OK影视内核支持 Generator 响应，再自行改为 True。
PROXY_LIVE_STREAM = False

# ============================================================
# 🔑 分组关键词 → 连接策略
# ============================================================
# 命中这些关键词 → 分组内所有频道【全程走代理】
PROXY_GROUP_KEYWORDS = [
    # 你提到的
    "[挂梯]", "挂梯", "TikTok", "tiktok", "抖音海外","翻墙","臺灣", 
    # 海外平台
    "Twitch", "twitch", "YouTube", "youtube", "YTB",
    "海外", "国外", "翻墙", "梯子", "VPN", "vpn", "代理", 
    # 其他常见海外源标记（可自行增删）
    "國際", "国际", "Global", "global", "TW", "HK", "US", "JP", "KR",
]

# 命中这些关键词 → 分组内所有频道【全程直连】
DIRECT_GROUP_KEYWORDS = [
    # 央视
    "央视", "CCTV", "cctv", "央视频", "中央",
    # 卫视 / 地方
    "卫视", "衛視", "省市", "地方", "国内", "國內", "内地",
    # 常见国内 IPTV 分组
    "IPTV", "iptv", "咪咕", "移动", "电信", "联通",
    "福建", "广东", "浙江", "江苏", "山东", "河南", "河北",
    "湖南", "湖北", "四川", "安徽", "江西", "陕西", "山西",
    "辽宁", "吉林", "黑龙江", "云南", "贵州", "广西", "海南",
    "甘肃", "青海", "宁夏", "新疆", "西藏", "内蒙古", "北京",
    "上海", "天津", "重庆", "深圳", "广州", "杭州", "南京",
    # 常见国内自建
    "自建", "央视频自建", "CHC", "CHC家庭", "CHC动作",
]

# 分组未命中任何关键词时【默认直连】
#   True  : 默认走代理
#   False : 默认走直连（当前设定）
DEFAULT_USE_PROXY = False

SOCKS5_PROXIES = [
    "socks5://u8628475611:3e6nK5ESpJmSZ5sK@45.192.242.201:8888",
    "socks5://tvbox:a7dfcfd0372536bd@145.239.65.119:20137",
]

PRIMARY_PROXIES = [
    "https://119.28.24.235:3128", "https://103.86.116.118:443",
    "https://118.184.140.90:58764", "https://138.199.35.206:9002",
    "https://138.199.35.219:9002", "https://fan.240104.xyz:443",
    "https://fan.226278.xyz:443", "https://103.86.117.202:443",
    "https://150552-nat-jk.barokah.net.id:443", "https://96.5.129.85:443",
    "https://87.106.223.158:443", "https://103.97.88.154:443",
]

BACKUP_PROXIES = [
    "https://146.70.244.18:443", "https://31.171.155.210:9443",
    "https://31.171.154.66:443", "https://18.200.158.139:443",
    "https://149.88.96.12:9443", "https://146.70.123.98:443",
    "https://37.120.156.18:443", "https://151.115.54.133:443",
    "https://37.120.213.210:9443", "https://149.88.27.33:9443",
    "https://149.36.50.129:443", "https://149.36.50.157:443",
    "https://158.173.154.3:9002", "https://158.173.154.5:9002",
    "https://158.173.154.4:9002", "https://193.233.75.115:443",
    "https://79.127.156.177:9443", "https://158.173.154.2:9002",
    "https://159.69.94.125:443", "https://46.29.166.134:1446",
    "https://82.65.162.76:443", "https://87.98.174.157:6103",
    "https://80.124.109.22:8090", "https://213.139.9.142:9443",
    "https://83.206.1.225:8090", "https://51.158.243.91:443",
    "https://84.17.47.125:9002", "https://84.17.47.147:9002",
    "https://84.17.47.146:9002", "https://84.17.47.149:9002",
    "https://84.17.47.150:9002", "https://84.17.47.148:9002",
    "https://149.36.51.129:443", "https://149.36.51.157:9443",
    "https://89.150.35.94:443", "https://185.53.129.141:9090",
    "https://185.140.209.235:443", "https://185.216.35.130:443",
    "https://154.47.29.174:443", "https://154.47.29.161:443",
    "https://109.248.147.66:443", "https://185.219.159.16:443",
    "https://185.221.132.242:443", "https://185.221.132.226:443",
    "https://193.176.84.31:9002", "https://193.176.84.26:9002",
    "https://193.176.84.32:9002", "https://193.176.84.38:9002",
    "https://193.176.84.16:9002", "https://193.176.84.33:9002",
    "https://193.176.84.24:9002", "https://185.163.110.194:443",
    "https://193.176.84.18:9002", "https://193.176.84.22:9002",
    "https://193.176.84.39:9002", "https://193.176.84.17:9002",
    "https://193.176.84.21:9002", "https://146.70.221.34:443",
    "https://146.70.221.18:443", "https://146.70.242.146:443",
    "https://185.245.84.50:9443", "https://138.199.35.211:9002",
    "https://138.199.35.200:9002", "https://138.199.35.203:9002",
    "https://138.199.35.195:9002", "https://138.199.35.207:9002",
    "https://138.199.35.201:9002", "https://138.199.35.210:9002",
    "https://voteshirleysew.club:443", "https://138.199.35.216:9002",
    "https://138.199.35.198:9002", "https://138.199.35.212:9002",
    "https://149.34.248.65:443", "https://138.199.35.202:9002",
    "https://44.217.145.28:8443", "https://129.153.93.183:443",
    "https://44.248.167.117:8443", "https://167.88.60.242:443",
    "https://154.47.25.78:9443", "https://68.235.56.59:443",
    "https://12.202.180.10:443", "https://23.133.176.14:443",
    "https://12.221.146.147:443", "https://18.206.28.143:8443",
    "https://162.244.227.36:443", "https://38.247.141.135:443",
    "https://173.42.49.102:8090", "https://138.199.35.209:9002",
    "https://138.199.35.217:9002", "https://138.199.35.204:9002",
    "https://130.195.250.34:443", "https://82.102.17.178:443",
    "https://130.195.250.18:443", "https://120.232.204.58:31343",
    "https://154.26.139.24:443", "https://23.169.224.34:9443",
    "https://206.223.183.16:443", "https://134.65.17.77:443",
    "https://120.232.204.58:40583", "https://149.22.85.78:443",
    "https://212.102.63.61:443", "https://84.17.50.193:443",
    "https://212.102.63.31:443", "https://185.164.138.156:443",
    "https://149.22.86.14:443", "https://185.183.105.130:443",
    "https://93.42.177.250:443", "https://95.229.15.89:443",
    "https://109.248.149.34:443",
]


def get_base_proxy_candidates():
    seen, out = set(), []
    active_s5 = SOCKS5_PROXIES if USE_SOCKS5 else []
    for p in active_s5 + PRIMARY_PROXIES + BACKUP_PROXIES:
        if p and p not in seen:
            seen.add(p)
            out.append(p)
    return out


def get_proxies_dict(proxy):
    if not proxy:
        return None
    return {'http': proxy, 'https': proxy}


class Spider(BaseSpider):

    def getName(self):
        return "MAFLYA体育直播"

    def init(self, extend=""):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                          '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)

        self.sources = [
            ("IPTV直播", "https://jsnzkpg4.pages.dev/https://iptv.445569.xyz/live.m3u"),
            ("央视频自建", "https://jsnzkpg4.pages.dev/https://yshipin.pages.dev/live.m3u"),
            ("TikTok直播源[免翻]", "https://x.maflya.com/api/proxy?target=https://tiktok.445569.xyz/live.m3u"),
            ("TikTok直播源[免翻1]", "https://cf.subcf.kdns.fr/api/proxy?target=https://tiktok.445569.xyz/live.m3u"),
            ("Twitch直播源", "https://jsnzkpg4.pages.dev/https://twitch.445569.xyz/live.m3u"),
            ("咖啡体育直播", "https://jsnzkpg4.pages.dev/https://jsnzkpg.de5.net/all.m3u"),
            ("大米体育直播", "https://jsnzkpg4.pages.dev/https://stymei.pages.dev/live.m3u"),
            ("88看球直播", "https://jsnzkpg4.pages.dev/https://stymei1.pages.dev/live.m3u"),
            ("178体育直播", "https://jsnzkpg4.pages.dev/https://stymei2.pages.dev/live.m3u"),
            ("310体育直播", "https://jsnzkpg4.pages.dev/https://stymei3.pages.dev/live.m3u"),
            ("豆包体育直播", "https://jsnzkpg4.pages.dev/https://stymei4.pages.dev/live.m3u"),
            ("鲸鱼体育直播", "https://jsnzkpg4.pages.dev/https://stymei5.pages.dev/live.m3u"),
            ("看球通体育直播", "https://jsnzkpg4.pages.dev/https://stymei6.pages.dev/live.m3u"),
            ("球吧体育直播", "https://jsnzkpg4.pages.dev/https://stymei7.pages.dev/live.m3u"),
            ("松果体育直播", "https://jsnzkpg4.pages.dev/https://stymei8.pages.dev/live.m3u"),
            ("天天体育直播", "https://jsnzkpg4.pages.dev/https://stymei9.pages.dev/live.m3u"),
            ("一代体育直播", "https://jsnzkpg4.pages.dev/https://stymei10.pages.dev/live.m3u"),
            ("JRKAN体育直播", "https://jsnzkpg4.pages.dev/https://stymei11.pages.dev/live.m3u"),
            ("OK体育直播", "https://jsnzkpg4.pages.dev/https://stymei12.pages.dev/live.m3u"),
            ("说球帝体育直播", "https://jsnzkpg4.pages.dev/https://stymei13.pages.dev/live.m3u"),
            ("海星体育直播", "https://jsnzkpg4.pages.dev/https://stymei14.pages.dev/live.m3u"),
            ("U球体育直播", "https://jsnzkpg4.pages.dev/https://stymei15.pages.dev/live.m3u"),
        ]

        self.group_cache = {}

        # 本地 HLS 代理缓存
        # key -> {'url','kind','mode'(proxy/direct),'expires'}
        self.hls_cache = {}
        self.hls_ttl = {
            'master':     3600,
            'playlist':   3600,
            'media':      600,
            'livestream': 3600,
        }

        # URL -> 是否 m3u8（带缓存）
        self.m3u8_type_cache = {}
        self.m3u8_type_ttl = 600

        # 代理池异步测速排序
        self.proxy_health_status = {}
        self.sorted_proxies = get_base_proxy_candidates()
        threading.Thread(target=self._check_proxies_async, daemon=True).start()

    # ============================================================
    # 🎯 分组策略判定（核心）
    # ============================================================
    def _decide_mode(self, group_name, channel_url):
        """
        返回 'proxy' 或 'direct'
        优先级：直连关键词 > 代理关键词 > 默认
        （直连关键词放前面，避免"央视频自建"里带"视"字被误判代理）
        """
        text = f"{group_name or ''} {channel_url or ''}"

        # 1) 直连关键词优先
        for kw in DIRECT_GROUP_KEYWORDS:
            if kw and kw in text:
                return 'direct'

        # 2) 代理关键词
        for kw in PROXY_GROUP_KEYWORDS:
            if kw and kw in text:
                return 'proxy'

        # 3) 默认
        return 'proxy' if DEFAULT_USE_PROXY else 'direct'

    # ============================================================
    # 🚀 代理池探测 / 排序
    # ============================================================
    def _check_proxies_async(self):
        try:
            base_list = get_base_proxy_candidates()
            latencies = {}
            with ThreadPoolExecutor(max_workers=20) as ex:
                future_map = {ex.submit(self._test_proxy, p): p for p in base_list}
                for fut in as_completed(future_map):
                    proxy = future_map[fut]
                    try:
                        lat = fut.result()
                        if lat is not None:
                            latencies[proxy] = lat
                            self.proxy_health_status[proxy] = {'ok': True, 'latency': lat}
                    except Exception:
                        pass
            if latencies:
                self.sorted_proxies = sorted(base_list, key=lambda p: latencies.get(p, 999.0))
        except Exception:
            pass

    def _test_proxy(self, proxy):
        try:
            start = time.time()
            r = self.session.get(
                'https://www.gstatic.com/generate_204',
                proxies=get_proxies_dict(proxy),
                timeout=3,
            )
            if r.status_code in (200, 204):
                return time.time() - start
        except Exception:
            pass
        return None

    def iter_proxies_in_order(self):
        pool = self.sorted_proxies if getattr(self, 'sorted_proxies', None) else get_base_proxy_candidates()
        for p in pool:
            yield p

    # ============================================================
    # 🌐 统一请求：mode='proxy' 全程走代理；mode='direct' 全程直连
    # ============================================================
    def request_by_mode(self, method, url, mode='proxy',
                        direct_timeout=5, proxy_timeout=8,
                        max_proxy_tries=6, **kwargs):
        """
        mode='direct' → 只直连，失败返回 (None, None)
        mode='proxy'  → 只走代理池，绝不先试直连（避免播放器等待超时）
        """
        headers = kwargs.pop('headers', None) or {}
        req_headers = self.headers.copy()
        req_headers.update(headers)
        kwargs['headers'] = req_headers

        if mode == 'direct':
            try:
                kwargs['timeout'] = direct_timeout
                resp = self.session.request(method, url, **kwargs)
                return resp, None
            except Exception:
                return None, None

        # mode == 'proxy'
        last_exc = None
        for i, proxy in enumerate(self.iter_proxies_in_order()):
            if i >= max_proxy_tries:
                break
            kwargs['timeout'] = proxy_timeout
            kwargs['proxies'] = get_proxies_dict(proxy)
            try:
                resp = self.session.request(method, url, **kwargs)
                if resp.status_code in (200, 206):
                    return resp, proxy
                if resp.status_code in (408, 425, 429, 500, 502, 503, 504):
                    continue
                return resp, proxy
            except Exception as e:
                last_exc = e
                continue

        if last_exc:
            raise last_exc
        return None, None

    # ============================================================
    # 📺 m3u 解析
    # ============================================================
    def _should_filter(self, line):
        s = line.strip()
        if not s:
            return True
        if s.lower().startswith("https://stymei."):
            return False
        if "@stymei" in s:
            return True
        if s.startswith("#") and not s.startswith("#EXTINF") and not s.startswith("#EXTM3U"):
            return True
        return False

    def _fetch_m3u(self, url):
        # 列表拉取：优先直连（pages.dev 反代国内可达），失败再走代理
        try:
            resp, _ = self.request_by_mode('GET', url, mode='direct', direct_timeout=5)
            if resp and resp.status_code in (200, 206):
                return resp.text
        except Exception:
            pass
        try:
            resp, _ = self.request_by_mode('GET', url, mode='proxy', proxy_timeout=10, max_proxy_tries=4)
            if resp and resp.status_code in (200, 206):
                return resp.text
        except Exception:
            pass
        return ""

    def _parse_groups(self, m3u_text):
        groups = {}
        lines = [ln.strip() for ln in m3u_text.splitlines() if not self._should_filter(ln)]
        i = 0
        while i < len(lines):
            ln = lines[i]
            if ln.startswith("#EXTINF"):
                name = ln.split(",")[-1].strip() if "," in ln else "未知频道"
                m = re.search(r'group-title="([^"]*)"', ln)
                group = m.group(1).strip() if m and m.group(1).strip() else "未分组"
                j = i + 1
                while j < len(lines) and not lines[j].startswith("http"):
                    j += 1
                if j < len(lines):
                    groups.setdefault(group, []).append({"name": name, "url": lines[j]})
                    i = j + 1
                    continue
            i += 1
        return groups

    def _load_groups(self, src_idx):
        try:
            src_idx = int(src_idx)
        except (TypeError, ValueError):
            return {}
        key = str(src_idx)
        if key in self.group_cache:
            return self.group_cache[key]
        if src_idx < 0 or src_idx >= len(self.sources):
            return {}
        _, url = self.sources[src_idx]
        m3u = self._fetch_m3u(url)
        groups = self._parse_groups(m3u)
        self.group_cache[key] = groups
        return groups

    def _make_channel_entry(self, src_idx, group_idx, ch_idx, ch):
        vid = f"{src_idx}_{group_idx}_{ch_idx}"
        safe_name = re.sub(r'[#$@]', ' ', ch["name"]).strip() or "频道"
        return f"{safe_name}${vid}@live"

    # ============================================================
    # 📂 homeContent / categoryContent / detailContent
    # ============================================================
    def homeContent(self, filter):
        classes = [{"type_id": str(idx), "type_name": name}
                   for idx, (name, _) in enumerate(self.sources)]
        return {"class": classes}

    def categoryContent(self, tid, pg, filter, extend):
        try:
            tid = str(tid).strip()
            if not tid:
                return {"list": [], "page": 1, "pagecount": 1, "limit": 0, "total": 0}

            if "_" in tid:
                parts = tid.split("_")
                if len(parts) != 2:
                    return {"list": [], "page": 1, "pagecount": 1, "limit": 0, "total": 0}
                src_idx, group_idx = int(parts[0]), int(parts[1])
                groups = self._load_groups(src_idx)
                group_names = list(groups.keys())
                if group_idx < 0 or group_idx >= len(group_names):
                    return {"list": [], "page": 1, "pagecount": 1, "limit": 0, "total": 0}
                group_name = group_names[group_idx]
                channels = groups[group_name]
                items = [{
                    "vod_id": f"{src_idx}_{group_idx}_{ch_idx}",
                    "vod_name": ch["name"],
                    "vod_pic": "",
                    "vod_remarks": group_name,
                } for ch_idx, ch in enumerate(channels)]
                return {"list": items, "page": 1, "pagecount": 1,
                        "limit": len(items), "total": len(items)}

            src_idx = int(tid)
            groups = self._load_groups(src_idx)
            items = []
            for g_idx, (group_name, channels) in enumerate(groups.items()):
                items.append({
                    "vod_id": f"{src_idx}_{g_idx}",
                    "vod_name": group_name,
                    "vod_pic": "",
                    "vod_remarks": f"{len(channels)} 个频道",
                })
            return {"list": items, "page": 1, "pagecount": 1,
                    "limit": len(items), "total": len(items)}
        except Exception:
            return {"list": [], "page": 1, "pagecount": 1, "limit": 0, "total": 0}

    def detailContent(self, ids):
        try:
            if not ids:
                return {"list": []}
            vid = str(ids[0]).strip()
            parts = vid.split("_")

            if len(parts) == 2:
                src_idx, group_idx = int(parts[0]), int(parts[1])
                groups = self._load_groups(src_idx)
                group_names = list(groups.keys())
                if group_idx < 0 or group_idx >= len(group_names):
                    return {"list": []}
                group_name = group_names[group_idx]
                channels = groups[group_name]
                if not channels:
                    return {"list": []}
                play_urls = [self._make_channel_entry(src_idx, group_idx, ch_idx, ch)
                             for ch_idx, ch in enumerate(channels)]
                return {"list": [{
                    "vod_id": vid,
                    "vod_name": group_name,
                    "vod_pic": "",
                    "vod_remarks": f"{len(channels)} 个频道",
                    "vod_play_from": group_name,
                    "vod_play_url": "#".join(play_urls),
                }]}

            if len(parts) == 3:
                src_idx, group_idx, ch_idx = int(parts[0]), int(parts[1]), int(parts[2])
                groups = self._load_groups(src_idx)
                group_names = list(groups.keys())
                if group_idx < 0 or group_idx >= len(group_names):
                    return {"list": []}
                group_name = group_names[group_idx]
                channels = groups[group_name]
                if ch_idx < 0 or ch_idx >= len(channels):
                    return {"list": []}
                ch = channels[ch_idx]
                return {"list": [{
                    "vod_id": vid,
                    "vod_name": ch["name"],
                    "vod_pic": "",
                    "vod_remarks": group_name,
                    "vod_play_from": group_name,
                    "vod_play_url": self._make_channel_entry(src_idx, group_idx, ch_idx, ch),
                }]}

            return {"list": []}
        except Exception:
            return {"list": []}

    # ============================================================
    # 🧠 探测 URL 是否 m3u8（后缀 + 首字节，带缓存）
    # ============================================================
    def _is_m3u8_url(self, url, mode):
        now = time.time()
        cached = self.m3u8_type_cache.get(url)
        if cached and cached['expire'] > now:
            return cached['ok']

        path = urlparse(url).path.lower()
        if path.endswith('.m3u8'):
            self.m3u8_type_cache[url] = {'ok': True, 'expire': now + self.m3u8_type_ttl}
            return True
        if path.endswith(('.flv', '.mp4', '.mp3', '.aac')):
            self.m3u8_type_cache[url] = {'ok': False, 'expire': now + self.m3u8_type_ttl}
            return False

        ok = False
        try:
            resp, _ = self.request_by_mode(
                'GET', url, mode=mode,
                direct_timeout=3, proxy_timeout=6, max_proxy_tries=3,
                stream=True,
            )
            if resp:
                head = b''
                for chunk in resp.iter_content(256):
                    head += chunk
                    if len(head) >= 32:
                        break
                resp.close()
                ok = head.lstrip().startswith(b'#EXTM3U')
        except Exception:
            ok = False

        self.m3u8_type_cache[url] = {'ok': ok, 'expire': now + self.m3u8_type_ttl}
        return ok

    # ============================================================
    # ▶️ playerContent — 按分组策略决定 直连 or 代理
    # ============================================================
    def playerContent(self, flag, pid, vipFlags):
        try:
            if not pid:
                return {"parse": 0, "jx": 0, "url": "", "header": self.headers, "format": ""}

            raw_pid = str(pid).split('$')[-1]
            if '@' in raw_pid:
                raw_pid = raw_pid.rsplit('@', 1)[0]

            url = raw_pid
            group_name = flag or ""
            if not raw_pid.startswith("http"):
                parts = raw_pid.split("_")
                if len(parts) == 3:
                    src_idx, group_idx, ch_idx = int(parts[0]), int(parts[1]), int(parts[2])
                    groups = self._load_groups(src_idx)
                    group_names = list(groups.keys())
                    if 0 <= group_idx < len(group_names):
                        group_name = group_names[group_idx]
                        channels = groups[group_name]
                        if 0 <= ch_idx < len(channels):
                            url = channels[ch_idx]["url"]

            if not url or not url.startswith("http"):
                return {"parse": 0, "jx": 0, "url": "", "header": self.headers, "format": ""}

            # ★ 关键：根据分组/URL 关键词决定模式
            mode = self._decide_mode(group_name, url)

            # 1) m3u8 → 本地代理（无论 proxy/direct 都经本地代理转发，内部按 mode 请求）
            if self._is_m3u8_url(url, mode=mode):
                local_url = self._cache_hls_url(url, 'master', mode)
                return {
                    "parse": 0, "jx": 0,
                    "url": local_url,
                    "header": self.headers,
                    "format": "application/x-mpegURL",
                }

            # 2) 非 m3u8（flv/ts/mp4 直链直播流）
            path = urlparse(url).path.lower()
            if path.endswith('.flv'):
                fmt = "video/x-flv"
            elif path.endswith('.ts'):
                fmt = "video/mp2t"
            elif path.endswith('.mp4'):
                fmt = "video/mp4"
            else:
                fmt = ""

            if mode == 'direct' or not PROXY_LIVE_STREAM:
                # 直连策略 / 框架不支持生成器 → 给原始 URL
                return {
                    "parse": 0, "jx": 0,
                    "url": url,
                    "header": self.headers,
                    "format": fmt,
                }
            # 代理策略 → 本地流式代理
            local_url = self._cache_hls_url(url, 'livestream', mode)
            return {
                "parse": 0, "jx": 0,
                "url": local_url,
                "header": self.headers,
                "format": fmt,
            }

        except Exception:
            return {"parse": 0, "jx": 0, "url": "", "header": self.headers, "format": ""}

    # ============================================================
    # 🔁 本地代理：缓存 + 按 mode 请求 + m3u8 重写
    # ============================================================
    def _cache_hls_url(self, target_url, kind='playlist', mode='proxy'):
        key = hashlib.md5(f"{mode}|{target_url}".encode('utf-8')).hexdigest()
        self.hls_cache[key] = {
            'url': target_url,
            'kind': kind,
            'mode': mode,
            'expires': time.time() + self.hls_ttl.get(kind, 60),
        }
        if len(self.hls_cache) > 2048:
            now = time.time()
            for k in [k for k, v in self.hls_cache.items() if v.get('expires', 0) < now]:
                self.hls_cache.pop(k, None)
        return f'http://127.0.0.1:9978/proxy?do=py&type=hls&key={quote(key)}'

    def localProxy(self, params):
        """本地代理入口：只处理本爬虫自己的 HLS 请求，并保证异常有合法响应。"""
        try:
            if not isinstance(params, dict):
                return [400, 'text/plain; charset=utf-8', 'Invalid proxy parameters']

            if params.get('do') != 'py':
                return None

            if params.get('type') == 'hls':
                return self._proxy_hls(params)

            return [400, 'text/plain; charset=utf-8', 'Unsupported proxy type']
        except Exception as e:
            print('[MAFLYA本地代理入口异常] {}: {}'.format(type(e).__name__, e))
            return [500, 'text/plain; charset=utf-8', 'Local proxy internal error']

    def _proxy_hls(self, params):
        key = params.get('key') or ''
        item = self.hls_cache.get(key)
        if not item or item.get('expires', 0) < time.time():
            return [404, 'text/plain', 'HLS Cache Expired']

        item['expires'] = time.time() + self.hls_ttl.get(item.get('kind'), 60)
        target_url = item.get('url') or ''
        kind = item.get('kind', 'media')
        mode = item.get('mode', 'proxy')

        try:
            headers = self.headers.copy()
            headers['Accept'] = '*/*'

            # ---------- 兼容保护：禁止 Generator 直播流响应 ----------
            # 部分旧版 TVBox / OK影视 的 NanoHTTPD 适配层不支持 Python Generator。
            # playerContent 默认已让 FLV/TS/MP4 原始直连；这里再做一道保护，
            # 防止旧缓存或外部请求误触发不兼容的流式响应。
            if kind == 'livestream':
                return [
                    415,
                    'text/plain; charset=utf-8',
                    'Live stream proxy is disabled for NanoHTTPD compatibility. Play the original URL directly.'
                ]

            # ---------- m3u8 / ts 分片 → 完整读取 ----------
            resp, _ = self.request_by_mode(
                'GET', target_url, mode=mode, headers=headers,
                direct_timeout=5, proxy_timeout=10,
                max_proxy_tries=6, stream=True,
            )
            if not resp:
                return [502, 'text/plain; charset=utf-8', 'HLS proxy failed']

            if resp.status_code not in (200, 206):
                status = int(resp.status_code) if resp.status_code else 502
                try:
                    resp.close()
                except Exception:
                    pass
                return [status, 'text/plain; charset=utf-8', 'Upstream HTTP {}'.format(status)]

            content_type = resp.headers.get('content-type') or ''
            url_path = urlparse(target_url).path.lower()
            is_m3u8 = (
                'mpegurl' in content_type.lower()
                or url_path.endswith('.m3u8')
                or kind in ('master', 'playlist')
            )

            if is_m3u8:
                text = resp.text
                resp.close()
                rewritten = self._rewrite_m3u8(text, target_url, mode)
                return [200, 'application/vnd.apple.mpegurl', rewritten,
                        {'Content-Type': 'application/vnd.apple.mpegurl',
                         'Cache-Control': 'no-cache'}]
            else:
                content = resp.content
                resp.close()
                return [200, content_type or 'application/octet-stream', content,
                        {'Content-Type': content_type or 'application/octet-stream',
                         'Cache-Control': 'no-cache'}]
        except Exception as e:
            print('[MAFLYA HLS代理异常] {}: {}'.format(type(e).__name__, e))
            return [500, 'text/plain; charset=utf-8', 'HLS proxy error: {}'.format(type(e).__name__)]

    def _rewrite_m3u8(self, text, base_url, mode):
        """m3u8 内嵌 URL 继承父频道 mode，重写成本地代理链接"""
        output = []
        for line in (text or '').splitlines():
            stripped = line.strip()
            if not stripped:
                output.append(line)
                continue

            if '127.0.0.1:9978' in stripped or 'localhost:9978' in stripped:
                output.append(line)
                continue

            if stripped.startswith('#'):
                m = re.search(r'URI="([^"]+)"', stripped)
                if m:
                    abs_url = urljoin(base_url, m.group(1))
                    new_url = self._cache_hls_url(abs_url, 'media', mode)
                    stripped = stripped.replace(m.group(1), new_url)
                output.append(stripped)
                continue

            abs_url = urljoin(base_url, stripped)
            kind = 'playlist' if abs_url.split('?')[0].endswith('.m3u8') else 'media'
            output.append(self._cache_hls_url(abs_url, kind, mode))

        return '\n'.join(output) + '\n'
