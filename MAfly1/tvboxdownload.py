# -*- coding: utf-8 -*-
import hashlib
import json
import os
import re
import sys
import tempfile
import time
import urllib.request

sys.path.append("..")
from base.spider import Spider

# 替换为真实的 所有.txt 直链
REMOTE_TXT_URL = "https://jsnzkpg4.pages.dev/https://gh-proxy.com/https://raw.githubusercontent.com/mhmdxahmd/mafly/refs/heads/main/MAfly1/tvboxdownload.txt"
# 分类和目录基本不变，缓存有效期设长一些（默认 24 小时 = 86400 秒）
CACHE_TTL_SECONDS = 86400
PAGE_SIZE = 30

# 若你们的魔改壳支持自定义下载前缀（例如 "download://" 或 "intent://"），可在此配置；为空则保持原 url
DOWNLOAD_SCHEME = ""
# 默认图标（当 txt 中没有图标字段时使用）
DEFAULT_ICON = ""


class Spider(Spider):
    def __init__(self):
        super().__init__()
        self._mem_cache = None
        self._mem_time = 0.0
        self._remote_url = REMOTE_TXT_URL
        self._headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
            "Accept": "text/plain,text/html,*/*;q=0.8",
        }

    def getName(self):
        return "远程TXT软件库"

    def init(self, extend=""):
        super().init(extend)
        if extend and extend.strip().startswith("http"):
            self._remote_url = extend.strip()

    def _cache_file_path(self):
        key = hashlib.md5(self._remote_url.encode("utf-8")).hexdigest()
        base_dir = tempfile.gettempdir() or "."
        return os.path.join(base_dir, f"tvbox_txt_cache_{key}.json")

    def _load_disk_cache(self, allow_expired=False):
        path = self._cache_file_path()
        if not os.path.exists(path):
            return None
        try:
            with open(path, "r", encoding="utf-8") as f:
                payload = json.load(f)
            saved_at = float(payload.get("saved_at", 0))
            data = payload.get("data")
            if not data or not data.get("categories"):
                return None
            if allow_expired or (time.time() - saved_at) < CACHE_TTL_SECONDS:
                return data, saved_at
        except Exception as e:
            print(f"[RemoteTxtSpider] read disk cache failed: {e}")
        return None

    def _save_disk_cache(self, data):
        path = self._cache_file_path()
        try:
            payload = {
                "saved_at": time.time(),
                "url": self._remote_url,
                "data": data,
            }
            with open(path, "w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False)
        except Exception as e:
            print(f"[RemoteTxtSpider] write disk cache failed: {e}")

    def _get_data(self, force_refresh=False):
        now = time.time()

        if not force_refresh and self._mem_cache is not None and (now - self._mem_time) < CACHE_TTL_SECONDS:
            return self._mem_cache

        if not force_refresh:
            disk = self._load_disk_cache(allow_expired=False)
            if disk is not None:
                data, saved_at = disk
                self._mem_cache = data
                self._mem_time = saved_at
                return data

        try:
            req = urllib.request.Request(self._remote_url, headers=self._headers)
            with urllib.request.urlopen(req, timeout=10) as resp:
                raw = resp.read()
            text = raw.decode("utf-8", errors="replace")
            parsed = self._parse_txt(text)
            if parsed.get("categories"):
                self._mem_cache = parsed
                self._mem_time = time.time()
                self._save_disk_cache(parsed)
                return parsed
        except Exception as e:
            print(f"[RemoteTxtSpider] fetch remote txt failed: {e}")

        if self._mem_cache is not None:
            return self._mem_cache
        disk_fallback = self._load_disk_cache(allow_expired=True)
        if disk_fallback is not None:
            data, _ = disk_fallback
            self._mem_cache = data
            return data

        return {
            "classes": [],
            "type_map": {},
            "categories": {},
            "all_items": [],
        }

    def _parse_txt(self, text):
        classes = []
        type_map = {}
        name_to_tid = {}
        categories = {}
        all_items = []

        def ensure_category(cat_name):
            cat_name = (cat_name or "未分类").strip()
            if cat_name not in name_to_tid:
                tid = str(len(classes) + 1)
                name_to_tid[cat_name] = tid
                type_map[tid] = cat_name
                categories[tid] = []
                classes.append({"type_id": tid, "type_name": cat_name})
            return name_to_tid[cat_name], cat_name

        current_tid = None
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
                categories.setdefault(current_item["type_id"], []).append(current_item)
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
                    current_tid, current_cat = ensure_category(dir_name)
                    current_sub = None
                elif len(parts) >= 2:
                    if not current_tid:
                        current_tid, current_cat = ensure_category(parts[0])
                    current_sub = dir_name
                continue

            m_file = re_file.search(line)
            if m_file:
                flush_item()
                fname = m_file.group(1).strip()
                if not current_tid:
                    current_tid, current_cat = ensure_category("未分类")
                sub_name = current_sub or current_cat
                vid = f"{current_tid}::{sub_name}::{fname}"
                current_item = {
                    "vod_id": vid,
                    "vod_name": f"[{sub_name}] {fname}",
                    "file_name": fname,
                    "type_id": current_tid,
                    "category": current_cat,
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

        non_empty_classes = [c for c in classes if categories.get(c["type_id"])]

        return {
            "classes": non_empty_classes,
            "type_map": type_map,
            "categories": categories,
            "all_items": all_items,
        }

    def toAppJsonList(self, force_refresh=False):
        """
        将 txt 解析结果转换为 app.json 风格的列表结构：
        [{"name": "分类名", "list": [{"name": "...", "url": "...", "icon": "...", "version": "..."}]}]
        """
        data = self._get_data(force_refresh=force_refresh)
        result = []
        for cls in data.get("classes", []):
            tid = cls["type_id"]
            cat_name = cls["type_name"]
            items = data.get("categories", {}).get(tid, [])
            app_list = []
            for it in items:
                ver_parts = [p for p in [it.get("size", ""), it.get("date", "")] if p]
                app_list.append({
                    "name": it.get("vod_name") or it.get("file_name") or "",
                    "url": it.get("url") or "",
                    "icon": DEFAULT_ICON,
                    "version": " | ".join(ver_parts),
                })
            if app_list:
                result.append({
                    "name": cat_name,
                    "list": app_list,
                })
        return result

    def _to_vod_brief(self, item):
        return {
            "vod_id": item["vod_id"],
            "vod_name": item["vod_name"],
            "vod_pic": "",
            "vod_remarks": f"{item['size']} | {item['date']}".strip(" |"),
        }

    def homeContent(self, filter):
        data = self._get_data()
        recommend = [self._to_vod_brief(x) for x in data["all_items"][:PAGE_SIZE]]
        return {
            "class": data["classes"],
            "filters": {},
            "list": recommend,
        }

    def categoryContent(self, tid, pg, filter, extend):
        data = self._get_data()
        items = data["categories"].get(str(tid), [])
        page = max(1, int(pg or 1))
        start = (page - 1) * PAGE_SIZE
        end = start + PAGE_SIZE
        page_items = items[start:end]

        return {
            "list": [self._to_vod_brief(x) for x in page_items],
            "page": page,
            "pagecount": max(1, (len(items) + PAGE_SIZE - 1) // PAGE_SIZE),
            "limit": PAGE_SIZE,
            "total": len(items),
        }

    def detailContent(self, ids):
        data = self._get_data()
        target_id = ids[0] if isinstance(ids, list) and ids else str(ids or "")
        matched = None
        for x in data["all_items"]:
            if x["vod_id"] == target_id:
                matched = x
                break

        if not matched:
            return {"list": []}

        desc = (
            f"【下载直链】{matched['url']}\n"
            f"文件名: {matched['file_name']}\n"
            f"大小: {matched['size'] or '未知'} | 日期: {matched['date'] or '未知'}\n"
            f"分类: {matched['category']} / {matched['sub_dir']}"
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
            "vod_play_from": "下载直链",
            "vod_play_url": play_url,
        }
        return {"list": [vod]}

    def searchContent(self, key, quick, pg="1"):
        data = self._get_data()
        kw = (key or "").strip().lower()
        if not kw:
            return {"list": [], "page": 1, "pagecount": 1, "limit": PAGE_SIZE, "total": 0}

        matched = [
            x for x in data["all_items"]
            if kw in x["vod_name"].lower()
            or kw in x["sub_dir"].lower()
            or kw in x["category"].lower()
        ]
        page = max(1, int(pg or 1))
        start = (page - 1) * PAGE_SIZE
        end = start + PAGE_SIZE

        return {
            "list": [self._to_vod_brief(x) for x in matched[start:end]],
            "page": page,
            "pagecount": max(1, (len(matched) + PAGE_SIZE - 1) // PAGE_SIZE),
            "limit": PAGE_SIZE,
            "total": len(matched),
        }

    def playerContent(self, flag, id, vipFlags):
        final_url = f"{DOWNLOAD_SCHEME}{id}" if DOWNLOAD_SCHEME else id
        return {
            "parse": 0,
            "playUrl": "",
            "url": final_url,
            "header": json.dumps(self._headers, ensure_ascii=False),
        }
