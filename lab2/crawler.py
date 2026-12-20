#!/usr/bin/env python3
"""
Поисковый робот для лабораторной работы №2.
Единственный аргумент — путь к YAML-конфигу.
"""

import sys
import time
import hashlib
import re
from urllib.parse import urlparse, urljoin, urlunparse
from datetime import datetime

import yaml
import requests
from bs4 import BeautifulSoup
from pymongo import MongoClient, ASCENDING

USER_AGENT = "MAI-IR-Crawler/1.0 (educational; contact: student@mai.ru)"


def normalize_url(url: str) -> str:
    """Нормализация URL: нижний регистр хоста, удаление фрагмента, лишних слешей."""
    if not url:
        return ""
    parsed = urlparse(url.strip())
    scheme = parsed.scheme.lower() or "https"
    netloc = parsed.netloc.lower()
    path = parsed.path or "/"
    # Убираем двойные слеши и trailing slash (кроме корня)
    path = re.sub(r"/+", "/", path)
    if path != "/" and path.endswith("/"):
        path = path[:-1]
    # Без query и fragment для простоты (можно расширить)
    return urlunparse((scheme, netloc, path, "", "", ""))


def load_config(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def get_db(config: dict):
    db_cfg = config["db"]
    client = MongoClient(
        host=db_cfg.get("host", "localhost"),
        port=db_cfg.get("port", 27017),
        username=db_cfg.get("username"),
        password=db_cfg.get("password"),
        serverSelectionTimeoutMS=5000,
    )
    db = client[db_cfg.get("database", "infopoisk")]
    return db


def ensure_indexes(db):
    db.documents.create_index([("url", ASCENDING)], unique=True)
    db.queue.create_index([("url", ASCENDING)], unique=True)
    db.queue.create_index([("status", ASCENDING)])


def enqueue(db, url: str, source: str):
    norm = normalize_url(url)
    if not norm:
        return
    db.queue.update_one(
        {"url": norm},
        {"$setOnInsert": {"url": norm, "source": source, "status": "pending", "added_at": int(time.time())}},
        upsert=True,
    )


def fetch_page(url: str, timeout: int = 15) -> tuple[str | None, int]:
    headers = {"User-Agent": USER_AGENT}
    try:
        resp = requests.get(url, headers=headers, timeout=timeout, allow_redirects=True)
        if resp.status_code == 200 and "text/html" in resp.headers.get("Content-Type", ""):
            return resp.text, resp.status_code
        return None, resp.status_code
    except Exception as e:
        print(f"  Ошибка запроса {url}: {e}")
        return None, 0


def extract_links(html: str, base_url: str, allowed_domains: set) -> list[str]:
    soup = BeautifulSoup(html, "lxml")
    links = []
    for a in soup.find_all("a", href=True):
        href = a["href"]
        full = urljoin(base_url, href)
        norm = normalize_url(full)
        parsed = urlparse(norm)
        if parsed.netloc in allowed_domains and norm.startswith("http"):
            links.append(norm)
    return list(set(links))


def content_hash(html: str) -> str:
    return hashlib.sha256(html.encode("utf-8", errors="ignore")).hexdigest()


def should_recrawl(doc: dict, interval_hours: float) -> bool:
    last = doc.get("crawled_at", 0)
    return (time.time() - last) > interval_hours * 3600


def main():
    if len(sys.argv) != 2:
        print("Использование: python crawler.py <path_to_config.yaml>")
        sys.exit(1)

    config_path = sys.argv[1]
    config = load_config(config_path)
    logic = config.get("logic", {})
    delay = float(logic.get("delay", 1.0))
    max_pages = int(logic.get("max_pages", 1000))
    recrawl_interval = float(logic.get("recrawl_interval_hours", 24))

    db = get_db(config)
    ensure_indexes(db)

    # Добавляем начальные URL из конфига
    seeds = logic.get("seeds", [])
    allowed_domains = set()
    for seed in seeds:
        url = seed.get("url")
        source = seed.get("source", "unknown")
        if url:
            enqueue(db, url, source)
            domain = urlparse(normalize_url(url)).netloc
            if domain:
                allowed_domains.add(domain)

    print(f"Разрешённые домены: {allowed_domains}")
    print(f"Задержка: {delay} с, макс. страниц: {max_pages}")

    crawled_count = 0

    while crawled_count < max_pages:
        # Берём следующий pending из очереди
        item = db.queue.find_one_and_update(
            {"status": "pending"},
            {"$set": {"status": "processing"}},
            sort=[("added_at", ASCENDING)],
        )

        if not item:
            # Пробуем переобкачать старые документы
            print("Очередь пуста. Проверка документов на переобкачку...")
            old_docs = db.documents.find(
                {"crawled_at": {"$lt": int(time.time() - recrawl_interval * 3600)}}
            ).limit(10)
            recrawled = False
            for doc in old_docs:
                print(f"Переобкачка: {doc['url']}")
                html, status = fetch_page(doc["url"])
                time.sleep(delay)
                if html:
                    new_hash = content_hash(html)
                    if new_hash != doc.get("content_hash"):
                        db.documents.update_one(
                            {"url": doc["url"]},
                            {
                                "$set": {
                                    "html": html,
                                    "content_hash": new_hash,
                                    "crawled_at": int(time.time()),
                                    "status_code": status,
                                }
                            },
                        )
                        print(f"  Документ изменён и обновлён: {doc['url']}")
                    else:
                        db.documents.update_one(
                            {"url": doc["url"]},
                            {"$set": {"crawled_at": int(time.time())}},
                        )
                        print(f"  Изменений нет: {doc['url']}")
                    recrawled = True
                else:
                    print(f"  Не удалось получить: {doc['url']}")
            if not recrawled:
                print("Нет документов для переобкачки. Завершение.")
                break
            continue

        url = item["url"]
        source = item["source"]
        print(f"Обкачка [{crawled_count+1}]: {url} ({source})")

        html, status = fetch_page(url)
        now = int(time.time())

        if html:
            h = content_hash(html)
            # Сохраняем / обновляем документ
            db.documents.update_one(
                {"url": url},
                {
                    "$set": {
                        "url": url,
                        "html": html,
                        "source": source,
                        "crawled_at": now,
                        "content_hash": h,
                        "status_code": status,
                    },
                    "$setOnInsert": {"first_seen": now},
                },
                upsert=True,
            )
            # Извлекаем новые ссылки
            new_links = extract_links(html, url, allowed_domains)
            for link in new_links:
                enqueue(db, link, source)

            crawled_count += 1
            db.queue.update_one({"url": url}, {"$set": {"status": "done", "crawled_at": now}})
        else:
            print(f"  Пропуск (статус {status})")
            db.queue.update_one({"url": url}, {"$set": {"status": "failed", "crawled_at": now}})

        time.sleep(delay)

    print(f"Готово. Обработано страниц: {crawled_count}")


if __name__ == "__main__":
    main()
