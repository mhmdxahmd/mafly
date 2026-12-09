# coding=utf-8
import re
import sys
import time
import hashlib
import requests
import threading
import random
from datetime import datetime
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
# 🔑 代理策略：只看“直播分组名称”中的代理关键词
# ============================================================
# 唯一规则：
# 1. 分组名称包含下列代理关键词之一 -> 整个分组全部走代理。
# 2. 分组名称不包含任何代理关键词 -> 整个分组全部直连。
# 3. 不检查视频 URL、IP 地址、数据源名称、数据源索引或频道平台名称。
# 4. Twitch 明确排除，不作为代理关键词；即使分组名称同时包含海外字样也直连。
# 5. 分组命中代理关键词后自动显示“已转发”，无需保留“挂梯”提示。

PROXY_GROUP_KEYWORDS = [
    "[挂梯]", "挂梯", "已转发",
    "tiktok", "抖音国际", "抖音国际版", "国际抖音",
    "youtube", "youtu.be", "ytb",
    "google", "谷歌",
    "海外", "国外", "翻墙", "翻牆", "梯子", "vpn", "代理",
]

# 明确不代理的分组关键词（只用于 Twitch 例外）
FORCE_DIRECT_GROUP_KEYWORDS = ["twitch"]

# 未命中代理关键词一律直连；保留该变量兼容旧代码配置，但固定为 False。
DEFAULT_USE_PROXY = False

# 本地代理对非 HLS 二进制响应采用有限缓冲，避免 Generator 触发旧 NanoHTTPD 崩溃。
# 超过上限会返回 413，而不是无限读入内存。大型 MP4/FLV 仍需播放器/框架支持流式代理。
MAX_BINARY_PROXY_BYTES = 128 * 1024 * 1024  # 128 MiB：提高较大媒体缓冲上限
MAX_HLS_SEGMENT_BYTES = 64 * 1024 * 1024    # 64 MiB：提高 HLS 分片缓冲上限
MAX_PLAYLIST_PROXY_BYTES = 4 * 1024 * 1024   # 4 MiB：播放列表上限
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
    "enabled": True,
    "logo": {"enabled": False, "url": "", "position": "top_left", "opacity": 0.85},
    "ticker": {"enabled": False, "text": "导航页 www.MAFLYA.COM | 关注 Telegram: @flymaf", "position": "bottom", "speed": 2},
    "qrcode": {"enabled": False, "url": "", "position": "bottom_right"},
    "apply_to_all_channels": True,
}

# 第一备用代理 API：将原始视频源 URL 编码后放在 target 参数中。
FIRST_BACKUP_PROXY_API = "https://x.maflya.com/api/proxy?target="

# ============================================================
# 🔘 三个代理开关（默认全部开启）
# ============================================================
# 总开关：False 时所有分组都返回原始源地址直连。
PROXY_ENABLED = True

# 本地代理开关：True 时播放器使用 127.0.0.1:9978，
# 由 Python 本地代理处理播放列表和分片。
# False 时不输出 127.0.0.1 地址，代理组直接输出 X 云端代理地址。
LOCAL_PROXY_ENABLED = True

# X 云端代理开关：True 时允许调用 FIRST_BACKUP_PROXY_API。
# 本地代理开启时：本地代理池优先，全部失败后才切换 X 云端。
# 本地代理关闭时：代理组直接使用 X 云端代理地址。
X_CLOUD_PROXY_ENABLED = True


SOCKS5_PROXIES = [
    "socks5://u8628475611:3e6nK5ESpJmSZ5sK@45.192.242.201:8888",
    "socks5://tvbox:a7dfcfd0372536bd@145.239.65.119:20137",
]

PRIMARY_PROXIES = [
    "https://fan.240104.xyz:443",       # HK香港
    "https://fan.226278.xyz:443",       # US美国
    "https://103.97.88.154:443",        # 荷兰_1
    "https://137.175.22.88:443",        # US美国2
]

BACKUP_PROXIES = [
    "https://102.244.78.61:8086",       # 喀麦隆-02
    "https://24.142.229.178:8090",      # 美国_3
    "https://138.199.35.219:9002",      # 美国_13
]


def get_base_proxy_candidates():
    """按 SOCKS5（可选）→ 主代理 → 备用代理的顺序返回；x.maflya.com API 在 request_by_mode 内优先尝试。"""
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

        print("[MAFLYA代理开关] 总开关={} 本地代理={} X云端代理={}".format(
            PROXY_ENABLED, LOCAL_PROXY_ENABLED, X_CLOUD_PROXY_ENABLED
        ))

        self.sources = [
            ("IPTV直播", "https://jsnzkpg4.pages.dev/https://iptv.445569.xyz/live.m3u"),
            ("央视频自建", "https://jsnzkpg4.pages.dev/https://yshipin.pages.dev/live.m3u"),
            ("TikTok直播源[免翻]", "https://x.maflya.com/api/proxy?target=https://tiktok.445569.xyz/live.m3u"),
            ("TikTok直播源[免翻1]", "https://cf.subcf.kdns.fr/api/proxy?target=https://tiktok.445569.xyz/live.m3u"),
            ("Twitch直播源", "https://jsnzkpg4.pages.dev/https://twitch.445569.xyz/live.m3u"),
            ("9580体育直播", "https://jsnzkpg4.pages.dev/https://9580cc.maflya.com/live.m3u"),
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
            ("球迷会体育直播", "https://jsnzkpg4.pages.dev/https://stymei16.pages.dev/live.m3u"),
            ("环球体育直播", "https://jsnzkpg4.pages.dev/https://stymei17.pages.dev/live.m3u"),
            ("198体育直播", "https://jsnzkpg4.pages.dev/https://stymei18.pages.dev/live.m3u"),
            ("360吧体育直播", "https://jsnzkpg4.pages.dev/https://stymei19.pages.dev/live.m3u"),
            ("嗨球体育直播", "https://jsnzkpg4.pages.dev/https://stymei20.pages.dev/live.m3u"),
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
            'auto': 120,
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
        """只依据分组名称判定：命中代理关键词整组代理，否则整组直连。"""
        if not PROXY_ENABLED:
            return "direct"
        group = str(group_name or "").strip().lower()

        # Twitch 是用户明确指定的直连平台，不受其他代理词影响。
        if any(keyword in group for keyword in FORCE_DIRECT_GROUP_KEYWORDS):
            return "direct"

        # 只有分组名称命中代理关键词，才启用代理。
        if any(keyword.lower() in group for keyword in PROXY_GROUP_KEYWORDS):
            return "proxy"

        # 不看 URL、IP、数据源名称或数据源编号，未命中一律直连。
        return "direct"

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
                        max_proxy_tries=12, allow_x_cloud=False, **kwargs):
        """
        direct：只请求原始源站。
        proxy：先尝试内置代理池。只有 allow_x_cloud=True 的授权源
               （当前仅 TikTok）在内置代理失败后才允许回退 X 云端。
        """
        headers = kwargs.pop('headers', None) or {}
        req_headers = self.headers.copy()
        req_headers.update(headers)
        kwargs['headers'] = req_headers

        if mode == 'direct' or not PROXY_ENABLED:
            try:
                direct_kwargs = dict(kwargs)
                direct_kwargs['timeout'] = direct_timeout
                direct_kwargs.pop('proxies', None)
                return self.session.request(method, url, **direct_kwargs), None
            except Exception:
                return None, None

        def request_x_cloud():
            if not (allow_x_cloud and X_CLOUD_PROXY_ENABLED):
                return None, None
            api_url = FIRST_BACKUP_PROXY_API + quote(url, safe='')
            api_kwargs = dict(kwargs)
            api_kwargs['timeout'] = (6, proxy_timeout)
            api_kwargs.pop('proxies', None)
            try:
                cloud_resp = self.session.request(method, api_url, **api_kwargs)
                if cloud_resp.status_code in (200, 206):
                    print('[MAFLYA代理] X云端代理接管成功')
                    return cloud_resp, 'x.maflya.com/api/proxy'
                status = cloud_resp.status_code
                cloud_resp.close()
                print('[MAFLYA X云端代理] HTTP {}，请求失败'.format(status))
            except Exception as exc:
                print('[MAFLYA X云端代理] {}: {}'.format(type(exc).__name__, str(exc)[:120]))
            return None, None

        # 本地代理关闭时，不允许非授权源进入 X 云端；授权 TikTok 才可使用 X。
        if not LOCAL_PROXY_ENABLED:
            if allow_x_cloud:
                return request_x_cloud()
            try:
                direct_kwargs = dict(kwargs)
                direct_kwargs['timeout'] = direct_timeout
                direct_kwargs.pop('proxies', None)
                return self.session.request(method, url, **direct_kwargs), None
            except Exception:
                return None, None

        # 本地代理开启时，先用设备当前网络/VPN 直连上游。
        # 重要：播放器原始地址可通过设备 VPN 播放时，Python 本地代理也应先复用同一网络出口，
        # 不应一开始就强制经过一组可能不可用的远端代理，否则会出现 127.0.0.1 已建立但最终超时。
        try:
            direct_kwargs = dict(kwargs)
            direct_kwargs['timeout'] = (6, direct_timeout)
            direct_kwargs.pop('proxies', None)
            direct_resp = self.session.request(method, url, **direct_kwargs)
            if direct_resp.status_code in (200, 206):
                print('[MAFLYA本地代理] 上游通过设备网络/VPN直连成功')
                return direct_resp, 'device-network'
            direct_status = direct_resp.status_code
            direct_resp.close()
            print('[MAFLYA本地代理] 设备网络/VPN直连返回 HTTP {}，改试内置出口池'.format(direct_status))
        except Exception as direct_exc:
            print('[MAFLYA本地代理] 设备网络/VPN直连失败：{}，改试内置出口池'.format(type(direct_exc).__name__))

        # 设备网络/VPN 直连失败后，再按主代理池、备用代理池顺序尝试。
        # 主代理池和备用代理池分开排序，确保主池永远先于备用池。
        last_exc = None
        pool = list(self.iter_proxies_in_order())
        # 不能因为 max_proxy_tries 较小而跳过用户配置的主/备用代理。
        minimum_pool_size = len(PRIMARY_PROXIES) + len(BACKUP_PROXIES)
        if max_proxy_tries and max_proxy_tries > 0:
            pool = pool[:max(max_proxy_tries, minimum_pool_size)]

        for proxy in pool:
            try:
                proxy_kwargs = dict(kwargs)
                proxy_kwargs['timeout'] = (6, proxy_timeout)
                proxy_kwargs['proxies'] = get_proxies_dict(proxy)
                resp = self.session.request(method, url, **proxy_kwargs)
                if resp.status_code in (200, 206):
                    return resp, proxy
                status = resp.status_code
                resp.close()
                print('[MAFLYA本地代理出口] {} 返回 HTTP {}'.format(proxy, status))
                # 对非临时错误也继续下一个代理，避免某个出口的 403 阻断整个代理组。
                continue
            except Exception as exc:
                last_exc = exc
                print('[MAFLYA本地代理出口] {} 失败：{}'.format(proxy, type(exc).__name__))
                continue

        # 内置代理池全部失败后，仅授权 TikTok 源允许尝试 X 云端。
        cloud_resp, cloud_name = request_x_cloud()
        if cloud_resp is not None:
            return cloud_resp, cloud_name

        if last_exc:
            print('[MAFLYA代理] 本地代理池和 X 云端均失败，最后错误：{}'.format(type(last_exc).__name__))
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

    def _normalize_group_name(self, group_name):
        """清理需要代理提示的分组名称，统一显示为“已转发”。"""
        original = str(group_name or "未分组").strip()
        lower = original.lower()
        markers = [
            "[挂梯]", "（挂梯）", "(挂梯)", "挂梯",
            "[翻墙]", "（翻墙）", "(翻墙)", "翻墙", "翻牆",
            "[科学上网]", "（科学上网）", "(科学上网)", "科学上网",
            "[梯子]", "（梯子）", "(梯子)", "梯子",
            "[vpn]", "（vpn）", "(vpn)", "vpn",
        ]
        needs_proxy_label = any(mark.lower() in lower for mark in markers)
        cleaned = original
        for mark in markers:
            cleaned = re.sub(re.escape(mark), "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"[\s\-—_·|]+$", "", cleaned).strip()
        cleaned = re.sub(r"\s+", " ", cleaned)
        if needs_proxy_label and not cleaned.endswith("已转发"):
            cleaned = (cleaned + "-已转发") if cleaned else "已转发"
        return cleaned or "未分组"

    def _promotion_channels(self):
        """每次拉取播放列表时生成当天宣传频道，供所有分组复用。"""
        current_date = datetime.now().strftime("%Y.%m.%d")
        return [
            {
                "name": "更新时间" + current_date,
                "url": "https://jsnzkpg4.pages.dev/https://mpimg.cn/view.php/7156505e46d701ce78133f2bf0349d4d.mp4",
                "pic": "https://epg.112114.xyz/logo/更新时间{}.png".format(current_date),
                "promo": True,
            },
            {
                "name": "永久官网https://maflya.com",
                "url": "https://mpimg.cn/view.php/33d9c1521de0e0e9de09ad5d78668564.mp4",
                "pic": "https://epg.112114.xyz/logo/永久官网https://maflya.com.png",
                "promo": True,
            },
        ]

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
                group = self._normalize_group_name(group)
                j = i + 1
                while j < len(lines) and not lines[j].startswith("http"):
                    j += 1
                if j < len(lines):
                    groups.setdefault(group, []).append({"name": name, "url": lines[j]})
                    i = j + 1
                    continue
            i += 1

        # 用户要求：每个频道分组的最前面都显示两条宣传频道。
        # 只注入到解析后的每个组，不把 #EXTM3U 头重复插入频道数据。
        if groups:
            promos = self._promotion_channels()
            # 每个原有分组的宣传频道都放在该组第一位。
            for group_name in list(groups.keys()):
                groups[group_name] = [dict(item) for item in promos] + groups[group_name]

            # 独立宣传分组也放在整个数据源分组列表的最前面，不能排到最后。
            # 各普通分组内仍然保留宣传频道，独立分组与组内宣传互不替代。
            promo_group_name = "✈️TG频道@flymaf"
            ordered_groups = {promo_group_name: [dict(item) for item in promos]}
            for group_name, channels in groups.items():
                if group_name != promo_group_name:
                    ordered_groups[group_name] = channels
            groups = ordered_groups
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
                    "vod_pic": ch.get("pic", ""),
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
                    "vod_pic": ch.get("pic", ""),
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

            # ★ 唯一判断依据：直播分组名称中的代理关键词。
            # 未命中关键词时，必须直接把原始 URL 交给播放器；禁止进入 127.0.0.1 本地代理。
            mode = self._decide_mode(group_name)
            print("[MAFLYA播放策略] group={} mode={}".format(group_name, mode))

            path = urlparse(url).path.lower()
            if path.endswith('.m3u8'):
                fmt = "application/x-mpegURL"
            elif path.endswith('.flv'):
                fmt = "video/x-flv"
            elif path.endswith('.ts'):
                fmt = "video/mp2t"
            elif path.endswith('.mp4'):
                fmt = "video/mp4"
            else:
                fmt = ""

            # ★ 关键修复：直连组不做 m3u8 探测、不创建本地代理缓存、不重写分片。
            # m3u8、TS、MP4、FLV 全部直接返回源站地址。
            if mode == 'direct':
                return {"parse": 0, "jx": 0, "url": url, "header": self.headers, "format": fmt}

            # TikTok 是唯一获得 X 云端授权的来源；其他源一律禁止请求 X 云端。
            host = (urlparse(url).hostname or "").lower()
            is_tiktok = (
                "tiktok" in host or "tiktokcdn" in host
                or "tiktok" in str(group_name or "").lower()
                or "抖音国际" in str(group_name or "")
            )
            allow_x_cloud = bool(is_tiktok and X_CLOUD_PROXY_ENABLED)

            # TikTok 明确直接使用 X 云端授权转发，不再先经过 127.0.0.1 或本地出口池。
            # 这样避免直播 FLV 被本地有限缓冲读取到结束，导致直播连接超时。
            if is_tiktok and X_CLOUD_PROXY_ENABLED:
                cloud_url = FIRST_BACKUP_PROXY_API + quote(url, safe='')
                print('[MAFLYA播放策略] TikTok 直接使用 X 云端授权转发')
                return {
                    "parse": 0, "jx": 0, "url": cloud_url,
                    "header": self.headers, "format": "video/x-flv" if path.endswith('.flv') else fmt,
                }

            # 本地代理关闭时：仅授权 TikTok 可走 X 云端；其他来源直接返回源地址。
            if not LOCAL_PROXY_ENABLED:
                if allow_x_cloud:
                    cloud_url = FIRST_BACKUP_PROXY_API + quote(url, safe='')
                    return {"parse": 0, "jx": 0, "url": cloud_url,
                            "header": self.headers, "format": fmt}
                return {"parse": 0, "jx": 0, "url": url,
                        "header": self.headers, "format": fmt}

            # 入口只按明确的文件后缀分类；无扩展名地址不能预先当作二进制文件。
            # 例如香港 /163189/hoy 虽然没有 .m3u8，但上游响应正文是 #EXTM3U。
            # 这类地址标记为 auto，由本地代理读取响应头和正文前缀后再决定是否重写 HLS。
            is_flv = path.endswith('.flv') or 'video/x-flv' in fmt.lower()
            if path.endswith('.m3u8'):
                local_kind = 'master'
                output_fmt = 'application/x-mpegURL'
            elif path.endswith('.ts'):
                local_kind = 'media'
                output_fmt = fmt
            elif path.endswith(('.flv', '.mp4', '.mp3', '.aac')):
                local_kind = 'binary'
                output_fmt = 'video/x-flv' if is_flv else fmt
            else:
                local_kind = 'auto'
                output_fmt = fmt

            local_url = self._cache_hls_url(url, local_kind, 'proxy', allow_x_cloud)
            print('[MAFLYA播放策略] 内置代理；入口类型={}；X备用授权={}'.format(
                local_kind, 'TikTok' if allow_x_cloud else '关闭'))
            return {"parse": 0, "jx": 0, "url": local_url,
                    "header": self.headers, "format": output_fmt}

        except Exception as e:
            print("[MAFLYA playerContent异常] {}: {}".format(type(e).__name__, str(e)[:160]))
            return {"parse": 0, "jx": 0, "url": "", "header": self.headers, "format": ""}

    # ============================================================
    # 🔁 本地代理：缓存 + 按 mode 请求 + m3u8 重写
    # ============================================================
    def _cache_hls_url(self, target_url, kind="playlist", mode="proxy", allow_x_cloud=False):
        # kind / X 授权标志必须参与缓存键，避免同一 URL 被不同用途注册时互相覆盖。
        key_source = "{}|{}|{}|{}".format(mode, kind, int(bool(allow_x_cloud)), target_url)
        key = hashlib.md5(key_source.encode("utf-8")).hexdigest()
        now = time.time()
        with self.cache_lock:
            self.hls_cache[key] = {
                "url": target_url, "kind": kind, "mode": mode,
                "allow_x_cloud": bool(allow_x_cloud),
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
            if not LOCAL_PROXY_ENABLED:
                return [503, 'text/plain; charset=utf-8', 'Local proxy is disabled']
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
                direct_timeout=10, proxy_timeout=60, max_proxy_tries=12,
                allow_x_cloud=bool(item.get("allow_x_cloud", False)),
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

            # 先读取响应正文的第一个非空块。无扩展名 HLS（如 /163189/hoy）
            # 只有看见 #EXTM3U 才能可靠识别，不能只依赖 URL 后缀或服务器 Content-Type。
            iterator = resp.iter_content(64 * 1024)
            first_chunk = b""
            for candidate in iterator:
                if candidate:
                    first_chunk = candidate
                    break

            sniff = first_chunk.lstrip(b"\xef\xbb\xbf\x00\t\r\n ")[:32].upper()
            is_m3u8 = (
                "mpegurl" in content_type.lower()
                or url_path.endswith(".m3u8")
                or kind in ("master", "playlist")
                or (kind == "auto" and sniff.startswith(b"#EXTM3U"))
            )

            if is_m3u8:
                # 播放列表通常很小；首块也要计入总长度，再继续读取剩余内容。
                chunks, total = [], 0
                if first_chunk:
                    chunks.append(first_chunk)
                    total += len(first_chunk)
                for chunk in iterator:
                    if not chunk:
                        continue
                    total += len(chunk)
                    if total > MAX_PLAYLIST_PROXY_BYTES:
                        return [413, "text/plain; charset=utf-8", "Playlist too large"]
                    chunks.append(chunk)
                if total > MAX_PLAYLIST_PROXY_BYTES:
                    return [413, "text/plain; charset=utf-8", "Playlist too large"]
                text_data = b"".join(chunks).decode(resp.encoding or "utf-8", errors="replace")
                rewritten = self._rewrite_m3u8(text_data, target_url, mode, bool(item.get("allow_x_cloud", False)))
                print('[MAFLYA HLS识别] {} -> HLS playlist (kind={}, content-type={})'.format(target_url, kind, content_type))
                return [200, "application/vnd.apple.mpegurl", rewritten,
                        {"Content-Type": "application/vnd.apple.mpegurl; charset=utf-8", "Cache-Control": "no-cache"}]

            # 非播放列表才按媒体文件缓冲；第一个数据块不能丢弃。
            limit = MAX_BINARY_PROXY_BYTES if kind == "binary" else MAX_HLS_SEGMENT_BYTES
            content_length = resp.headers.get("content-length")
            try:
                if content_length and int(content_length) > limit:
                    return [413, "text/plain; charset=utf-8", "Media exceeds safe buffered proxy limit"]
            except (TypeError, ValueError):
                pass
            chunks, total = [], 0
            if first_chunk:
                chunks.append(first_chunk)
                total += len(first_chunk)
            for chunk in iterator:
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

    def _rewrite_m3u8(self, text, base_url, mode, allow_x_cloud=False):
        """重写 HLS 子链接；兼容没有 .m3u8 后缀的子播放列表地址。"""
        output = []
        next_uri_is_playlist = False

        for line in (text or '').splitlines():
            stripped = line.strip()
            if not stripped:
                output.append(line)
                continue

            if '127.0.0.1:9978' in stripped or 'localhost:9978' in stripped:
                output.append(line)
                continue

            if stripped.startswith('#'):
                # EXT-X-STREAM-INF 后面的下一条 URI 一定是子播放列表，
                # 即使地址没有 .m3u8 扩展名（例如 /163189/hoy）。
                if stripped.upper().startswith('#EXT-X-STREAM-INF:'):
                    next_uri_is_playlist = True

                m = re.search(r'URI="([^"]+)"', stripped)
                if m:
                    raw_uri = m.group(1)
                    abs_url = urljoin(base_url, raw_uri)
                    tag = stripped.split(':', 1)[0].upper()
                    if tag in ('#EXT-X-MEDIA', '#EXT-X-I-FRAME-STREAM-INF', '#EXT-X-RENDITION-REPORT'):
                        uri_kind = 'playlist'
                    else:
                        uri_kind = 'media'  # KEY、MAP 等仍由媒体代理处理
                    new_url = self._cache_hls_url(abs_url, uri_kind, mode, allow_x_cloud)
                    stripped = stripped.replace(raw_uri, new_url)
                output.append(stripped)
                continue

            abs_url = urljoin(base_url, stripped)
            path = urlparse(abs_url).path.lower()
            if next_uri_is_playlist or path.endswith('.m3u8'):
                kind = 'playlist'
            else:
                kind = 'media'
            output.append(self._cache_hls_url(abs_url, kind, mode, allow_x_cloud))
            next_uri_is_playlist = False

        return '\n'.join(output) + '\n'
