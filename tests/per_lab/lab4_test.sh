#!/bin/bash
# Запускает таблицу стеммера и проверяет известные строки,
# в том числе форму, которая специально не сходится.
set -e
cd "$(dirname "$0")/../../lab4"
c++ -std=c++17 -O2 -o /tmp/stem stem.cpp
out=$(/tmp/stem)
echo "$out" | grep -q "статьи → стат"
echo "$out" | grep -q "статья → стат"
echo "$out" | grep -q "бежать → беж"
echo "$out" | grep -q "бегут → бегут"
echo "$out" | grep -q "running → running"
test -f stem_tests.html
echo "[OK] ЛР4: формы «статья» сошлись, «бегут» и английский running нет"
