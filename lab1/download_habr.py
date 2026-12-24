#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Добор документов из второго источника (Habr).

Использование:
    python3 download_habr.py corpus_habr 5000
"""
import sys
import os
import time
import urllib.request
import re
from pathlib import Path

UA = "MAI-IR-Lab/1.0 (educational)"
DELAY = 1.0


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read().decode("utf-8", "replace")
    except Exception:
        return ""


def extract_text(html):
    text = re.sub(r"<script[^>]*>.*?</script>", "", html, flags=re.DOTALL|re.I)
    text = re.sub(r"<style[^>]*>.*?</style>", "", text, flags=re.DOTALL|re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def main():
    print("Habr больше не второй источник корпуса.")
    print("Нужен дамп Lenta.ru: python3 lenta_corpus.py --limit 25000")
    return
    if len(sys.argv) < 3:
        print("Использование: python3 download_habr.py <папка> <количество>")
        return
    out = Path(sys.argv[1])
    need = int(sys.argv[2])
    out.mkdir(exist_ok=True)

    print(f"Скачиваю до {need} статей с Habr...")
    count = 0
    page = 1
    while count < need and page < 200:
        html = get(f"https://habr.com/ru/all/page{page}/")
        if not html:
            break
        urls = re.findall(r'href="(/ru/articles/\d+/)"', html)
        for u in urls:
            if count >= need:
                break
            full = "https://habr.com" + u
            art = get(full)
            text = extract_text(art)
            if len(text) < 1000:
                continue
            name = u.rstrip("/").split("/")[-1]
            (out / f"habr_{name}.txt").write_text(text, encoding="utf-8")
            count += 1
            if count % 20 == 0:
                print(f"  habr: {count}")
            time.sleep(DELAY)
        page += 1
        time.sleep(DELAY)
    print(f"Готово. Скачано: {count}")


if __name__ == "__main__":
    main()
