#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Быстрое извлечение корпуса из дампа Википедии (локальная обработка, без ограничений API).

После скачивания дампа (fetch_dump.py) этот скрипт за несколько минут выдаёт
30-50 тысяч текстовых документов.

Использование:
    python3 dump_corpus.py --limit 35000
    python3 dump_corpus.py --limit 200 --scan-limit 10000   # быстрая проба
"""
import argparse
import bz2
import os
import re
import sys
import time

# Простая очистка вики-разметки
RE_COMMENT = re.compile(r"<!--.*?-->", re.S)
RE_REF = re.compile(r"<ref\b[^>]*>.*?</ref>", re.S | re.I)
RE_TAG = re.compile(r"<[^>]+>")
RE_TEMPLATE = re.compile(r"\{\{[^}]*\}\}")
RE_LINK = re.compile(r"\[\[(?:[^|\]]*\|)?([^\]]+)\]\]")
RE_CAT = re.compile(r"\[\[Категория:([^\]|]+)")

TOPIC_KEYS = (
    "город", "район", "област", "река", "озер", "гора", "остров", "поселок",
    "село", "регион", "географ", "мыс", "полуостров", "пролив", "залив",
    "населённые пункты", "населенные пункты", "муниципальн", "деревн",
)


def clean_wikitext(wt):
    if not wt:
        return ""
    t = RE_COMMENT.sub(" ", wt)
    t = RE_REF.sub(" ", t)
    t = RE_TEMPLATE.sub(" ", t)
    t = RE_LINK.sub(r"\1", t)
    t = RE_TAG.sub(" ", t)
    t = re.sub(r"'{2,5}", "", t)
    t = re.sub(r"\s+", " ", t)
    return t.strip()


def is_redirect(wt):
    if not wt:
        return False
    head = wt.lstrip()[:100].lower()
    return head.startswith("#redirect") or head.startswith("#перенаправление")


def categories(text):
    return [c.strip().lower() for c in RE_CAT.findall(text)]


def topic_match(cats, keys):
    if not cats:
        return False
    for cat in cats:
        for k in keys:
            if k in cat:
                return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw-dir", default="raw")
    ap.add_argument("--out", default="corpus")
    ap.add_argument("--limit", type=int, default=35000)
    ap.add_argument("--min-chars", type=int, default=1500)
    ap.add_argument("--scan-limit", type=int, default=0)
    ap.add_argument("--shard", type=int, default=4)
    args = ap.parse_args()

    # ищем файл дампа
    cands = [f for f in os.listdir(args.raw_dir)
             if f.startswith("ruwiki-latest-pages-articles%d." % args.shard)
             and f.endswith(".bz2")]
    if not cands:
        print("дамп не найден в %s — сначала запустите fetch_dump.py" % args.raw_dir)
        return 1
    dump = os.path.join(args.raw_dir, cands[0])
    print("дамп:", dump)

    os.makedirs(args.out, exist_ok=True)
    keys = tuple(k.lower() for k in TOPIC_KEYS)

    docid = 0
    scanned = 0
    t0 = time.time()
    CHUNK = 8 << 20
    buf = b""

    print("обработка дампа (лимит %d документов)..." % args.limit)
    with bz2.open(dump, "rb") as fh:
        while docid < args.limit:
            blk = fh.read(CHUNK)
            if not blk:
                break
            buf += blk
            while True:
                m = re.search(rb"<page>(.*?)</page>", buf, re.S)
                if not m:
                    break
                scanned += 1
                inner = m.group(1)
                buf = buf[m.end():]

                ns = re.search(rb"<ns>(.*?)</ns>", inner)
                if not ns or ns.group(1).strip() != b"0":
                    continue
                tm = re.search(rb"<text[^>]*>(.*?)</text>", inner, re.S)
                if not tm:
                    continue
                wt = tm.group(1).decode("utf-8", "replace")
                if is_redirect(wt):
                    continue
                cats = categories(wt)
                if not topic_match(cats, keys):
                    continue
                plain = clean_wikitext(wt)
                if len(plain) < args.min_chars:
                    continue

                ttl = re.search(rb"<title>(.*?)</title>", inner)
                title = ttl.group(1).decode("utf-8", "replace").strip() if ttl else "doc"
                docid += 1
                safe = "".join(c if c.isalnum() or c in " _-" else "_" for c in title)[:80]
                path = os.path.join(args.out, "wiki_%06d_%s.txt" % (docid, safe))
                with open(path, "w", encoding="utf-8") as f:
                    f.write(plain)

                if docid % 500 == 0:
                    print("  документов: %d (просмотрено %d, %.0f док/с)" %
                          (docid, scanned, docid / max(1.0, time.time() - t0)))
                if docid >= args.limit:
                    break
                if args.scan_limit and scanned >= args.scan_limit:
                    break
            if args.scan_limit and scanned >= args.scan_limit:
                break

    print("готово: %d документов за %.0f с" % (docid, time.time() - t0))
    print("файлы лежат в папке:", args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
