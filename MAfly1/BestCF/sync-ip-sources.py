#!/usr/bin/env python3
"""从 ip-sources.json 拉取、校验并备份公开 IP 候选，不执行节点测速。"""
from __future__ import annotations

import concurrent.futures
import datetime as dt
import ipaddress
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "ip-sources.json"
SNAPSHOTS = ROOT / "snapshots"
OUTPUT = ROOT / "output"
TIMEOUT_SECONDS = 20
MAX_BYTES = 8 * 1024 * 1024
MAX_WORKERS = 12
UA = "MAFLYA-BestCF-IP-Sync/1.0 (+GitHub Actions)"

# 匹配 IPv4/IPv6、CIDR、IPv4:port 和 [IPv6]:port；后续统一由 ipaddress 校验。
TOKEN_RE = re.compile(r"(?<![0-9A-Fa-f:.])(?:\[[0-9A-Fa-f:.%]+\](?:/\d{1,3})?(?::\d{1,5})?|[0-9A-Fa-f:.]+(?:/\d{1,3})?(?::\d{1,5})?)(?![0-9A-Fa-f:.])")
HTML_RE = re.compile(r"^\s*(?:<!doctype\s+html|<html|<head|<body)\b", re.I)


def parse_candidate(token: str) -> tuple[str, int] | None:
    token = token.strip().strip("\"'(){}<>,;，；、")
    port = None
    if token.startswith("["):
        close = token.find("]")
        if close < 0:
            return None
        host = token[1:close]
        tail = token[close + 1:]
        if tail.startswith("/"):
            cidr, _, port_text = tail.partition(":")
            host = host + cidr
            if port_text:
                port = port_text
        elif tail.startswith(":"):
            port = tail[1:]
    else:
        host = token
        if "/" not in token and token.count(":") == 1 and "." in token:
            host, port = token.rsplit(":", 1)
    if port is not None:
        if not port.isdigit() or not (1 <= int(port) <= 65535):
            return None
        port = int(port)
    try:
        address = ipaddress.ip_interface(host) if "/" in host else ipaddress.ip_address(host)
    except ValueError:
        return None
    return str(address), port


def parse_text(text: str) -> list[tuple[str, str, int | None]]:
    if not text.strip() or HTML_RE.search(text[:2048]):
        return []
    found: dict[tuple[str, int | None], None] = {}
    for line in text.replace("\ufeff", "").splitlines():
        # Drop trailing comments but still allow common `IP # note` lines.
        line = line.strip()
        if not line or line.startswith(("#", "//", ";")):
            continue
        for match in TOKEN_RE.finditer(line):
            parsed = parse_candidate(match.group(0))
            if parsed:
                found.setdefault(parsed, None)
    rows = []
    for (address, port) in found:
        ip_part = address.split("/", 1)[0]
        family = "ipv4" if ipaddress.ip_address(ip_part).version == 4 else "ipv6"
        rows.append((address, family, port))
    return rows


def fetch_one(source: dict) -> dict:
    sid = str(source.get("id", "unknown"))
    url = str(source.get("url", ""))
    result = {"id": sid, "name": str(source.get("name", sid)), "url": url, "status": "failed", "valid_count": 0, "error": ""}
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/plain,application/json,*/*"})
        with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS) as response:
            if response.status != 200:
                raise ValueError(f"HTTP {response.status}")
            data = response.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError(f"响应超过 {MAX_BYTES} 字节上限")
        text = data.decode("utf-8-sig", errors="replace")
        if "\ufffd" in text[:4096]:
            raise ValueError("响应不是有效 UTF-8 文本")
        if HTML_RE.search(text[:2048]):
            raise ValueError("返回 HTML 页面，可能是错误页")
        rows = parse_text(text)
        if not rows:
            raise ValueError("未找到有效 IP/CIDR 数据")
        result.update(status="success", valid_count=len(rows), rows=rows, raw=text)
    except Exception as exc:  # 单源失败不影响其它来源
        result["error"] = f"{type(exc).__name__}: {str(exc)[:300]}"
    return result


def write_atomic(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(text, encoding="utf-8", newline="\n")
    temp.replace(path)


def main() -> int:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8-sig"))
    sources = [s for s in manifest.get("sources", []) if s.get("enabled", True) and s.get("url")]
    SNAPSHOTS.mkdir(parents=True, exist_ok=True)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        results = list(pool.map(fetch_one, sources))

    # 只用本轮成功源重建合并数据；全失败时保留最近成功版本。
    successful = [r for r in results if r["status"] == "success"]
    for result in successful:
        snapshot = SNAPSHOTS / f"{result['id']}.txt"
        write_atomic(snapshot, result.pop("raw"))
    if successful:
        all_rows: dict[tuple[str, int | None], set[str]] = {}
        raw_count = 0
        for result in successful:
            for address, family, port in result["rows"]:
                raw_count += 1
                all_rows.setdefault((address, port), set()).add(result["id"])
        def render(items: list[tuple[tuple[str, int | None], set[str]]]) -> str:
            lines = []
            for (address, port), source_ids in sorted(items, key=lambda x: (ipaddress.ip_address(x[0][0].split('/')[0]).version, ipaddress.ip_address(x[0][0].split('/')[0]), x[0][1] or 0)):
                value = f"[{address}]:{port}" if port and ":" in address else f"{address}:{port}" if port else address
                lines.append(f"{value} # sources={','.join(sorted(source_ids))}")
            return "\n".join(lines) + ("\n" if lines else "")
        items = list(all_rows.items())
        write_atomic(OUTPUT / "all.txt", render(items))
        write_atomic(OUTPUT / "ipv4.txt", render([x for x in items if ipaddress.ip_address(x[0][0].split('/')[0]).version == 4]))
        write_atomic(OUTPUT / "ipv6.txt", render([x for x in items if ipaddress.ip_address(x[0][0].split('/')[0]).version == 6]))
        unique_v4 = sum(1 for (a, _), _ids in items if ipaddress.ip_address(a.split('/')[0]).version == 4)
        unique_v6 = len(items) - unique_v4
    else:
        old_stats = OUTPUT / "stats.json"
        try:
            previous = json.loads(old_stats.read_text(encoding="utf-8"))
            unique_v4, unique_v6 = previous.get("ipv4_count", 0), previous.get("ipv6_count", 0)
            raw_count = previous.get("before_dedup_count", 0)
            unique_count = previous.get("after_dedup_count", 0)
        except Exception:
            unique_v4 = unique_v6 = raw_count = unique_count = 0
        items = []
    if successful:
        unique_count = len(items)
    stats = {
        "updated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "total_sources": len(sources),
        "successful_sources": len(successful),
        "failed_sources": len(results) - len(successful),
        "ipv4_count": unique_v4,
        "ipv6_count": unique_v6,
        "before_dedup_count": raw_count,
        "after_dedup_count": unique_count,
        "data_source_note": "候选数据，不代表经过测速；可用/不可用状态仅由浏览器测速确认。",
        "sources": [{k: v for k, v in r.items() if k != "rows" and k != "raw"} for r in results],
    }
    write_atomic(OUTPUT / "stats.json", json.dumps(stats, ensure_ascii=False, indent=2) + "\n")
    # Actions 不会测速，保留说明性空文件，不填充虚假的测速结果。
    for name in ("available.txt", "unavailable.txt"):
        path = OUTPUT / name
        if not path.exists():
            write_atomic(path, "# 该文件由 BestCF 浏览器实际测速结果维护；IP 同步任务不会标注可用性。\n")
    print(json.dumps({"successful": len(successful), "failed": len(results)-len(successful), "output_count": unique_count}, ensure_ascii=False))
    return 0

if __name__ == "__main__":
    sys.exit(main())
