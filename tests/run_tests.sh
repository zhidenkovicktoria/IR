#!/bin/bash
# Скрипт сборки и запуска автотестов (C++)
set -e
cd "$(dirname "$0")"

echo "=== Сборка C++ автотестов ==="
c++ -std=c++17 -I../cpp_core/include -o /tmp/ir_tests tests.cpp ../cpp_core/src/index.cpp ../cpp_core/src/tokenizer.cpp

echo "=== Запуск автотестов ==="
/tmp/ir_tests

echo "=== Сборка и проверка основных утилит ==="
cd ../lab3 && c++ -std=c++17 -o /tmp/tok tokenizer.cpp && /tmp/tok ../lab1/extracted/wiki_python.txt | head -2
cd ../lab4 && c++ -std=c++17 -O2 -o /tmp/stem stem.cpp && /tmp/stem | head -3
cd ../cpp_core && g++ -std=c++17 -Iinclude -o /tmp/indexer src/index.cpp src/tokenizer.cpp src/indexer_main.cpp
/tmp/indexer ../lab1/extracted /tmp/idx.bin
echo "python" | /tmp/searcher_placeholder 2>/dev/null || true
g++ -std=c++17 -Iinclude -o /tmp/searcher src/index.cpp src/tokenizer.cpp src/search_main.cpp
echo "python" | /tmp/searcher /tmp/idx.bin | head -5

echo "========== ВСЁ OK =========="
