#!/usr/bin/env python3
"""
Скачивание реальных документов из ДВУХ источников:
1. Русскоязычная Википедия (API)
2. Habr.com (статьи по хабам)

Использование:
  python3 download_corpus.py <выходная_папка> <количество_всего>

Пример:
  python3 download_corpus.py corpus 1000

Скрипт сам делит пополам между источниками, вежливый, умеет продолжать.
"""
import sys
import os
import time
import json
import urllib.parse
import urllib.request
import urllib.error
from pathlib import Path

USER_AGENT = "MAI-IR-Student/1.0 (educational)"
DELAY = 0.3  # секунд между запросами (было 2.0)

def http_get(url: str, retries: int = 5) -> str:
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.read().decode("utf-8", errors="ignore")
        except urllib.error.HTTPError as e:
            if e.code == 429:
                wait = 5 * (attempt + 1)
                print(f"  429, ждём {wait} сек...")
                time.sleep(wait)
                continue
            raise
        except Exception as e:
            if attempt < retries - 1:
                time.sleep(5)
                continue
            raise
    raise RuntimeError("Не удалось получить страницу после нескольких попыток")

def wiki_extract(title: str) -> str:
    params = urllib.parse.urlencode({
        "action": "query", "prop": "extracts", "explaintext": 1,
        "titles": title, "redirects": 1, "format": "json"
    })
    data = json.loads(http_get(f"https://ru.wikipedia.org/w/api.php?{params}"))
    pages = data.get("query", {}).get("pages", {})
    for pid, page in pages.items():
        if pid != "-1":
            return page.get("extract", "")
    return ""

def wiki_random(n: int) -> list:
    titles = []
    while len(titles) < n:
        data = json.loads(http_get(
            "https://ru.wikipedia.org/w/api.php?action=query&list=random&rnnamespace=0&rnlimit=50&format=json"
        ))
        for r in data.get("query", {}).get("random", []):
            titles.append(r["title"])
        time.sleep(DELAY)
    return titles[:n]

def habr_articles(n: int) -> list:
    """Простой сбор ссылок на статьи Habr через поиск/хабы."""
    urls = []
    page = 1
    while len(urls) < n and page < 200:
        try:
            html = http_get(f"https://habr.com/ru/articles/page{page}/")
            # грубый поиск ссылок на статьи
            import re
            found = re.findall(r'href="(/ru/articles/\d+/)"', html)
            for f in found:
                full = "https://habr.com" + f
                if full not in urls:
                    urls.append(full)
            page += 1
            time.sleep(DELAY)
        except Exception:
            break
    return urls[:n]

def habr_extract(url: str) -> str:
    try:
        html = http_get(url)
        # очень простой вырез текста (для учебного корпуса)
        import re
        text = re.sub(r"<script[^>]*>.*?</script>", "", html, flags=re.DOTALL|re.I)
        text = re.sub(r"<style[^>]*>.*?</style>", "", text, flags=re.DOTALL|re.I)
        text = re.sub(r"<[^>]+>", " ", text)
        text = re.sub(r"\s+", " ", text)
        return text.strip()
    except Exception:
        return ""

def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)

    out = Path(sys.argv[1])
    total = int(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    progress = out / ".progress.json"
    done = set(json.loads(progress.read_text(encoding="utf-8"))) if progress.exists() else set()

    half = total // 2
    print(f"Цель: {total} документов ({half} Википедия + {half} Habr)")
    print("Сначала Habr (Википедия сейчас часто даёт 429)...")

    # Habr сначала
    print("Habr...")
    habr_urls = habr_articles(half + 100)
    habr_count = 0
    for url in habr_urls:
        if habr_count >= half:
            break
        key = f"habr:{url}"
        if key in done:
            continue
        text = habr_extract(url)
        if len(text) < 800:
            continue
        name = url.rstrip("/").split("/")[-1]
        (out / f"habr_{name}.txt").write_text(text, encoding="utf-8")
        done.add(key)
        habr_count += 1
        if habr_count % 10 == 0:
            print(f"  habr: {habr_count}")
            progress.write_text(json.dumps(list(done), ensure_ascii=False), encoding="utf-8")
        time.sleep(DELAY)

    # Wikipedia — с большей паузой
    print("Википедия (медленнее, из-за ограничений)...")
    wiki_titles = wiki_random(half + 100)
    wiki_count = 0
    for title in wiki_titles:
        if wiki_count >= half:
            break
        key = f"wiki:{title}"
        if key in done:
            continue
        text = wiki_extract(title)
        if len(text) < 800:
            continue
        safe = "".join(c if c.isalnum() or c in " _-" else "_" for c in title)[:60]
        (out / f"wiki_{safe}.txt").write_text(text, encoding="utf-8")
        done.add(key)
        wiki_count += 1
        if wiki_count % 20 == 0:
            print(f"  wiki: {wiki_count}")
            progress.write_text(json.dumps(list(done), ensure_ascii=False), encoding="utf-8")
        time.sleep(max(DELAY, 1.5))  # минимум 1.5 сек для Википедии

    progress.write_text(json.dumps(list(done), ensure_ascii=False), encoding="utf-8")
    print(f"Готово. Википедия: {wiki_count}, Habr: {habr_count}")
    print(f"Всего файлов: {len(list(out.glob('*.txt')))}")

if __name__ == "__main__":
    main()
