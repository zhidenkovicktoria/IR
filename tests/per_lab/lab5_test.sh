#!/bin/bash
set -e
cd "$(dirname "$0")/../../lab5"
c++ -std=c++17 -o /tmp/zipf zipf.cpp
/tmp/zipf ../lab1/extracted/ | grep -q "Уникальных" && echo "[OK] Zipf"
test -f zipf_data.txt && echo "[OK] данные"
echo "[OK] ЛР5"
