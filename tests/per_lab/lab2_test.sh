#!/bin/bash
# Проверяет нормализацию адреса, два источника в конфиге
# и, если MongoDB запущена, одну запись в отдельную тестовую базу.
# Базу infopoisk не трогает.
set -e
cd "$(dirname "$0")/../../lab2"
python3 - <<'PY'
import crawler, yaml

assert crawler.normalize_url("HTTPS://Lenta.RU/rubrics/russia/#frag") == "https://lenta.ru/rubrics/russia"
assert crawler.normalize_url("https://ru.wikipedia.org/wiki/Python/") == "https://ru.wikipedia.org/wiki/Python"
print("[OK] адрес без хвоста, фрагмента и лишнего регистра")

cfg = yaml.safe_load(open("config.yaml", encoding="utf-8"))
sources = {s["source"] for s in cfg["logic"]["seeds"]}
assert "wikipedia" in sources and "lenta" in sources, sources
assert cfg["db"]["database"] == "infopoisk"
assert cfg["logic"]["delay"] > 0
print("[OK] в конфиге оба источника, база infopoisk, пауза задана")

try:
    from pymongo import MongoClient
    client = MongoClient("localhost", 27017, serverSelectionTimeoutMS=800)
    client.admin.command("ping")
except Exception as e:
    print("[SKIP] MongoDB не отвечает, живую запись не проверяла:", type(e).__name__)
else:
    db = client["infopoisk_test_autocheck"]
    db.documents.delete_many({})
    db.documents.insert_one({
        "url": "https://lenta.ru/test",
        "html": "<p>проверка</p>",
        "source": "lenta",
        "crawled_at": 1,
        "content_hash": "abc",
        "status_code": 200,
    })
    assert db.documents.count_documents({"source": "lenta"}) == 1
    db.documents.delete_many({})
    print("[OK] тестовая база infopoisk_test_autocheck: запись прочитана и удалена")
print("[OK] ЛР2")
PY
