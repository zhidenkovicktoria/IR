#!/bin/bash
# Автотест ЛР2: синтаксис и структура краулера (MongoDB требует запущенного сервера)
set -e
cd "$(dirname "$0")/../../lab2"
python3 -m py_compile crawler.py && echo "[OK] синтаксис crawler.py"
grep -q "MongoClient" crawler.py && echo "[OK] MongoDB"
grep -q "crawled_at" crawler.py && echo "[OK] Unix timestamp"
grep -q "html" crawler.py && echo "[OK] сырой HTML"
test -f config.yaml && echo "[OK] config.yaml"
echo "[OK] ЛР2 структура в порядке (для полного теста запустите MongoDB и crawler.py)"
