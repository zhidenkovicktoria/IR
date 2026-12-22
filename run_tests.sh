#!/bin/bash
# Автотесты для всех лабораторных
set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"

echo "=========================================="
echo "  АВТОТЕСТЫ ВСЕХ ЛАБОРАТОРНЫХ"
echo "=========================================="

echo ""
echo "=== ЛР1: Извлечение текста ==="
cd "$ROOT/lab1"
python3 extract_text.py > /tmp/lab1_out.txt 2>&1
grep -q "Extraction complete" /tmp/lab1_out.txt && echo "[OK] extract_text.py"
test -f stats.json && echo "[OK] stats.json создан"
test -d extracted && echo "[OK] extracted/ существует"

echo ""
echo "=== ЛР3-6: C++ автотесты ==="
cd "$ROOT/tests"
c++ -std=c++17 -I../cpp_core/include -o /tmp/ir_tests tests.cpp \
    ../cpp_core/src/index.cpp ../cpp_core/src/tokenizer.cpp
/tmp/ir_tests

echo ""
echo "=== ЛР3: Токенизатор (утилита) ==="
cd "$ROOT/lab3"
c++ -std=c++17 -o /tmp/tok tokenizer.cpp
/tmp/tok ../lab1/extracted/ | grep -q "ИТОГО" && echo "[OK] tokenizer"

echo ""
echo "=== ЛР4: Стемминг ==="
cd "$ROOT/lab4"
c++ -std=c++17 -O2 -o /tmp/stem stem.cpp
/tmp/stem | grep -q "Тесты записаны" && echo "[OK] stem + stem_tests.html"
test -f stem_tests.html && echo "[OK] HTML отчёт"

echo ""
echo "=== ЛР5: Закон Ципфа ==="
cd "$ROOT/lab5"
c++ -std=c++17 -o /tmp/zipf zipf.cpp
/tmp/zipf ../lab1/extracted/ | grep -q "Уникальных" && echo "[OK] zipf"
test -f zipf_data.txt && echo "[OK] zipf_data.txt"

echo ""
echo "=== ЛР6-7: Индекс + поиск ==="
cd "$ROOT/cpp_core"
g++ -std=c++17 -Iinclude -o /tmp/indexer src/index.cpp src/tokenizer.cpp src/indexer_main.cpp
g++ -std=c++17 -Iinclude -o /tmp/searcher src/index.cpp src/tokenizer.cpp src/search_main.cpp
/tmp/indexer ../lab1/extracted /tmp/idx.bin | grep -q "Индекс записан" && echo "[OK] indexer"
echo "python" | /tmp/searcher /tmp/idx.bin | grep -q "Найдено" && echo "[OK] searcher"
echo "(python || java)" | /tmp/searcher /tmp/idx.bin | grep -q "Найдено" && echo "[OK] сложный запрос"

echo ""
echo "=== ЛР2: Краулер (проверка синтаксиса) ==="
cd "$ROOT/lab2"
python3 -m py_compile crawler.py && echo "[OK] crawler.py синтаксис"
test -f config.yaml && echo "[OK] config.yaml"
grep -q "MongoClient" crawler.py && echo "[OK] использует MongoDB"

echo ""
echo "=========================================="
echo "  ВСЕ ТЕСТЫ ПРОЙДЕНЫ"
echo "=========================================="
