#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Второй источник корпуса: новости Lenta.ru из готового дампа.

Это не Википедия и не другой проект Wikimedia. Файл lenta-ru-news.csv.bz2
(около 346 МБ, 800+ тысяч статей, 1999–2019) качается одним архивом и
разбирается локально. Для корпуса достаточно 25 000 документов.

    python3 lenta_corpus.py
    python3 lenta_corpus.py --limit 25000 --min-chars 800
    python3 lenta_corpus.py --topics "Культура,Кино"   # по умолчанию только Культура
"""
import argparse
import bz2
import csv
import os
import sys
import time
import urllib.request

URL = "https://github.com/yutkin/Lenta.Ru-News-Dataset/releases/download/v1.1/lenta-ru-news.csv.bz2"
UA = "MAI-IR-Lab/1.0 (educational)"
NAME = "lenta-ru-news.csv.bz2"


def download(url, dest):
    tmp = dest + ".part"
    start = os.path.getsize(tmp) if os.path.exists(tmp) else 0
    headers = {"User-Agent": UA}
    if start:
        headers["Range"] = "bytes=%d-" % start
    req = urllib.request.Request(url, headers=headers)
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=300) as r:
        total = int(r.headers.get("Content-Length", 0)) + start
        mode = "ab" if start else "wb"
        done = start
        last = 0.0
        with open(tmp, mode) as f:
            while True:
                block = r.read(1 << 20)
                if not block:
                    break
                f.write(block)
                done += len(block)
                now = time.time()
                if now - last > 3:
                    last = now
                    speed = done / max(0.001, now - t0) / 1048576
                    pct = 100.0 * done / total if total else 0
                    sys.stdout.write("\r  %5.1f%%  %7.1f МБ  %.2f МБ/с   " % (pct, done / 1048576, speed))
                    sys.stdout.flush()
    os.replace(tmp, dest)
    print("\n  готово: %s (%.1f МБ)" % (dest, os.path.getsize(dest) / 1048576))


def safe_name(title):
    out = []
    for ch in title:
        if ch.isalnum() or ch in " _-":
            out.append(ch)
        else:
            out.append("_")
    return "".join(out).strip()[:80] or "doc"


def extract(dump, out_dir, limit, min_chars, topic_filter=None):
    os.makedirs(out_dir, exist_ok=True)
    saved = 0
    seen = 0
    t0 = time.time()
    # по умолчанию только культура
    if topic_filter is None:
        topic_filter = ["Культура"]
    topic_filter = [t.lower() for t in topic_filter]
    with bz2.open(dump, "rt", encoding="utf-8", errors="replace", newline="") as fh:
        reader = csv.reader(fh)
        header = next(reader, None)
        if not header:
            print("пустой дамп")
            return 1
        # url,title,text,topic,tags,date
        idx = {name: i for i, name in enumerate(header)}
        need = ("url", "title", "text")
        if any(k not in idx for k in need):
            print("неожиданный заголовок CSV:", header)
            return 1
        for row in reader:
            seen += 1
            if len(row) <= idx["text"]:
                continue
            text = row[idx["text"]].strip()
            if len(text) < min_chars:
                continue
            title = row[idx["title"]].strip() or "новость"
            url = row[idx["url"]].strip()
            topic = row[idx["topic"]].strip() if "topic" in idx and len(row) > idx["topic"] else ""
            # фильтр по теме
            if topic_filter:
                topic_l = topic.lower()
                if not any(tf in topic_l for tf in topic_filter):
                    continue
            saved += 1
            path = os.path.join(out_dir, "lenta_%06d_%s.txt" % (saved, safe_name(title)))
            with open(path, "w", encoding="utf-8") as f:
                f.write(title + "\n")
                if topic:
                    f.write(topic + "\n")
                f.write("\n" + text + "\n")
                if url:
                    f.write("\n" + url + "\n")
            if saved % 500 == 0:
                print("  документов: %d (просмотрено %d, %.0f док/с)" % (
                    saved, seen, saved / max(1.0, time.time() - t0)))
            if saved >= limit:
                break
    print("готово: %d документов за %.0f с, папка %s" % (saved, time.time() - t0, out_dir))
    if saved < limit:
        print("внимание: в дампе нашлось меньше документов, чем просили")
        return 1
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="corpus_lenta")
    ap.add_argument("--raw-dir", default="raw")
    ap.add_argument("--limit", type=int, default=25000)
    ap.add_argument("--min-chars", type=int, default=800)
    ap.add_argument("--topics", default="Культура", help="темы через запятую (по умолчанию только Культура)")
    ap.add_argument("--dump", default="")
    args = ap.parse_args()
    dump = args.dump or os.path.join(args.raw_dir, NAME)
    topic_filter = [t.strip() for t in args.topics.split(",") if t.strip()] if args.topics else None
    if args.dump:
        if not os.path.exists(dump):
            print("нет файла", dump)
            return 1
    elif not os.path.exists(dump) or os.path.getsize(dump) < 100_000_000:
        os.makedirs(os.path.dirname(dump) or ".", exist_ok=True)
        print("качаю дамп Lenta.ru (около 330 МБ)")
        print(URL)
        download(URL, dump)
    else:
        print("дамп уже есть:", dump)
    print("фильтр по темам:", topic_filter)
    return extract(dump, args.out, args.limit, args.min_chars, topic_filter)


if __name__ == "__main__":
    sys.exit(main())
