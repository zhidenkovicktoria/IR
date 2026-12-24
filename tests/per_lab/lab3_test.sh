#!/bin/bash
# Даёт токенизатору одну английскую фразу и сверяет число слов.
# «Hello, World! Hello» — это hello, world, hello, то есть 3 токена.
set -e
cd "$(dirname "$0")/../../lab3"
c++ -std=c++17 -o /tmp/tok tokenizer.cpp
d=$(mktemp -d)
printf 'Hello, World! Hello\n' > "$d/sample.txt"
out=$(/tmp/tok "$d/sample.txt")
echo "$out"
echo "$out" | grep -q "sample.txt: 3 токенов"
echo "$out" | grep -q "ИТОГО"
echo "[OK] ЛР3: знаки препинания отброшены, осталось 3 слова"
