#!/usr/bin/env python3
"""
Скачивание реальных статей из русскоязычной Википедии через API.
Использование:
  python3 download_wiki.py <выходная_папка> <количество> [категория]

Примеры:
  python3 download_wiki.py wiki_corpus 1000
  python3 download_wiki.py wiki_corpus 5000 "Программирование"

Скрипт вежливый (задержка между запросами), умеет продолжать с места остановки.
"""
import sys
import os
import time
import json
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://ru.wikipedia.org/w/api.php"
USER_AGENT = "MAI-IR-Student/1.0 (educational; contact: student@mai.ru)"
DELAY = 0.5  # секунд между запросами

def api_get(params: dict) -> dict:
    params["format"] = "json"
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))

def get_category_members(category: str, limit: int) -> list:
    """Получает список статей из категории (рекурсивно не углубляемся)."""
    titles = []
    cmcontinue = None
    while len(titles) < limit:
        params = {
            "action": "query",
            "list": "categorymembers",
            "cmtitle": f"Category:{category}",
            "cmlimit": min(500, limit - len(titles)),
            "cmtype": "page",
            "cmnamespace": 0,
        }
        if cmcontinue:
            params["cmcontinue"] = cmcontinue
        data = api_get(params)
        members = data.get("query", {}).get("categorymembers", [])
        for m in members:
            titles.append(m["title"])
        cmcontinue = data.get("continue", {}).get("cmcontinue")
        if not cmcontinue or not members:
            break
        time.sleep(DELAY)
    return titles[:limit]

def get_random_titles(n: int) -> list:
    """Случайные статьи (если категория не задана)."""
    titles = []
    while len(titles) < n:
        data = api_get({
            "action": "query",
            "list": "random",
            "rnnamespace": 0,
            "rnlimit": min(50, n - len(titles)),
        })
        for r in data.get("query", {}).get("random", []):
            titles.append(r["title"])
        time.sleep(DELAY)
    return titles[:n]

def extract_text(title: str) -> str:
    """Скачивает plaintext статьи."""
    data = api_get({
        "action": "query",
        "prop": "extracts",
        "explaintext": 1,
        "titles": title,
        "redirects": 1,
    })
    pages = data.get("query", {}).get("pages", {})
    for pid, page in pages.items():
        if pid != "-1":
            return page.get("extract", "")
    return ""

def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)

    out_dir = Path(sys.argv[1])
    count = int(sys.argv[2])
    category = sys.argv[3] if len(sys.argv) > 3 else None

    out_dir.mkdir(parents=True, exist_ok=True)
    progress_file = out_dir / ".progress.json"

    # Восстанавливаем прогресс
    done = set()
    if progress_file.exists():
        done = set(json.loads(progress_file.read_text(encoding="utf-8")))
        print(f"Продолжаем: уже скачано {len(done)}")

    print(f"Получаем список статей ({count})...")
    if category:
        titles = get_category_members(category, count + len(done))
    else:
        titles = get_random_titles(count + len(done))

    titles = [t for t in titles if t not in done][:count - len(done)]
    print(f"Будет скачано: {len(titles)}")

    for i, title in enumerate(titles):
        try:
            text = extract_text(title)
            if len(text) < 500:  # пропускаем слишком короткие
                continue
            safe_name = "".join(c if c.isalnum() or c in " _-" else "_" for c in title)[:80]
            path = out_dir / f"{safe_name}.txt"
            path.write_text(text, encoding="utf-8")
            done.add(title)
            if (i + 1) % 50 == 0:
                progress_file.write_text(json.dumps(list(done), ensure_ascii=False), encoding="utf-8")
                print(f"  {len(done)}/{count}")
            time.sleep(DELAY)
        except Exception as e:
            print(f"Ошибка на '{title}': {e}")
            time.sleep(2)

    progress_file.write_text(json.dumps(list(done), ensure_ascii=False), encoding="utf-8")
    print(f"Готово. Скачано: {len(done)} статей в {out_dir}/")

if __name__ == "__main__":
    main()
