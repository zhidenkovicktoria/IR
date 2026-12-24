#!/bin/bash
# Автотест ЛР1: добыча и извлечение текста
set -e
cd "$(dirname "$0")/../../lab1"
echo "=== ЛР1: Извлечение текста из samples ==="
python3 extract_text.py
test -f stats.json && echo "[OK] stats.json"
test -d extracted && ls extracted/*.txt | wc -l
echo "[OK] ЛР1 пройден"
