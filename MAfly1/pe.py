# coding=utf-8
import re
import sys
import time
import hashlib
import requests
import threading
import random
from urllib.parse import quote, urljoin, urlparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from base.spider import Spider as BaseSpider

sys.path.append('..')

# ============================================================
# 🌐 代理池配置
# ============================================================
USE_SOCKS5 = False

# 旧版 Generator 直播流代理已停用；本版本只使用有限缓冲响应，避免 NanoHTTPD 不兼容。
PROXY_LIVE_STREAM = False  # 兼容旧配置保留，不再作为播放分支开关。

# ============================================================
# 🔑 分组 / 平台连接策略（严格区分国内与海外）
# ============================================================
# 规则优先级：
# 1. Twitch 和明确的国内平台/国内频道：强制直连。
# 2. 明确海外平台（TikTok 国际版、YouTube、Google）：强制代理。
# 3. 分组名带 [挂梯] / 挂梯：强制代理（但国内平台/国内省台优先直连）。
# 4. 普通香港/台湾字样不自动代理，只有明确标记 [挂梯] 才代理。
# 5. 未识别分组默认直连。
# 注意：不使用 TW/HK/US/JP 等短字符串模糊匹配，也不因 URL 普通字符误判。

INTERNATIONAL_PLATFORM_KEYWORDS = [
    "tiktok", "抖音国际", "抖音国际版", "国际抖音",
    "youtube", "youtu.be", "ytb", "google", "谷歌",
]

DOMESTIC_PLATFORM_KEYWORDS = [
    "国内抖音", "抖音直播", "抖音平台", "抖音",
    "快手", "kuaishou", "虎牙", "斗鱼", "酷狗", "来疯", "yy直播", "欢聚",
    "央视", "cctv", "央视频", "中央", "卫视", "衛視", "省市", "地方",
    "国内", "國內", "内地", "中国大陆", "中國大陸", "大陆频道", "內地",
    "iptv", "咪咕", "移动", "电信", "联通", "广电",
    "福建", "广东", "浙江", "江苏", "山东", "河南", "河北", "湖南", "湖北",
    "四川", "安徽", "江西", "陕西", "山西", "辽宁", "吉林", "黑龙江",
    "云南", "贵州", "广西", "海南", "甘肃", "青海", "宁夏", "新疆", "西藏",
    "内蒙古", "北京", "上海", "天津", "重庆", "深圳", "广州", "杭州", "南京",
    "自建", "chc",
]

# Twitch 按用户要求始终直连，不属于海外代理平台。
DIRECT_PLATFORM_KEYWORDS = ["twitch"]

# 数据源索引 2、3 是 TikTok 国际直播源；索引 4 是 Twitch，必须直连。
FORCE_PROXY_SOURCE_INDEXES = {2, 3}
FORCE_DIRECT_SOURCE_INDEXES = {4}

# 只有明确出现这些海外标识才按海外频道处理；普通“香港/台湾”不自动代理。
EXPLICIT_PROXY_GROUP_MARKERS = ["[挂梯]", "挂梯", "海外", "国外", "国际", "國際", "翻墙", "翻牆", "梯子", "vpn", "代理"]

# 未识别分组默认直连，确保国内频道不会因为模糊关键词进入代理。
DEFAULT_USE_PROXY = False

# 本地代理对非 HLS 二进制响应采用有限缓冲，避免 Generator 触发旧 NanoHTTPD 崩溃。
# 超过上限会返回 413，而不是无限读入内存。大型 MP4/FLV 仍需播放器/框架支持流式代理。
MAX_BINARY_PROXY_BYTES = 16 * 1024 * 1024
MAX_HLS_SEGMENT_BYTES = 12 * 1024 * 1024
PROXY_TEST_INTERVAL = 1800
PROXY_TEST_TIMEOUT = 4
PROXY_TEST_WORKERS = 12
CACHE_LOCK = True

# ============================================================
# 📺 广告 / LOGO 配置（默认全部关闭）
# ============================================================
# 这是播放器侧 OSD 接入配置。普通 Spider 协议没有通用的视频画面叠加字段；
# 只有播放器本身支持自定义 OSD/Overlay 接口时，才能真正显示这些图层。
AD_CONFIG = {
    "enabled": False,
    "logo": {"enabled": False, "url": "", "position": "top_left", "opacity": 0.85},
    "ticker": {"enabled": False, "text": "MAFLYA.COM | Telegram: @flymaf", "position": "bottom", "speed": 2},
    "qrcode": {"enabled": False, "url": "", "position": "bottom_right"},
    "apply_to_all_channels": True,
}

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
    """按 SOCKS5（可选）→ 主代理 → 备用代理的原始优先级返回，去重。"""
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
        self.cache_lock = threading.RLock()
        self.proxy_lock = threading.RLock()
        self.proxy_refresh_stop = threading.Event()

        # 本地 HLS 代理缓存
        # key -> {'url','kind','mode'(proxy/direct),'expires'}
        self.hls_cache = {}
        self.hls_ttl = {
            'master': 300,
            'playlist': 120,
            'media': 180,
            'binary': 60,
        }

        # URL -> 是否 m3u8（带缓存）
        self.m3u8_type_cache = {}
        self.m3u8_type_ttl = 600

        # 代理池异步测速排序
        self.proxy_health_status = {}
        self.sorted_proxies = get_base_proxy_candidates()
        self.primary_sorted = list(PRIMARY_PROXIES)
        self.backup_sorted = list(BACKUP_PROXIES)
        # 刷新循环启动后立即执行第一次测速，避免重复启动两个测速任务。
        threading.Thread(target=self._proxy_refresh_loop, daemon=True, name="MAFLYA-ProxyHealth").start()

    # ============================================================
    # 🎯 分组策略判定（核心）
    # ============================================================
    def _decide_mode(self, group_name, channel_url="", source_idx=None, source_name=""):
        """严格分类：先看具体分组，再看数据源；国内频道不会被源名称覆盖。"""
        group = str(group_name or "").strip().lower()
        source = str(source_name or "").strip().lower()

        try:
            idx = int(source_idx) if source_idx is not None else None
        except (TypeError, ValueError):
            idx = None

        # 1) Twitch 永远直连。
        if idx in FORCE_DIRECT_SOURCE_INDEXES or "twitch" in group or "twitch" in source:
            return "direct"

        # 2) 具体分组中的国际平台标记优先于普通“抖音”直连词。
        if any(k in group for k in INTERNATIONAL_PLATFORM_KEYWORDS):
            return "proxy"

        # 3) 具体分组命中国内平台/省市频道，绝对直连。
        if any(k in group for k in DOMESTIC_PLATFORM_KEYWORDS):
            return "direct"

        # 4) 具体分组明确标记挂梯/海外，才代理。
        if any(k in group for k in EXPLICIT_PROXY_GROUP_MARKERS):
            return "proxy"

        # 5) 没有具体分组规则时，再参考数据源名称。
        if any(k in source for k in INTERNATIONAL_PLATFORM_KEYWORDS):
            return "proxy"
        if any(k in source for k in DOMESTIC_PLATFORM_KEYWORDS):
            return "direct"
        if any(k in source for k in EXPLICIT_PROXY_GROUP_MARKERS):
            return "proxy"

        # 6) TikTok 两个专用数据源作为兜底；具体国内分组已在前面直连返回。
        if idx in FORCE_PROXY_SOURCE_INDEXES:
            return "proxy"

        # 7) URL 只检查明确海外平台域名，不扫描任意 URL 子串。
        try:
            host = (urlparse(str(channel_url or "")).hostname or "").lower().rstrip(".")
            overseas_domains = (
                "tiktok.com", "tiktokcdn.com", "tiktokv.com", "byteoversea.com",
                "youtube.com", "youtu.be", "googlevideo.com", "google.com", "googleapis.com",
            )
            if any(host == d or host.endswith("." + d) for d in overseas_domains):
                return "proxy"
        except Exception:
            pass

        return "proxy" if DEFAULT_USE_PROXY else "direct"

    # ============================================================
    # 🚀 代理池探测 / 排序
    # ============================================================
    def _proxy_refresh_loop(self):
        """定期重测代理；后台线程不阻塞播放请求。"""
        while not getattr(self, "proxy_refresh_stop", threading.Event()).is_set():
            try:
                self._check_proxies_async()
            except Exception as e:
                print("[MAFLYA代理测速]", type(e).__name__, str(e)[:160])
            self.proxy_refresh_stop.wait(PROXY_TEST_INTERVAL)

    def _check_proxies_async(self):
        primary = list(dict.fromkeys(PRIMARY_PROXIES))
        backup = list(dict.fromkeys(BACKUP_PROXIES))
        candidates = list(dict.fromkeys((SOCKS5_PROXIES if USE_SOCKS5 else []) + primary + backup))
        latencies = {}
        with ThreadPoolExecutor(max_workers=PROXY_TEST_WORKERS) as ex:
            future_map = {ex.submit(self._test_proxy, proxy): proxy for proxy in candidates}
            for fut in as_completed(future_map):
                proxy = future_map[fut]
                try:
                    latency = fut.result()
                    if latency is not None:
                        latencies[proxy] = latency
                        with self.proxy_lock:
                            self.proxy_health_status[proxy] = {"ok": True, "latency": latency, "checked": time.time()}
                    else:
                        with self.proxy_lock:
                            self.proxy_health_status[proxy] = {"ok": False, "latency": None, "checked": time.time()}
                except Exception:
                    with self.proxy_lock:
                        self.proxy_health_status[proxy] = {"ok": False, "latency": None, "checked": time.time()}

        # 主代理和备用代理分别排序，保证主池永远先于备用池。
        def rank(pool):
            good = [p for p in pool if p in latencies]
            bad = [p for p in pool if p not in latencies]
            good.sort(key=lambda p: latencies[p])
            return good + bad

        with self.proxy_lock:
            self.primary_sorted = rank(primary)
            self.backup_sorted = rank(backup)
            s5 = [p for p in SOCKS5_PROXIES if p in latencies] if USE_SOCKS5 else []
            self.sorted_proxies = list(dict.fromkeys(s5 + self.primary_sorted + self.backup_sorted))
        print("[MAFLYA代理测速] 可用 {}/{}，主池优先、备用池接替".format(len(latencies), len(candidates)))

    def _test_proxy(self, proxy):
        try:
            start = time.time()
            r = self.session.get(
                "https://www.gstatic.com/generate_204",
                proxies=get_proxies_dict(proxy), timeout=PROXY_TEST_TIMEOUT,
            )
            status = r.status_code
            r.close()
            if status in (200, 204):
                return time.time() - start
        except Exception:
            pass
        return None

    def iter_proxies_in_order(self):
        with self.proxy_lock:
            s5 = [p for p in SOCKS5_PROXIES if USE_SOCKS5]
            pool = list(dict.fromkeys(s5 + self.primary_sorted + self.backup_sorted))
        if not pool:
            pool = get_base_proxy_candidates()
        for proxy in pool:
            yield proxy

    # ============================================================
    # 🌐 统一请求：mode='proxy' 全程走代理；mode='direct' 全程直连
    # ============================================================
    def request_by_mode(self, method, url, mode='proxy',
                        direct_timeout=5, proxy_timeout=8,
                        max_proxy_tries=12, **kwargs):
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
                    try:
                        resp.close()
                    except Exception:
                        pass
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
                head = next(resp.iter_content(1024), b"")
                resp.close()
                ok = head.lstrip().startswith(b"#EXTM3U")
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
            source_idx = None
            source_name = ""
            if not raw_pid.startswith("http"):
                parts = raw_pid.split("_")
                if len(parts) == 3:
                    src_idx, group_idx, ch_idx = int(parts[0]), int(parts[1]), int(parts[2])
                    source_idx = src_idx
                    if 0 <= src_idx < len(self.sources):
                        source_name = self.sources[src_idx][0]
                    groups = self._load_groups(src_idx)
                    group_names = list(groups.keys())
                    if 0 <= group_idx < len(group_names):
                        group_name = group_names[group_idx]
                        channels = groups[group_name]
                        if 0 <= ch_idx < len(channels):
                            url = channels[ch_idx]["url"]

            if not url or not url.startswith("http"):
                return {"parse": 0, "jx": 0, "url": "", "header": self.headers, "format": ""}

            # ★ 关键：国内平台/频道优先直连；国际平台及明确挂梯分组代理。
            # URL 仅识别明确海外平台域名，不做 TW/HK 等模糊子串匹配。
            mode = self._decide_mode(group_name, channel_url=url, source_idx=source_idx, source_name=source_name)
            print("[MAFLYA播放策略] source={} group={} mode={}".format(source_name or "外部播放", group_name, mode))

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

            if mode == 'direct':
                return {"parse": 0, "jx": 0, "url": url, "header": self.headers, "format": fmt}

            # 非 HLS 视频使用有限缓冲本地代理，不使用 Generator，避免旧 NanoHTTPD 崩溃。
            # 超大视频不适合此兼容模式；见 _proxy_hls 的大小上限说明。
            local_url = self._cache_hls_url(url, 'binary', mode)
            return {"parse": 0, "jx": 0, "url": local_url, "header": self.headers, "format": fmt}

        except Exception as e:
            print("[MAFLYA playerContent异常] {}: {}".format(type(e).__name__, str(e)[:160]))
            return {"parse": 0, "jx": 0, "url": "", "header": self.headers, "format": ""}

    # ============================================================
    # 🔁 本地代理：缓存 + 按 mode 请求 + m3u8 重写
    # ============================================================
    def _cache_hls_url(self, target_url, kind="playlist", mode="proxy"):
        key = hashlib.md5("{}|{}".format(mode, target_url).encode("utf-8")).hexdigest()
        now = time.time()
        with self.cache_lock:
            self.hls_cache[key] = {
                "url": target_url, "kind": kind, "mode": mode,
                "expires": now + self.hls_ttl.get(kind, 300),
            }
            if len(self.hls_cache) > 2048:
                expired = [k for k, v in self.hls_cache.items() if v.get("expires", 0) < now]
                for old_key in expired:
                    self.hls_cache.pop(old_key, None)
                if len(self.hls_cache) > 2048:
                    for old_key in list(self.hls_cache.keys())[:len(self.hls_cache) - 1800]:
                        self.hls_cache.pop(old_key, None)
        return "http://127.0.0.1:9978/proxy?do=py&type=hls&key={}".format(quote(key))

    def get_ad_config(self):
        """供已适配的播放器扩展读取；普通 Spider 播放协议不会自动绘制 OSD。"""
        return AD_CONFIG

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
            return [500, 'text/plain; charset=utf-8', 'Local proxy internal error', {'Content-Type': 'text/plain; charset=utf-8'}]

    def _proxy_hls(self, params):
        key = params.get("key") or ""
        with self.cache_lock:
            item = self.hls_cache.get(key)
            if item and item.get("expires", 0) >= time.time():
                item = dict(item)
                self.hls_cache[key]["expires"] = time.time() + self.hls_ttl.get(item.get("kind"), 300)
            else:
                item = None
        if not item:
            return [404, "text/plain; charset=utf-8", "HLS cache expired"]

        target_url = item.get("url") or ""
        kind = item.get("kind", "media")
        mode = item.get("mode", "proxy")
        if not target_url.startswith(("http://", "https://")):
            return [400, "text/plain; charset=utf-8", "Invalid upstream URL"]

        resp = None
        try:
            headers = dict(self.headers)
            headers["Accept"] = "*/*"
            resp, used_proxy = self.request_by_mode(
                "GET", target_url, mode=mode, headers=headers,
                direct_timeout=6, proxy_timeout=12, max_proxy_tries=12,
                stream=True,
            )
            if resp is None:
                return [502, "text/plain; charset=utf-8", "Upstream request failed"]

            status = int(getattr(resp, "status_code", 0) or 0)
            if status not in (200, 206):
                try:
                    resp.close()
                except Exception:
                    pass
                safe_status = status if 400 <= status <= 599 else 502
                return [safe_status, "text/plain; charset=utf-8", "Upstream HTTP {}".format(safe_status)]

            content_type = resp.headers.get("content-type") or "application/octet-stream"
            url_path = urlparse(target_url).path.lower()
            is_m3u8 = ("mpegurl" in content_type.lower() or url_path.endswith(".m3u8") or kind in ("master", "playlist"))

            if is_m3u8:
                # 播放列表体积很小，限制最大 2 MiB，防止异常源无限占用内存。
                chunks, total = [], 0
                for chunk in resp.iter_content(64 * 1024):
                    if not chunk:
                        continue
                    total += len(chunk)
                    if total > 2 * 1024 * 1024:
                        return [413, "text/plain; charset=utf-8", "Playlist too large"]
                    chunks.append(chunk)
                text_data = b"".join(chunks).decode(resp.encoding or "utf-8", errors="replace")
                rewritten = self._rewrite_m3u8(text_data, target_url, mode)
                return [200, "application/vnd.apple.mpegurl", rewritten,
                        {"Content-Type": "application/vnd.apple.mpegurl; charset=utf-8", "Cache-Control": "no-cache"}]

            # TS/AAC 等 HLS 分片、较小 MP4/FLV：有上限地缓冲，不返回 Python Generator。
            limit = MAX_HLS_SEGMENT_BYTES if kind != "binary" else MAX_BINARY_PROXY_BYTES
            content_length = resp.headers.get("content-length")
            try:
                if content_length and int(content_length) > limit:
                    return [413, "text/plain; charset=utf-8", "Media exceeds safe buffered proxy limit"]
            except (TypeError, ValueError):
                pass
            chunks, total = [], 0
            for chunk in resp.iter_content(128 * 1024):
                if not chunk:
                    continue
                total += len(chunk)
                if total > limit:
                    return [413, "text/plain; charset=utf-8", "Media exceeds safe buffered proxy limit"]
                chunks.append(chunk)
            body = b"".join(chunks)
            if not body:
                return [502, "text/plain; charset=utf-8", "Empty upstream response"]
            return [status, content_type, body,
                    {"Content-Type": content_type, "Cache-Control": "no-store"}]

        except Exception as e:
            print("[MAFLYA HLS代理异常] {}: {}".format(type(e).__name__, str(e)[:180]))
            return [502, "text/plain; charset=utf-8", "Proxy upstream error"]
        finally:
            if resp is not None:
                try:
                    resp.close()
                except Exception:
                    pass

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
            kind = 'playlist' if urlparse(abs_url).path.lower().endswith('.m3u8') else 'media'
            output.append(self._cache_hls_url(abs_url, kind, mode))

        return '\n'.join(output) + '\n'
