#!/bin/bash
set -e
cd "$(dirname "$0")/../../cpp_core"
g++ -std=c++17 -Iinclude -o /tmp/indexer src/index.cpp src/tokenizer.cpp src/indexer_main.cpp
g++ -std=c++17 -Iinclude -o /tmp/searcher src/index.cpp src/tokenizer.cpp src/search_main.cpp
/tmp/indexer ../lab1/extracted /tmp/idx.bin | grep -q "Индекс записан" && echo "[OK] индекс построен"
echo "python" | /tmp/searcher /tmp/idx.bin | grep -q "Найдено" && echo "[OK] поиск"
echo "(python || java) && !c++" | /tmp/searcher /tmp/idx.bin | grep -q "Найдено" && echo "[OK] сложный запрос"
echo "[OK] ЛР6-7"
