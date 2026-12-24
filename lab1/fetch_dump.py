#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Скачивание части официального дампа Русской Википедии.

Второй источник сюда не входит: это Lenta.ru, скрипт lenta_corpus.py.
Английская Википедия вторым источником не считается.

    python3 fetch_dump.py --list
    python3 fetch_dump.py --part 4
"""
import argparse
import os
import re
import sys
import time
import urllib.request

UA = "MAI-IR-Lab/1.0 (educational)"
PROJECTS = ("ruwiki",)


def index_url(project):
    return "https://dumps.wikimedia.org/%s/latest/" % project


def http_get(url, headers=None, timeout=120):
    h = {"User-Agent": UA}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, headers=h)
    return urllib.request.urlopen(req, timeout=timeout)


def list_parts(project):
    with http_get(index_url(project)) as r:
        html = r.read().decode("utf-8", "replace")
    rows = re.findall(
        r'<a href="([^"]+\.bz2)">[^<]*</a>\s+(\d{2}-\w{3}-\d{4} \d{2}:\d{2})\s+(\d+)',
        html,
    )
    name_re = re.compile(
        r"^%s-latest-pages-articles(\d*)\.xml(?:-p(\d+)p(\d+))?\.bz2$" % re.escape(project)
    )
    parts = []
    for name, date, size in rows:
        if "multistream" in name or "index" in name:
            continue
        m = name_re.match(name)
        if not m:
            continue
        shard = int(m.group(1) or 0)
        first = int(m.group(2) or 0)
        parts.append({
            "shard": shard,
            "name": name,
            "first": first,
            "date": date,
            "size": int(size),
        })
    parts.sort(key=lambda x: (x["shard"], x["first"], x["name"]))
    for i, part in enumerate(parts, 1):
        part["n"] = i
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


def pick(parts, project, part_no):
    if project == "ruwiki":
        # Исторический ключ: --part 4 это номер куска в имени файла.
        found = [p for p in parts if p["shard"] == part_no]
        if found:
            return found[0]
    if 1 <= part_no <= len(parts):
        return parts[part_no - 1]
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default="ruwiki", choices=PROJECTS)
    ap.add_argument("--part", type=int, default=0,
                    help="ruwiki: номер куска (4). ruwikinews: номер строки из --list")
    ap.add_argument("--out", default="raw")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()
    parts = list_parts(args.project)
    if args.list:
        print("%4s %6s %-62s %8s" % ("N", "shard", "файл", "МБ"))
        for p in parts:
            print("%4d %6d %-62s %8.1f" % (p["n"], p["shard"], p["name"], p["size"] / 1048576))
        return 0
    if args.part:
        chosen = pick(parts, args.project, args.part)
    elif args.project == "ruwiki":
        chosen = pick(parts, args.project, 4)
    else:
        # Один кусок 150–400 МБ: качается как часть Википедии и содержит десятки тысяч новостей.
        band = [p for p in parts if 150 * 1048576 <= p["size"] <= 400 * 1048576]
        chosen = max(band, key=lambda p: p["size"]) if band else max(parts, key=lambda p: p["size"])
        print("взят кусок N=%d (%0.1f МБ). Другие: --list" % (chosen["n"], chosen["size"] / 1048576))
    if not chosen:
        print("часть %s не найдена, смотрите --list" % args.part)
        return 1
    os.makedirs(args.out, exist_ok=True)
    dest = os.path.join(args.out, chosen["name"])
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        print("уже скачано: %s" % dest)
        return 0
    print("качаю %s (%.1f МБ)" % (chosen["name"], chosen["size"] / 1048576))
    download(index_url(args.project) + chosen["name"], dest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
