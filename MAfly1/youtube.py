# coding=utf-8
import re
import json
import time
import base64
import requests
import datetime
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import quote, urljoin
from base.spider import Spider as BaseSpider

# ============================================================
# 📺 OKTVBox YouTube 直播与点播源 Python 爬虫 (全量显式旗舰完美修复版)
# ============================================================

# 1. 首页 EPG 地址配置
HEADER_EPG = "https://gitee.com/gsls200808/xmltvepg/raw/master/e9.xml.gz"

# 2. 首页宣传视频源地址
HEADER_PROMO_1_URL = "https://jsnzkpg4.pages.dev/https://mpimg.cn/view.php/7156505e46d701ce78133f2bf0349d4d.mp4"
HEADER_PROMO_2_URL = "https://mpimg.cn/view.php/33d9c1521de0e0e9de09ad5d78668564.mp4"

# 3. 首页背景图与宣传LOGO/播放器台标
HEADER_PROMO_BG = "https://seep.eu.org/https://www.maflya.com/MAfly1/pic/logo-png.png"
PROMO_LOGO_PIC = "https://seep.eu.org/https://www.maflya.com/MAfly1/pic/logo-png.png"
TV_LOGO_WATERMARK = "https://seep.eu.org/https://www.maflya.com/MAfly1/pic/alien_8bit.gif"

# ============================================================
# ⚙️ 功能开关配置：S5 代理总开关 (True 为开启，False 为完全关闭)
# ============================================================
USE_SOCKS5 = False

# 单次拉取媒体字节数上限 (4MB)
VOD_MAX_CHUNK_BYTES = 4 * 1024 * 1024

# ============================================================
# 📺 YouTube 频道独立配置字典（显式展开）
# ============================================================
CHANNEL_LOGOS = {
    "promo_1": PROMO_LOGO_PIC,
    "promo_2": PROMO_LOGO_PIC,
    "Jxk39FR22so": "",
    "vYRfQo6JMxc": "",
    "gCNeDWCI0vo": "",
    "LuKwFajn37U": "",
    "Ry--eMIjYLQ": "",
    "SIYoSJ-KvHQ": "",
    "ouGgxvUNhok": "",
    "PUqkUzXEtuI": "",
    "wKolkRh5-_k": "",
    "DP8Esat08rs": "",
    "N9FnqYgXuHo": "",
    "EOJQdKv-dIs": "",
    "GybSrkCk0wo": "",
    "wIicpuUDgv4": "",
    "YyOrp1NBkDM": "",
    "m_dhMSvUCIc": "",
    "o_-hSMgpAzs": "",
    "2mCSYvcfhtc": "",
    "kMwoV2js-B4": "",
    "E0zhe2gkXBs": "",
    "V1p33hqPrUk": "",
    "1I2iq41Akmo": "",
    "vr3XyVCR4T0": "",
    "hg4nYb3jE9A": "",
    "jD79P0pWBc4": "",
    "wM0g8EoUZ_E": "",
    "ylYJSBUgaMA": "",
    "yeYC0mbSIOo": "",
    "6IquAgfvYmc": "",
    "w87VGpgd90U": "",
    "yAUQQ0DhPxI": "",
    "5n0y6b0Q25o": "",
    "xLqt2p6Dowo": "",
    "wAUx3pywTt8": "",
    "UgOi92IvONg": "",
    "HEYnMz9zGhY": "",
    "NyrdWXddfR4": "",
    "K2qsju6byIg": "",
    "OhA_G0s9pqw": "",
    "6ZowCmLBcMY": "",
    "FS7IPxmfEms": "",
    "epaQ9FmRooc": "",
    "hWWFQd9aMvc": "",
    "eHkFgEVwefI": "",
    "XWQTHTOj6VU": "",
    "Y_OIcysppaA": "",
    "KSIwUaDOl3A": "",
    "xJv_2lF1eb4": "",
    "jgUdjPLf2tY": "",
    "xCHeilSLxHU": "",
    "aAZ3-OZb5K4": "",
    "gahE0BDf_uc": "",
    "8TBKZE3rd1Y": "",
    "Bn7GsaDY614": "",
    "9m-_A7ubjLQ": "",
    "Oc51BmM0dq0": "",
    "E3XJOvJMXBY": "",
}

# ============================================================
# 📺 YouTube 频道分类配置（全量显式展开所有大类与明细）
# ============================================================
CHANNEL_GROUPS = {
    "国际新闻": [
        ("Jxk39FR22so", "CGTN LIVE"),
        ("vYRfQo6JMxc", "United Nations联合国"),
        ("gCNeDWCI0vo", "Al Jazeera English"),
        ("LuKwFajn37U", "DW News"),
        ("Ry--eMIjYLQ", "凤凰卫视"),
    ],
    "儿歌/音乐": [
        ("SIYoSJ-KvHQ", "YOASOBI - STATION"),
        ("ouGgxvUNhok", "432Hz + 963Hz + 528Hz 深层疗愈"),
        ("PUqkUzXEtuI", "黃明志千萬點閱神曲精選"),
        ("wKolkRh5-_k", "古风歌曲合集"),
        ("DP8Esat08rs", "金庸武俠大戲"),
        ("N9FnqYgXuHo", "戲腔集合"),
        ("EOJQdKv-dIs", "【五音療癒】百病生於氣，止於音｜宮商角徵羽・疏肝解鬱・清心安神・健脾祛濕・舒緩焦慮內耗｜Chinese Zen Music・癒し音楽"),
        ("GybSrkCk0wo", "GREGORIAN TECHNO III"),
    ],
    "台湾新闻/财经/宗教": [
        ("wIicpuUDgv4", "正德电视台"),
        ("YyOrp1NBkDM", "生命电视台"),
        ("m_dhMSvUCIc", "TVBS NEWS"),
        ("o_-hSMgpAzs", "TVBS NEWS1"),
        ("2mCSYvcfhtc", "TVBS 新闻HD"),
        ("kMwoV2js-B4", "三立财经"),
        ("E0zhe2gkXBs", "东森LIVE"),
        ("V1p33hqPrUk", "东森新闻"),
        ("1I2iq41Akmo", "东森财经"),
        ("vr3XyVCR4T0", "中天新闻"),
        ("hg4nYb3jE9A", "公视新闻"),
        ("jD79P0pWBc4", "台视新闻"),
        ("wM0g8EoUZ_E", "华视新闻"),
        ("ylYJSBUgaMA", "民视新闻"),
        ("yeYC0mbSIOo", "三立新闻网"),
        ("6IquAgfvYmc", "环宇新闻"),
        ("w87VGpgd90U", "环宇新闻台湾台"),
        ("yAUQQ0DhPxI", "环宇财经"),
        ("5n0y6b0Q25o", "镜新闻"),
        ("xLqt2p6Dowo", "非凡财经"),
        ("wAUx3pywTt8", "USTV非凡電視"),
    ],
    "电视剧": [
        ("UgOi92IvONg", "86版 西游记"),
        ("HEYnMz9zGhY", "楊麗花歌仔戲24小時不無聊直播"),
    ],
    "台湾电视剧/综艺": [
        ("NyrdWXddfR4", "台湾奇案"),
        ("K2qsju6byIg", "藍色水玲瓏"),
        ("OhA_G0s9pqw", "現代嘉慶君"),
        ("6ZowCmLBcMY", "台灣靈異事件"),
    ],
    "科技分享": [
        ("FS7IPxmfEms", "不良林"),
        ("epaQ9FmRooc", "jc-nf那坨"),
        ("hWWFQd9aMvc", "爱分享的小企鹅"),
    ],
    "宗教/佛经": [
        ("eHkFgEVwefI", "華藏衛視"),
        ("XWQTHTOj6VU", "悟道法師講經直播台"),
        ("Y_OIcysppaA", "大悲咒"),
        ("KSIwUaDOl3A", "心经 The Heart Sutra"),
        ("xJv_2lF1eb4", "地藏菩薩本願經"),
        ("jgUdjPLf2tY", "地藏王菩薩心咒"),
        ("xCHeilSLxHU", "綠度母心咒 108遍"),
        ("aAZ3-OZb5K4", "《安土地真言108遍"),
        ("gahE0BDf_uc", "金剛薩埵百字明咒21遍"),
        ("8TBKZE3rd1Y", "九天應元雷聲普化天尊"),
        ("Bn7GsaDY614", "《八大神咒》孟圆辉"),
        ("9m-_A7ubjLQ", "妙觉 24/7 佛曲电台"),
        ("Oc51BmM0dq0", "齊豫 清淨心靈 經典佛曲"),
        ("E3XJOvJMXBY", "12部经典佛经咒语净心合集"),
    ],
}

# ============================================================
# 📺 动态播放列表频道配置
# 键为频道 handle（不含 @），首次使用时可留空 ucid，自动解析
# ============================================================
DYNAMIC_PLAYLIST_CHANNELS = {
    "8-hkmovie": {
        "name": "8-hkmovie 播放列表",
        "handle": "@8-hkmovie",
        "ucid": "",
    },
}

# ============================================================
# 🌐 YouTube 代理配置（全量显式展开 SOCKS5 与所有备用代理）
# ============================================================
SOCKS5_PROXIES = [
    "socks5://u8628475611:3e6nK5ESpJmSZ5sK@45.192.242.201:8888",
    "socks5://test:test@145.239.65.119:20137",
]

PRIMARY_PROXIES = [
    "http://192.168.10.2:20171",       # 本地软路由设置为这个IP,优选读取整个代理在往下
    "https://fan.240104.xyz:443",       # HK香港
    "https://fan.226278.xyz:443",       # US美国
    "https://103.97.88.154:443",       # 荷兰_1
    "https://137.175.22.88:443",       # US美国2
]

BACKUP_PROXIES = [
    "https://102.244.78.61:8086",     # 喀麦隆-02
    "https://24.142.229.178:8090 ",      # 美国_3
    "https://138.199.35.219:9002",      # 美国_13
]


def get_base_proxy_candidates():
    seen = set()
    candidates = []
    active_s5 = SOCKS5_PROXIES if USE_SOCKS5 else []
    for p in active_s5 + PRIMARY_PROXIES + BACKUP_PROXIES:
        if p and p not in seen:
            seen.add(p)
            candidates.append(p)
    return candidates


DEBUG_LOG = '/sdcard/Download/ytb_live_debug.log'


def debug_log(message, data=None):
    if not DEBUG_LOG:
        return
    try:
        line = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {message}"
        if data is not None:
            if isinstance(data, (dict, list)):
                line += ' ' + json.dumps(data, ensure_ascii=False, default=str)
            else:
                line += ' ' + str(data)
        with open(DEBUG_LOG, 'a', encoding='utf-8') as f:
            f.write(line + '\n')
    except Exception:
        pass


def get_proxies_dict(proxy):
    if not proxy:
        return None
    return {'http': proxy, 'https': proxy}


class Spider(BaseSpider):
    def getName(self):
        return 'YouTube直播点播'

    def init(self, extend=""):
        self.default_ua = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36'
        self.headers = {
            'User-Agent': self.default_ua,
            'Accept-Language': 'zh-TW,zh;q=0.9,en-US;q=0.8,en;q=0.7',
            'Referer': 'https://www.youtube.com/'
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)

        self.hls_cache = {}
        self.hls_key_seq = 0
        self.hls_ttl = {
            'master': 6 * 3600,
            'playlist': 6 * 3600,
            'media': 300,
            'vod': 600,
            'pic': 3600,
        }
        self.proxy_health_status = {}
        self.sorted_proxies = get_base_proxy_candidates()

        threading.Thread(target=self._check_proxies_async, daemon=True).start()

    def _check_proxies_async(self):
        try:
            base_list = get_base_proxy_candidates()
            latencies = {}
            with ThreadPoolExecutor(max_workers=16) as executor:
                future_to_proxy = {
                    executor.submit(self._test_proxy, proxy): proxy
                    for proxy in base_list
                }
                for future in as_completed(future_to_proxy):
                    proxy = future_to_proxy[future]
                    try:
                        lat = future.result()
                        if lat is not None:
                            latencies[proxy] = lat
                            self.proxy_health_status[proxy] = {'ok': True, 'latency': lat}
                    except Exception:
                        pass

            sorted_by_speed = sorted(base_list, key=lambda p: latencies.get(p, 999.0))
            if sorted_by_speed:
                self.sorted_proxies = sorted_by_speed
        except Exception:
            pass

    def _test_proxy(self, proxy):
        try:
            start = time.time()
            proxies = get_proxies_dict(proxy)
            resp = requests.get(
                'https://www.youtube.com/generate_204',
                headers={'User-Agent': self.default_ua},
                proxies=proxies,
                timeout=2.5
            )
            if resp.status_code == 204:
                return time.time() - start
            return None
        except Exception:
            return None

    def iter_proxies_in_order(self, preferred_proxy=None):
        seen = set()
        if preferred_proxy and preferred_proxy not in seen:
            seen.add(preferred_proxy)
            yield preferred_proxy
        proxies_to_try = self.sorted_proxies if getattr(self, 'sorted_proxies', None) else get_base_proxy_candidates()
        for p in proxies_to_try:
            if p and p not in seen:
                seen.add(p)
                yield p

    def request_with_proxy_fallback(self, method, url, preferred_proxy=None, max_proxies=None, **kwargs):
        kwargs.setdefault('timeout', 6)
        headers = kwargs.pop('headers', None) or {}
        req_headers = self.headers.copy()
        req_headers.update(headers)
        kwargs['headers'] = req_headers

        retry_status_codes = {408, 425, 429, 500, 502, 503, 504}
        last_exception = None
        tried = 0

        for proxy in self.iter_proxies_in_order(preferred_proxy=preferred_proxy):
            if max_proxies is not None and tried >= max_proxies:
                break
            tried += 1
            proxies = get_proxies_dict(proxy)
            kwargs['proxies'] = proxies
            try:
                response = self.session.request(method, url, **kwargs)
                if response.status_code in (200, 206):
                    return response, proxy
                elif response.status_code in retry_status_codes:
                    continue
                else:
                    return response, proxy
            except (requests.exceptions.Timeout, requests.exceptions.ConnectionError, requests.exceptions.RequestException) as e:
                last_exception = e
                continue

        if last_exception:
            raise last_exception
        return None, None

    def _get_current_date_str(self):
        return datetime.datetime.now().strftime("%Y.%m.%d")

    def _get_promo_items(self):
        date_str = self._get_current_date_str()
        promo_1_name = f"更新时间{date_str}"
        promo_1_pic = self.get_channel_logo("promo_1") or PROMO_LOGO_PIC

        promo_2_name = "永久官网https://maflya.com"
        promo_2_pic = self.get_channel_logo("promo_2") or PROMO_LOGO_PIC

        return [
            {
                "vod_id": "promo_1",
                "vod_name": promo_1_name,
                "vod_pic": self._get_proxy_pic_url(promo_1_pic),
                "vod_remarks": "📢宣传",
                "style": {"type": "rect", "ratio": 1.33}
            },
            {
                "vod_id": "promo_2",
                "vod_name": promo_2_name,
                "vod_pic": self._get_proxy_pic_url(promo_2_pic),
                "vod_remarks": "🌐官网",
                "style": {"type": "rect", "ratio": 1.33}
            }
        ]

    def get_channel_logo(self, channel_id):
        return CHANNEL_LOGOS.get(channel_id, "").strip()

    def homeContent(self, filter):
        classes = [{"type_id": name, "type_name": name} for name in CHANNEL_GROUPS.keys()]

        # 追加动态播放列表频道
        for key, meta in DYNAMIC_PLAYLIST_CHANNELS.items():
            classes.append({
                "type_id": f"dyn_pl:{key}",
                "type_name": meta["name"]
            })

        result = {
            "class": classes,
            "header": {
                "epg": HEADER_EPG,
                "background": HEADER_PROMO_BG,
                "lines": self._get_promo_items()
            }
        }
        return result

    def homeVideoContent(self):
        promo_list = self._get_promo_items()
        first_group = list(CHANNEL_GROUPS.keys())[0]
        category_res = self.categoryContent(first_group, "1", False, {})
        cat_list = category_res.get("list", [])

        combined_list = promo_list + cat_list
        return {
            "list": combined_list,
            "page": 1,
            "pagecount": 1,
            "limit": len(combined_list),
            "total": len(combined_list)
        }

    def categoryContent(self, tid, pg, filter, extend):
        # ---- 动态播放列表频道：返回该频道下的播放列表作为子分类 ----
        if tid.startswith("dyn_pl:"):
            return self._dynamic_playlist_categories(tid.split(":", 1)[1])

        # ---- 原有硬编码分类逻辑 ----
        items = []
        channels = CHANNEL_GROUPS.get(tid, [])
        for vid, name in channels:
            custom_logo = self.get_channel_logo(vid)
            pic_url = custom_logo if custom_logo else f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"

            items.append({
                "vod_id": vid,
                "vod_name": name,
                "vod_pic": self._get_proxy_pic_url(pic_url),
                "vod_remarks": "LIVE/VOD"
            })
        return {"list": items, "page": 1, "pagecount": 1, "limit": len(items), "total": len(items)}

    def detailContent(self, ids):
        vid = ids[0]

        # ---- 播放列表详情：展开为该列表下的视频列表 ----
        if vid.startswith("playlist:"):
            return self._playlist_detail(vid.split(":", 1)[1])

        # ---- 原有 promo / 频道逻辑 ----
        if vid == "promo_1":
            date_str = self._get_current_date_str()
            promo_1_pic = self.get_channel_logo("promo_1") or PROMO_LOGO_PIC
            return {"list": [{
                "vod_id": "promo_1",
                "vod_name": f"更新时间{date_str}",
                "vod_pic": self._get_proxy_pic_url(promo_1_pic),
                "vod_play_from": "OKTVBox宣传",
                "vod_play_url": f"宣传视频1${HEADER_PROMO_1_URL}"
            }]}
        elif vid == "promo_2":
            promo_2_pic = self.get_channel_logo("promo_2") or PROMO_LOGO_PIC
            return {"list": [{
                "vod_id": "promo_2",
                "vod_name": "永久官网https://maflya.com",
                "vod_pic": self._get_proxy_pic_url(promo_2_pic),
                "vod_play_from": "OKTVBox宣传",
                "vod_play_url": f"宣传视频2${HEADER_PROMO_2_URL}"
            }]}

        name = vid
        for group_channels in CHANNEL_GROUPS.values():
            for ch_vid, ch_name in group_channels:
                if ch_vid == vid:
                    name = ch_name
                    break

        custom_logo = self.get_channel_logo(vid)
        pic_url = custom_logo if custom_logo else f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"

        return {"list": [{
            "vod_id": vid,
            "vod_name": name,
            "vod_pic": self._get_proxy_pic_url(pic_url),
            "vod_play_from": "YouTube直播点播",
            "vod_play_url": f"直播点播线路${vid}@vod"
        }]}

    def playerContent(self, flag, pid, vipFlags):
        raw_pid = pid.split('$')[-1]
        video_id = raw_pid.rsplit('@', 1)[0] if '@' in raw_pid else raw_pid

        if video_id.endswith('.mp4') or video_id.startswith('http://') or video_id.startswith('https://'):
            return {
                "parse": 0,
                "jx": 0,
                "url": video_id,
                "header": self.headers,
                "logo": TV_LOGO_WATERMARK
            }

        stream_info = self._get_video_stream_info(video_id)
        media_url = stream_info.get('url', '')
        used_proxy = stream_info.get('proxy')
        used_ua = stream_info.get('user_agent') or self.default_ua
        is_live_hls = stream_info.get('is_hls', False)

        debug_log(f"playerContent vid={video_id}", {
            "is_live_hls": is_live_hls,
            "has_url": bool(media_url),
            "proxy": used_proxy,
            "client": stream_info.get('client', '')
        })

        if media_url:
            kind = 'master' if is_live_hls else 'vod'
            play_url = self._cache_hls_url(
                media_url,
                video_id=video_id,
                kind=kind,
                proxy=used_proxy,
                user_agent=used_ua
            )
            req_headers = self.headers.copy()
            req_headers['User-Agent'] = used_ua
            return {
                "parse": 0,
                "jx": 0,
                "url": play_url,
                "header": req_headers,
                "format": "application/x-mpegURL" if is_live_hls else "",
                "logo": TV_LOGO_WATERMARK
            }

        debug_log(f"fallback parse=1 for vid={video_id}")
        return {
            "parse": 1,
            "url": f'https://www.youtube.com/watch?v={video_id}',
            "header": self.headers,
            "logo": TV_LOGO_WATERMARK
        }

    def _pick_best_vod_url(self, streaming_data):
        """优先挑选带音频的 progressive 完整流，其次挑音频/MP4 流"""
        formats = streaming_data.get('formats') or []
        progressive_candidates = []
        for fmt in formats:
            url = (fmt.get('url') or '').strip()
            if not url:
                continue
            mime = (fmt.get('mimeType') or '').lower()
            is_mp4 = 1 if 'video/mp4' in mime else 0
            has_audio = 1 if (fmt.get('audioQuality') or 'audio' in mime or 'mp4a' in mime) else 0
            bitrate = fmt.get('bitrate') or fmt.get('averageBitrate') or 0
            progressive_candidates.append((has_audio, is_mp4, bitrate, url))

        if progressive_candidates:
            progressive_candidates.sort(key=lambda x: (x[0], x[1], x[2]), reverse=True)
            return progressive_candidates[0][3]

        adaptive = streaming_data.get('adaptiveFormats') or []
        fallback_candidates = []
        for fmt in adaptive:
            url = (fmt.get('url') or '').strip()
            if not url:
                continue
            mime = (fmt.get('mimeType') or '').lower()
            is_audio = 1 if ('audio/mp4' in mime or fmt.get('audioQuality')) else 0
            is_mp4 = 1 if 'video/mp4' in mime else 0
            bitrate = fmt.get('bitrate') or fmt.get('averageBitrate') or 0
            fallback_candidates.append((max(is_audio, is_mp4), bitrate, url))

        if fallback_candidates:
            fallback_candidates.sort(key=lambda x: (x[0], x[1]), reverse=True)
            return fallback_candidates[0][2]

        return ''

    def _get_video_stream_info(self, video_id):
        watch_url = f'https://www.youtube.com/watch?v={video_id}'
        for proxy in self.iter_proxies_in_order():
            proxies = get_proxies_dict(proxy)
            info = self._try_player_api_with_single_proxy(video_id, watch_url, proxy, proxies)
            if info and info.get('url'):
                return info
            page_url = self._try_page_extract_with_single_proxy(watch_url, proxies)
            if page_url:
                is_hls = ('.m3u8' in page_url or 'manifest' in page_url) and 'googlevideo.com' not in page_url
                return {
                    'url': page_url,
                    'proxy': proxy,
                    'user_agent': self.default_ua,
                    'is_hls': is_hls,
                    'client': 'page'
                }
        return {}

    def _try_player_api_with_single_proxy(self, video_id, watch_url, proxy, proxies):
        try:
            resp = self.session.get(watch_url, proxies=proxies, timeout=6)
            if resp.status_code != 200:
                return None
            page = resp.text
            api_key_match = re.search(r'"INNERTUBE_API_KEY":"([^"]+)"', page)
            if not api_key_match:
                return None
            api_key = api_key_match.group(1)
            api_url = f'https://www.youtube.com/youtubei/v1/player?key={api_key}'

            client_configs = [
                (
                    'android',
                    {'clientName': 'ANDROID', 'clientVersion': '21.02.35', 'androidSdkVersion': 30},
                    'com.google.android.youtube/21.02.35 (Linux; U; Android 11) gzip'
                ),
                (
                    'ios',
                    {'clientName': 'IOS', 'clientVersion': '19.29.1', 'deviceMake': 'Apple', 'deviceModel': 'iPhone14,2'},
                    'com.google.ios.youtube/19.29.1 (iPhone14,2; U; CPU iOS 17_5_1 like Mac OS X; en_US)'
                ),
                (
                    'tv_embedded',
                    {'clientName': 'TVHTML5_SIMPLY_EMBEDDED_PLAYER', 'clientVersion': '2.0'},
                    self.default_ua
                ),
                (
                    'web',
                    {'clientName': 'WEB', 'clientVersion': '2.20240310.01.00'},
                    self.default_ua
                ),
            ]
            for client_tag, config, ua in client_configs:
                try:
                    payload = {
                        'context': {'client': config},
                        'videoId': video_id,
                        'contentCheckOk': True,
                        'racyCheckOk': True,
                    }
                    req_headers = {
                        'Content-Type': 'application/json',
                        'User-Agent': ua,
                    }
                    api_resp = self.session.post(
                        api_url,
                        json=payload,
                        headers=req_headers,
                        proxies=proxies,
                        timeout=6
                    )
                    if api_resp.status_code == 200:
                        data = api_resp.json()
                        playability = (data.get('playabilityStatus') or {}).get('status', '')
                        if playability and playability not in ('OK', 'LIVE_STREAM_OFFLINE'):
                            continue

                        streaming_data = data.get('streamingData') or {}

                        # 1. 实时直播 HLS
                        hls = (streaming_data.get('hlsManifestUrl') or '').strip()
                        if hls:
                            return {
                                'url': hls,
                                'proxy': proxy,
                                'user_agent': ua,
                                'is_hls': True,
                                'client': client_tag
                            }

                        # 2. 非直播点播/音乐合集直链
                        vod_url = self._pick_best_vod_url(streaming_data)
                        if vod_url:
                            return {
                                'url': vod_url,
                                'proxy': proxy,
                                'user_agent': ua,
                                'is_hls': False,
                                'client': client_tag
                            }
                except Exception:
                    continue
        except Exception as e:
            debug_log(f"_try_player_api_with_single_proxy error for {video_id}:", str(e))
        return None

    def _try_page_extract_with_single_proxy(self, watch_url, proxies):
        try:
            resp = self.session.get(watch_url, proxies=proxies, timeout=6)
            if resp.status_code == 200:
                return self._extract_urls_from_page(resp.text)
        except Exception:
            pass
        return ''

    def _extract_urls_from_page(self, page):
        if not page:
            return ''
        match = re.search(r'"hlsManifestUrl"\s*:\s*"(https:[^"]+)"', page)
        if match:
            return match.group(1).replace(r'\/', '/')

        urls = re.findall(r'"url"\s*:\s*"(https://[^"]+?googlevideo\.com[^"]+)"', page)
        if urls:
            return urls[0].replace(r'\/', '/')

        matches = re.findall(r'"(https://[^"]*?\.m3u8[^"]*)"', page)
        if matches:
            return matches[0].replace(r'\/', '/')
        return ''

    def _get_proxy_pic_url(self, original_url):
        if not original_url:
            return ""
        encoded = base64.b64encode(original_url.encode('utf-8')).decode('utf-8')
        return f'http://127.0.0.1:9978/proxy?do=py&type=pic&url={encoded}'

    # ============================================================
    # 🆕 动态播放列表相关方法
    # ============================================================

    def _resolve_channel_ucid(self, handle):
        """通过频道 handle（如 @8-hkmovie）解析 UCID"""
        url = f"https://www.youtube.com/{handle}"
        try:
            resp, _ = self.request_with_proxy_fallback("GET", url, timeout=8)
            if resp and resp.status_code == 200:
                # 优先从 meta 标签提取
                m = re.search(r'itemprop="channelId"\s+content="(UC[^"]+)"', resp.text)
                if m:
                    return m.group(1)
                # 兜底从 JSON 中提取
                m = re.search(r'"channelId":"(UC[^"]+)"', resp.text)
                if m:
                    return m.group(1)
        except Exception as e:
            debug_log(f"_resolve_channel_ucid error {handle}: {e}")
        return ""

    def _dynamic_playlist_categories(self, channel_key):
        """返回指定频道下的播放列表作为子分类"""
        meta = DYNAMIC_PLAYLIST_CHANNELS.get(channel_key)
        if not meta:
            return {"list": [], "page": 1, "pagecount": 0, "limit": 0, "total": 0}

        ucid = meta.get("ucid") or self._resolve_channel_ucid(meta["handle"])
        if not ucid:
            debug_log(f"无法解析频道 UCID: {meta['handle']}")
            return {"list": [], "page": 1, "pagecount": 0, "limit": 0, "total": 0}

        cache_key = f"plgrid:{ucid}"
        cached = self.hls_cache.get(cache_key)
        if cached and cached.get("expires", 0) > time.time():
            playlists = cached["data"]
        else:
            playlists = self._fetch_channel_playlists(ucid)
            self.hls_cache[cache_key] = {
                "data": playlists,
                "expires": time.time() + 3600,
            }

        items = []
        for pl in playlists:
            pl_id = pl["id"]
            items.append({
                "vod_id": f"playlist:{pl_id}",
                "vod_name": pl["title"],
                "vod_pic": self._get_proxy_pic_url(pl.get("thumbnail", "")),
                "vod_remarks": "播放列表",
            })

        return {"list": items, "page": 1, "pagecount": 1, "limit": len(items), "total": len(items)}

    def _fetch_channel_playlists(self, ucid):
        """通过 InnerTube browse 获取频道的播放列表网格"""
        channel_url = f"https://www.youtube.com/channel/{ucid}/playlists"
        try:
            resp, _ = self.request_with_proxy_fallback("GET", channel_url, timeout=8)
            if not resp or resp.status_code != 200:
                return []

            params = self._extract_playlists_params(resp.text)
            if not params:
                debug_log(f"未找到 playlists params for {ucid}")
                return []

            return self._browse_playlists_by_params(ucid, params)
        except Exception as e:
            debug_log(f"_fetch_channel_playlists error {ucid}: {e}")
            return []

    def _extract_playlists_params(self, page):
        """从频道页 HTML 中提取 playlists 标签对应的 params"""
        # 优先：找 tabRenderer 中 title 含 Playlist 的 params
        m = re.search(
            r'"tabRenderer".{0,600}?"title":"[^"]*[Pp]laylist[^"]*".{0,600}?"params":"([^"]+)"',
            page, re.DOTALL
        )
        if m:
            return m.group(1)
        # 兜底：取第一个长度合理的 params
        all_params = re.findall(r'"params":"([^"]{20,})"', page)
        return all_params[0] if all_params else ""

    def _browse_playlists_by_params(self, ucid, params):
        payload = {
            "context": {
                "client": {
                    "clientName": "WEB",
                    "clientVersion": "2.20251110.01.00",
                    "hl": "zh-TW",
                    "gl": "TW",
                }
            },
            "browseId": ucid,
            "params": params,
        }
        resp, _ = self.request_with_proxy_fallback(
            "POST",
            "https://www.youtube.com/youtubei/v1/browse?prettyPrint=false",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=8,
        )
        if not resp or resp.status_code != 200:
            return []
        return self._parse_playlist_grid(resp.json())

    def _parse_playlist_grid(self, data):
        """解析播放列表网格：兼容 lockupViewModel（新）和 gridPlaylistRenderer（旧）"""
        results = []

        # 新结构：lockupViewModel，contentType 为 LOCKUP_CONTENT_TYPE_PLAYLIST
        for lockup in self._deep_find(data, "lockupViewModel"):
            if lockup.get("contentType") != "LOCKUP_CONTENT_TYPE_PLAYLIST":
                continue
            pl_id = lockup.get("contentId", "")
            if not pl_id:
                continue
            title = self._lockup_title(lockup) or pl_id
            thumb = self._lockup_thumbnail(lockup)
            results.append({"id": pl_id, "title": title, "thumbnail": thumb})

        if results:
            return results

        # 旧结构：gridPlaylistRenderer
        for renderer in self._deep_find(data, "gridPlaylistRenderer"):
            pl_id = renderer.get("playlistId", "")
            if not pl_id:
                continue
            title = self._runs_text(renderer.get("title")) or pl_id
            thumb = self._deep_thumbnail(renderer)
            results.append({"id": pl_id, "title": title, "thumbnail": thumb})

        return results

    def _playlist_detail(self, playlist_id):
        """将播放列表展开为视频列表，每个视频的 play_url 格式为 videoId@vod"""
        videos, playlist_title = self._fetch_playlist_videos(playlist_id, max_pages=3)

        if not videos:
            return {"list": [{
                "vod_id": f"playlist:{playlist_id}",
                "vod_name": playlist_title or f"播放列表 {playlist_id}",
                "vod_play_from": "YouTube播放列表",
                "vod_play_url": "",
            }]}

        play_urls = "#".join([
            f"{v['title']}${v['id']}@vod"
            for v in videos
        ])

        first = videos[0]
        return {"list": [{
            "vod_id": f"playlist:{playlist_id}",
            "vod_name": playlist_title or f"播放列表 {playlist_id}",
            "vod_pic": self._get_proxy_pic_url(first.get("thumbnail", "")),
            "vod_play_from": "YouTube播放列表",
            "vod_play_url": play_urls,
        }]}

    def _fetch_playlist_videos(self, playlist_id, max_pages=3):
        """通过 browse（browseId = VL+playlistId）分页抓取视频，支持 continuation"""
        videos = []
        playlist_title = ""
        continuation = None

        for _ in range(max_pages):
            payload = {
                "context": {
                    "client": {
                        "clientName": "WEB",
                        "clientVersion": "2.20251110.01.00",
                        "hl": "zh-TW",
                        "gl": "TW",
                    }
                },
            }
            if continuation:
                payload["continuation"] = continuation
            else:
                # 关键：播放列表的 browseId 必须带 VL 前缀
                payload["browseId"] = f"VL{playlist_id}"

            resp, _ = self.request_with_proxy_fallback(
                "POST",
                "https://www.youtube.com/youtubei/v1/browse?prettyPrint=false",
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10,
            )
            if not resp or resp.status_code != 200:
                break

            data = resp.json()
            if not playlist_title:
                playlist_title = self._extract_playlist_title(data) or ""

            page_videos = self._parse_playlist_videos(data)
            videos.extend(page_videos)

            continuation = self._find_continuation(data)
            if not continuation:
                break

        return videos, playlist_title

    def _extract_playlist_title(self, data):
        """从播放列表响应中提取播放列表标题"""
        for header in self._deep_find(data, "playlistHeaderRenderer"):
            title = self._runs_text(header.get("title"))
            if title:
                return title
        # 新结构可能在 pageHeaderViewModel 中
        for header in self._deep_find(data, "pageHeaderViewModel"):
            title = self._runs_text(header.get("title"))
            if title:
                return title
        return ""

    def _parse_playlist_videos(self, data):
        """解析播放列表视频：兼容 playlistVideoRenderer（旧）和 lockupViewModel（新）"""
        out = []

        # 旧结构
        for r in self._deep_find(data, "playlistVideoRenderer"):
            vid = r.get("videoId", "")
            if not vid or r.get("isPlayable") is False:
                continue
            title = self._runs_text(r.get("title")) or vid
            thumb = self._deep_thumbnail(r)
            out.append({"id": vid, "title": title, "thumbnail": thumb})

        if out:
            return out

        # 新结构：lockupViewModel，contentType 为 LOCKUP_CONTENT_TYPE_VIDEO
        for lockup in self._deep_find(data, "lockupViewModel"):
            if lockup.get("contentType") != "LOCKUP_CONTENT_TYPE_VIDEO":
                continue
            vid = lockup.get("contentId", "")
            if not vid or not re.fullmatch(r"[A-Za-z0-9_-]{11}", vid):
                continue
            title = self._lockup_title(lockup) or vid
            thumb = self._lockup_thumbnail(lockup)
            out.append({"id": vid, "title": title, "thumbnail": thumb})

        return out

    def _deep_find(self, data, key):
        """递归查找所有指定 key 的 dict 值"""
        results = []
        if isinstance(data, dict):
            if key in data and isinstance(data[key], dict):
                results.append(data[key])
            for v in data.values():
                results.extend(self._deep_find(v, key))
        elif isinstance(data, list):
            for item in data:
                results.extend(self._deep_find(item, key))
        return results

    def _runs_text(self, obj):
        """兼容 runs 数组和 simpleText / content 字符串"""
        if not obj:
            return ""
        if isinstance(obj, str):
            return obj
        if "simpleText" in obj:
            return obj["simpleText"]
        if "content" in obj:
            return obj["content"]
        if "runs" in obj:
            return "".join(r.get("text", "") for r in obj["runs"])
        return ""

    def _lockup_title(self, lockup):
        """从 lockupViewModel 中提取标题"""
        try:
            meta = (lockup.get("metadata") or {}).get("lockupMetadataViewModel") or {}
            title_obj = meta.get("title") or {}
            return self._runs_text(title_obj)
        except Exception:
            return ""

    def _lockup_thumbnail(self, lockup):
        """从 lockupViewModel 中提取缩略图 URL"""
        try:
            ci = lockup.get("contentImage") or {}
            tvm = ci.get("thumbnailViewModel") or {}
            image = tvm.get("image") or {}
            sources = image.get("sources") or []
            if sources:
                return sources[-1].get("url", "")
        except Exception:
            pass
        return ""

    def _deep_thumbnail(self, renderer):
        """从旧版 renderer 中提取缩略图"""
        try:
            thumb = renderer.get("thumbnail") or {}
            thumbnails = thumb.get("thumbnails") or []
            if thumbnails:
                return thumbnails[-1].get("url", "")
        except Exception:
            pass
        return ""

    def _find_continuation(self, data):
        """从响应中提取 continuation token"""
        # 常见位置 1：continuationItemRenderer
        for item in self._deep_find(data, "continuationItemRenderer"):
            token = (
                item.get("continuationEndpoint", {})
                .get("continuationCommand", {})
                .get("token")
            )
            if token:
                return token

        # 常见位置 2：onResponseReceivedActions
        actions = data.get("onResponseReceivedActions") or []
        for action in actions:
            items = action.get("appendContinuationItemsAction", {}).get("continuationItems", [])
            for item in items:
                token = (
                    item.get("continuationItemRenderer", {})
                    .get("continuationEndpoint", {})
                    .get("continuationCommand", {})
                    .get("token")
                )
                if token:
                    return token

        return None

    # ============================================================
    # HLS / 图片代理相关（保持不变）
    # ============================================================

    def _cache_hls_url(self, target_url, video_id='', kind='media', proxy=None, user_agent=None):
        self.hls_key_seq += 1
        key = f'{int(time.time() * 1000)}_{self.hls_key_seq}'
        self.hls_cache[key] = {
            'url': target_url,
            'video_id': video_id,
            'kind': kind,
            'proxy': proxy,
            'user_agent': user_agent or self.default_ua,
            'expires': time.time() + self.hls_ttl.get(kind, 300)
        }
        return f'http://127.0.0.1:9978/proxy?do=py&type=hls&key={quote(key)}'

    def localProxy(self, params):
        if params.get('do') != 'py':
            return None
        if params.get('type') == 'pic':
            return self._proxy_pic(params)
        if params.get('type') == 'hls':
            return self._proxy_hls(params)
        return None

    def _proxy_pic(self, params):
        try:
            encoded_url = params.get('url') or ''
            try:
                original_url = base64.b64decode(encoded_url).decode('utf-8')
            except Exception:
                return [400, 'text/plain', 'Invalid Base64 URL']

            cache_key = f'pic_{encoded_url[:60]}'
            if cache_key in self.hls_cache:
                item = self.hls_cache[cache_key]
                if item.get('expires', 0) > time.time():
                    return [200, item.get('content_type', 'image/jpeg'), item.get('content'),
                            {'Cache-Control': 'public, max-age=3600'}]

            resp, _ = self.request_with_proxy_fallback('GET', original_url, timeout=6)
            if resp and resp.status_code == 200:
                content_type = resp.headers.get('content-type', 'image/jpeg')
                content = resp.content
                self.hls_cache[cache_key] = {
                    'content': content,
                    'content_type': content_type,
                    'expires': time.time() + self.hls_ttl.get('pic', 3600)
                }
                return [200, content_type, content, {'Cache-Control': 'public, max-age=3600'}]
            return [404, 'text/plain', 'Image load failed']
        except Exception as e:
            return [500, 'text/plain', f'Error: {str(e)}']

    def _read_bounded_stream(self, resp, max_bytes=VOD_MAX_CHUNK_BYTES, chunk_size=65536):
        chunks = []
        total = 0
        try:
            for chunk in resp.iter_content(chunk_size=chunk_size):
                if not chunk:
                    continue
                chunks.append(chunk)
                total += len(chunk)
                if total >= max_bytes:
                    break
        finally:
            try:
                resp.close()
            except Exception:
                pass
        return b''.join(chunks)

    def _proxy_hls(self, params):
        key = params.get('key') or ''
        item = self.hls_cache.get(key)
        if not item or item.get('expires', 0) < time.time():
            return [404, 'text/plain', 'HLS Cache Expired']

        kind = item.get('kind') or 'media'
        item['expires'] = time.time() + self.hls_ttl.get(kind, 300)
        target_url = item.get('url') or ''
        preferred_proxy = item.get('proxy')
        stored_ua = item.get('user_agent') or self.default_ua

        try:
            headers = self._hls_headers(kind, user_agent=stored_ua)
            if kind == 'vod':
                headers['Range'] = f'bytes=0-{VOD_MAX_CHUNK_BYTES - 1}'

            resp, used_proxy = self.request_with_proxy_fallback(
                'GET',
                target_url,
                preferred_proxy=preferred_proxy,
                headers=headers,
                stream=True,
                timeout=10
            )
            if not resp:
                debug_log(f"_proxy_hls no resp ({kind}) for {target_url[:80]}")
                return [502, 'text/plain', 'HLS proxy failed']

            if used_proxy:
                item['proxy'] = used_proxy

            content_type = resp.headers.get('content-type') or ''
            is_m3u8 = (
                kind in ('master', 'playlist')
                or 'mpegurl' in content_type.lower()
                or target_url.endswith('.m3u8')
            )

            if is_m3u8:
                try:
                    text = resp.text
                finally:
                    try:
                        resp.close()
                    except Exception:
                        pass
                rewritten = self._rewrite_m3u8(
                    text,
                    target_url,
                    video_id=item.get('video_id') or '',
                    proxy=used_proxy or preferred_proxy,
                    user_agent=stored_ua
                )
                return [
                    resp.status_code,
                    'application/vnd.apple.mpegurl',
                    rewritten,
                    {'Content-Type': 'application/vnd.apple.mpegurl', 'Cache-Control': 'no-cache'}
                ]

            body = self._read_bounded_stream(resp, max_bytes=VOD_MAX_CHUNK_BYTES)
            if not body:
                debug_log(f"_proxy_hls empty body ({kind}) status={resp.status_code}")
                return [504, 'text/plain', 'Empty stream data']

            mime = content_type or ('audio/mp4' if 'audio' in content_type.lower() else 'video/mp4')
            out_headers = {
                'Content-Type': mime,
                'Accept-Ranges': 'bytes',
                'Cache-Control': 'no-cache',
            }
            return [200 if resp.status_code in (200, 206) else resp.status_code, mime, body, out_headers]
        except Exception as e:
            debug_log(f"_proxy_hls error ({kind}) vid={item.get('video_id')}:", str(e))
            return [500, 'text/plain', f'Error: {str(e)}']

    def _hls_headers(self, kind=None, user_agent=None):
        headers = self.headers.copy()
        headers['User-Agent'] = user_agent or self.default_ua
        headers['Accept'] = '*/*'
        if kind in ('master', 'playlist'):
            headers['Origin'] = 'https://www.youtube.com'
            headers['Referer'] = 'https://www.youtube.com/'
        elif kind in ('media', 'vod'):
            headers.pop('Origin', None)
            headers.pop('Referer', None)
        return headers

    def _rewrite_m3u8(self, text, base_url, video_id='', proxy=None, user_agent=None):
        output = []
        for line in (text or '').splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith('#'):
                output.append(line)
                continue
            absolute = urljoin(base_url, stripped)
            kind = 'playlist' if stripped.endswith('.m3u8') else 'media'
            output.append(
                self._cache_hls_url(
                    absolute,
                    video_id=video_id,
                    kind=kind,
                    proxy=proxy,
                    user_agent=user_agent
                )
            )
        return '\n'.join(output) + '\n'
