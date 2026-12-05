# -*- coding: utf-8 -*-
import json
import re
import sys
import time
import urllib.request

sys.path.append("..")
from base.spider import Spider

# 替换为你的远程 所有.txt 直链
REMOTE_TXT_URL = "https://jsnzkpg4.pages.dev/https://gh-proxy.com/https://raw.githubusercontent.com/mhmdxahmd/mafly/refs/heads/main/MAfly1/tvboxdownload.txt"
CACHE_TTL_SECONDS = 600


class Spider(Spider):
    def __init__(self):
        super().__init__()
        self._cache_data = None
        self._cache_time = 0.0
        self._headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
            "Accept": "text/plain,text/html,*/*;q=0.8",
        }

    def getName(self):
        return "远程TXT实时软件库"

    def init(self, extend=""):
        super().init(extend)
        if extend and extend.strip().startswith("http"):
            global REMOTE_TXT_URL
            REMOTE_TXT_URL = extend.strip()

    def _fetch_remote_txt(self):
        now = time.time()
        if self._cache_data is not None and (now - self._cache_time) < CACHE_TTL_SECONDS:
            return self._cache_data

        try:
            req = urllib.request.Request(REMOTE_TXT_URL, headers=self._headers)
            with urllib.request.urlopen(req, timeout=8) as resp:
                raw = resp.read()
            text = raw.decode("utf-8", errors="replace")
            parsed = self._parse_txt(text)
            if parsed["categories"]:
                self._cache_data = parsed
                self._cache_time = now
                return parsed
        except Exception as e:
            print(f"[RemoteTxtSpider] fetch failed: {e}")

        return self._cache_data or {"categories": {}, "all_items": []}

    def _parse_txt(self, text):
        categories = {}
        all_items = []

        current_cat = None
        current_sub = None
        current_item = None

        re_dir = re.compile(r"📁\s*(.+?)/\s*\((/.+?)\)\s*$")
        re_file = re.compile(r"📄\s*(.+?)\s*$")
        re_size = re.compile(r"大小:\s*(.+?)\s*$")
        re_date = re.compile(r"日期:\s*(.+?)\s*$")
        re_link = re.compile(r"链接:\s*(.+?)\s*$")

        def flush_item():
            nonlocal current_item
            if current_item and current_item.get("url"):
                all_items.append(current_item)
                cat = current_item["category"]
                categories.setdefault(cat, []).append(current_item)
            current_item = None

        for raw_line in text.splitlines():
            line = raw_line.strip()
            if not line:
                continue

            m_dir = re_dir.search(line)
            if m_dir:
                flush_item()
                dir_name = m_dir.group(1).strip()
                dir_path = m_dir.group(2).strip().strip("/")
                parts = [p for p in dir_path.split("/") if p]
                if len(parts) == 1:
                    current_cat = dir_name
                    current_sub = None
                    categories.setdefault(current_cat, [])
                elif len(parts) >= 2:
                    if not current_cat:
                        current_cat = parts[0]
                    current_sub = dir_name
                continue

            m_file = re_file.search(line)
            if m_file:
                flush_item()
                fname = m_file.group(1).strip()
                cat_name = current_cat or "未分类"
                sub_name = current_sub or cat_name
                vid = f"{cat_name}::{sub_name}::{fname}"
                current_item = {
                    "vod_id": vid,
                    "vod_name": f"[{sub_name}] {fname}",
                    "file_name": fname,
                    "category": cat_name,
                    "sub_dir": sub_name,
                    "size": "",
                    "date": "",
                    "url": "",
                }
                continue

            if current_item is not None:
                m_size = re_size.search(line)
                if m_size:
                    current_item["size"] = m_size.group(1).strip()
                    continue

                m_date = re_date.search(line)
                if m_date:
                    current_item["date"] = m_date.group(1).strip()
                    continue

                m_link = re_link.search(line)
                if m_link:
                    current_item["url"] = m_link.group(1).strip()
                    continue

        flush_item()
        return {"categories": categories, "all_items": all_items}

    def _to_vod_brief(self, item):
        return {
            "vod_id": item["vod_id"],
            "vod_name": item["vod_name"],
            "vod_pic": "",
            "vod_remarks": f"{item['size']} | {item['date']}".strip(" |"),
        }

    def homeContent(self, filter):
        data = self._fetch_remote_txt()
        classes = []
        for cat_name in data["categories"].keys():
            classes.append({"type_id": cat_name, "type_name": cat_name})

        recommend = [self._to_vod_brief(x) for x in data["all_items"][:30]]
        return {
            "class": classes,
            "filters": {},
            "list": recommend,
        }

    def categoryContent(self, tid, pg, filter, extend):
        data = self._fetch_remote_txt()
        items = data["categories"].get(tid, [])
        page = max(1, int(pg or 1))
        page_size = 30
        start = (page - 1) * page_size
        end = start + page_size
        page_items = items[start:end]

        return {
            "list": [self._to_vod_brief(x) for x in page_items],
            "page": page,
            "pagecount": max(1, (len(items) + page_size - 1) // page_size),
            "limit": page_size,
            "total": len(items),
        }

    def detailContent(self, ids):
        data = self._fetch_remote_txt()
        target_id = ids[0] if isinstance(ids, list) and ids else str(ids or "")
        matched = None
        for x in data["all_items"]:
            if x["vod_id"] == target_id:
                matched = x
                break

        if not matched:
            return {"list": []}

        desc = (
            f"分类: {matched['category']} / {matched['sub_dir']}\n"
            f"文件: {matched['file_name']}\n"
            f"大小: {matched['size'] or '未知'}\n"
            f"日期: {matched['date'] or '未知'}\n"
            f"直链: {matched['url']}"
        )
        play_url = f"{matched['file_name']}${matched['url']}"
        vod = {
            "vod_id": matched["vod_id"],
            "vod_name": matched["vod_name"],
            "vod_pic": "",
            "type_name": matched["category"],
            "vod_year": matched["date"][:4] if matched["date"] else "",
            "vod_remarks": matched["size"],
            "vod_content": desc,
            "vod_play_from": "直链下载/播放",
            "vod_play_url": play_url,
        }
        return {"list": [vod]}

    def searchContent(self, key, quick, pg="1"):
        data = self._fetch_remote_txt()
        kw = (key or "").strip().lower()
        if not kw:
            return {"list": [], "page": 1, "pagecount": 1, "limit": 30, "total": 0}

        matched = [
            x for x in data["all_items"]
            if kw in x["vod_name"].lower()
            or kw in x["sub_dir"].lower()
            or kw in x["category"].lower()
        ]
        page = max(1, int(pg or 1))
        page_size = 30
        start = (page - 1) * page_size
        end = start + page_size

        return {
            "list": [self._to_vod_brief(x) for x in matched[start:end]],
            "page": page,
            "pagecount": max(1, (len(matched) + page_size - 1) // page_size),
            "limit": page_size,
            "total": len(matched),
        }

    def playerContent(self, flag, id, vipFlags):
        # 直接返回解析出的原始直链（部分 TVBox 壳会拦截 apk/zip/ipa 触发下载或外部打开）
        return {
            "parse": 0,
            "playUrl": "",
            "url": id,
            "header": json.dumps(self._headers, ensure_ascii=False),
        }
