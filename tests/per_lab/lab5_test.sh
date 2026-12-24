#!/bin/bash
# Два коротких файла с известными частотами.
# alpha четыре раза, beta два, gamma один.
# Первая строка данных: ранг 1, частота 4, C/ранг = 4.
set -e
cd "$(dirname "$0")/../../lab5"
c++ -std=c++17 -o /tmp/zipf zipf.cpp
src=$(mktemp -d)
work=$(mktemp -d)
printf 'alpha alpha alpha beta\n' > "$src/a.txt"
printf 'alpha beta gamma\n' > "$src/b.txt"
out=$(cd "$work" && /tmp/zipf "$src")
echo "$out"
echo "$out" | grep -q "Уникальных терминов: 3"
echo "$out" | grep -q "Самый частый: alpha (4)"
read -r rank freq ideal < "$work/zipf_data.txt"
test "$rank" = "1"
test "$freq" = "4"
echo "[OK] ЛР5: частоты сошлись, файл графика начинается с 1 4"
