#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Скачивание части официального дампа ru.wikipedia (быстрый способ получить 30-50к документов).

Использование:
    python3 fetch_dump.py --part 4
    python3 fetch_dump.py --list
"""
import argparse
import os
import re
import sys
import time
import urllib.request

INDEX_URL = "https://dumps.wikimedia.org/ruwiki/latest/"
UA = "MAI-IR-Lab/1.0 (educational)"


def http_get(url, headers=None, timeout=120):
    h = {"User-Agent": UA}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, headers=h)
    return urllib.request.urlopen(req, timeout=timeout)


def list_parts():
    with http_get(INDEX_URL) as r:
        html = r.read().decode("utf-8", "replace")
    rows = re.findall(r'<a href="([^"]+\.bz2)">[^<]*</a>\s+(\d{2}-\w{3}-\d{4} \d{2}:\d{2})\s+(\d+)', html)
    parts = []
    for name, date, size in rows:
        m = re.match(r"ruwiki-latest-pages-articles(\d+)\.xml-p(\d+)p(\d+)\.bz2$", name)
        if m:
            parts.append({
                "shard": int(m.group(1)),
                "name": name,
                "first": int(m.group(2)),
                "last": int(m.group(3)),
                "date": date,
                "size": int(size)
            })
    parts.sort(key=lambda p: p["shard"])
    return parts


def download(url, dest, chunk=1 << 20):
    tmp = dest + ".part"
    start = os.path.getsize(tmp) if os.path.exists(tmp) else 0
    headers = {"Range": "bytes=%d-" % start} if start else {}
    t0 = time.time()
    with http_get(url, headers=headers, timeout=300) as r:
        total = int(r.headers.get("Content-Length", 0)) + start
        mode = "ab" if start else "wb"
        done = start
        last_report = 0.0
        with open(tmp, mode) as f:
            while True:
                block = r.read(chunk)
                if not block:
                    break
                f.write(block)
                done += len(block)
                now = time.time()
                if now - last_report > 3:
                    last_report = now
                    sp = done / max(0.001, now - t0) / 1048576
                    pct = 100.0 * done / total if total else 0
                    sys.stdout.write("\r  %5.1f%%  %7.1f/%7.1f МБ  %.2f МБ/с   "
                                     % (pct, done / 1048576, total / 1048576, sp))
                    sys.stdout.flush()
    os.replace(tmp, dest)
    print("\n  готово: %s (%.1f МБ за %.0f с)" % (dest, os.path.getsize(dest) / 1048576,
                                                 time.time() - t0))
    return dest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", type=int, default=4, help="номер части (shard)")
    ap.add_argument("--out", default="raw")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()
    parts = list_parts()
    if args.list:
        print("%6s %-52s %10s" % ("shard", "файл", "МБ"))
        for p in parts:
            print("%6d %-52s %10.1f" % (p["shard"], p["name"], p["size"] / 1048576))
        return
    want = [p for p in parts if p["shard"] == args.part]
    if not want:
        print("часть %d не найдена" % args.part)
        return
    p = want[0]
    os.makedirs(args.out, exist_ok=True)
    dest = os.path.join(args.out, p["name"])
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        print("уже скачано: %s" % dest)
        return
    print("качаю %s (%.1f МБ)" % (p["name"], p["size"] / 1048576))
    download(INDEX_URL + p["name"], dest)


if __name__ == "__main__":
    main()
