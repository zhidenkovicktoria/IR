#!/bin/bash
set -e
echo "========== АВТОТЕСТЫ (C++ ядро) =========="

echo "=== ЛР1 (Python, обвязка) ==="
cd lab1 && python3 extract_text.py >/dev/null && echo "OK" && cd ..

echo "=== ЛР3 токенизация (C++) ==="
cd lab3 && c++ -std=c++17 -o /tmp/tok tokenizer.cpp && /tmp/tok ../lab1/extracted/ | tail -4 && cd ..

echo "=== ЛР4 стемминг (C++) ==="
cd lab4 && c++ -std=c++17 -O2 -o /tmp/stem stem.cpp && /tmp/stem ../lab1/extracted/wiki_python.txt | head -3 && cd ..

echo "=== ЛР5 Ципф (C++) ==="
cd lab5 && c++ -std=c++17 -o /tmp/zipf zipf.cpp && /tmp/zipf ../lab1/extracted/ | head -3 && cd ..

echo "=== cpp_core: индекс + поиск ==="
cd cpp_core
g++ -std=c++17 -Iinclude -o /tmp/indexer src/index.cpp src/tokenizer.cpp src/indexer_main.cpp
g++ -std=c++17 -Iinclude -o /tmp/searcher src/index.cpp src/tokenizer.cpp src/search_main.cpp
/tmp/indexer ../lab1/extracted /tmp/idx.bin
echo "python" | /tmp/searcher /tmp/idx.bin | head -6
cd ..

echo "========== ВСЕ ТЕСТЫ ПРОЙДЕНЫ =========="
