#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Извлечение корпуса из дампа Русской Википедии.

Категории: биографии, культура и наука. География не берётся.
Второй источник — не этот скрипт, а lenta_corpus.py (новости Lenta.ru).

    python3 dump_corpus.py --limit 35000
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
RE_CAT = re.compile(r"\[\[(?:Категория|Category):([^\]|]+)", re.I)

# Не география: биографии (категории «Родившиеся…» / «Умершие…»), культура и наука.
TOPIC_KEYS = (
    "родивш", "умерш", "персонал",
    "фильм", "кино", "актёр", "актер", "актрис", "режисс", "сериал",
    "альбом", "музык", "песн", "писател", "поэт", "поэтесс", "роман",
    "литератур", "художник", "театр",
    "научн", "физик", "химик", "биолог", "математик", "астроном",
    "программир", "компьютер", "технолог", "изобрет",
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
    ap.add_argument("--dump", default="", help="явный путь к .bz2")
    ap.add_argument("--out", default="corpus")
    ap.add_argument("--limit", type=int, default=35000)
    ap.add_argument("--min-chars", type=int, default=1500)
    ap.add_argument("--scan-limit", type=int, default=0)
    ap.add_argument("--shard", type=int, default=4)
    ap.add_argument("--start-id", type=int, default=1)
    args = ap.parse_args()
    file_prefix = "wiki"
    use_topic = True

    if args.dump:
        dump = args.dump
    else:
        if not os.path.isdir(args.raw_dir):
            print("нет каталога %s — сначала fetch_dump.py" % args.raw_dir)
            return 1
        cands = [f for f in os.listdir(args.raw_dir)
                 if f.startswith("ruwiki-latest-pages-articles%d." % args.shard)
                 and f.endswith(".bz2") and "multistream" not in f]
        if not cands:
            print("дамп Википедии не найден в %s — сначала fetch_dump.py --part %d" % (args.raw_dir, args.shard))
            return 1
        dump = os.path.join(args.raw_dir, sorted(cands)[0])
    print("дамп:", dump)

    os.makedirs(args.out, exist_ok=True)
    keys = tuple(k.lower() for k in TOPIC_KEYS)

    docid = args.start_id - 1
    saved = 0
    scanned = 0
    t0 = time.time()
    CHUNK = 8 << 20
    buf = b""

    print("обработка дампа (лимит %d документов)..." % args.limit)
    with bz2.open(dump, "rb") as fh:
        while saved < args.limit:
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
                if use_topic:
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
                path = os.path.join(args.out, "%s_%06d_%s.txt" % (file_prefix, docid, safe))
                with open(path, "w", encoding="utf-8") as f:
                    f.write(plain)

                saved += 1
                if saved % 500 == 0:
                    print("  документов: %d (просмотрено %d, %.0f док/с)" %
                          (saved, scanned, saved / max(1.0, time.time() - t0)))
                if saved >= args.limit:
                    break
                if args.scan_limit and scanned >= args.scan_limit:
                    break
            if args.scan_limit and scanned >= args.scan_limit:
                break

    print("готово: %d документов за %.0f с" % (saved, time.time() - t0))
    print("файлы лежат в папке:", args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
