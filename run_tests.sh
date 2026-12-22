#!/bin/bash
# Автотесты на C++ + проверка утилит
set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"

echo "========== C++ АВТОТЕСТЫ =========="
cd "$ROOT/tests"
c++ -std=c++17 -I../cpp_core/include -o /tmp/ir_tests tests.cpp ../cpp_core/src/index.cpp ../cpp_core/src/tokenizer.cpp
/tmp/ir_tests

echo ""
echo "=== Проверка утилит ==="
cd "$ROOT/lab3" && c++ -std=c++17 -o /tmp/tok tokenizer.cpp && /tmp/tok ../lab1/extracted/wiki_python.txt | head -1
cd "$ROOT/lab4" && c++ -std=c++17 -O2 -o /tmp/stem stem.cpp && echo "stem OK"
cd "$ROOT/cpp_core"
g++ -std=c++17 -Iinclude -o /tmp/indexer src/index.cpp src/tokenizer.cpp src/indexer_main.cpp
g++ -std=c++17 -Iinclude -o /tmp/searcher src/index.cpp src/tokenizer.cpp src/search_main.cpp
/tmp/indexer ../lab1/extracted /tmp/idx.bin
echo "python" | /tmp/searcher /tmp/idx.bin | head -4

echo ""
echo "========== ВСЁ OK =========="
