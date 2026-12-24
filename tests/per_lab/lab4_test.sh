#!/bin/bash
set -e
cd "$(dirname "$0")/../../lab4"
c++ -std=c++17 -O2 -o /tmp/stem stem.cpp
/tmp/stem | grep -q "Тесты записаны" && echo "[OK] стеммер + HTML"
test -f stem_tests.html && echo "[OK] stem_tests.html"
echo "[OK] ЛР4"
