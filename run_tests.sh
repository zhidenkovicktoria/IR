#!/bin/bash
# Автотесты: Python-обвязка + C++ ядро
set -e
echo "========== АВТОТЕСТЫ =========="

echo "=== ЛР1 (Python, обвязка) ==="
cd lab1 && python3 extract_text.py >/dev/null && echo "OK" && cd ..

echo "=== ЛР4 стемминг (C++) ==="
cd lab4_cpp
c++ -std=c++17 -O2 -o /tmp/stem stem.cpp
/tmp/stem ../lab1/extracted/wiki_python.txt | head -5
echo "OK (stem_tests.html создан)"
cd ..

echo "=== C++ ядро: индекс + поиск ==="
cd cpp_core
g++ -std=c++17 -Iinclude -o /tmp/indexer src/index.cpp src/tokenizer.cpp src/indexer_main.cpp
g++ -std=c++17 -Iinclude -o /tmp/searcher src/index.cpp src/tokenizer.cpp src/search_main.cpp
/tmp/indexer ../lab1/extracted /tmp/test_idx.bin
echo -e "python\n(python || java)" | /tmp/searcher /tmp/test_idx.bin | head -15
echo "OK"
cd ..

echo "========== ВСЕ ТЕСТЫ ПРОЙДЕНЫ =========="
