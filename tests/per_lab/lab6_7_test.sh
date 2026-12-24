#!/bin/bash
# Четыре своих файла, не корпус.
# python есть в doc_python и doc_both.
# java есть в doc_java и doc_both.
# windows есть только в doc_windows.
set -e
cd "$(dirname "$0")/../../cpp_core"
g++ -std=c++17 -Iinclude -o /tmp/indexer src/index.cpp src/tokenizer.cpp src/indexer_main.cpp
g++ -std=c++17 -Iinclude -o /tmp/searcher src/index.cpp src/tokenizer.cpp src/search_main.cpp
d=$(mktemp -d)
printf 'Python language tutorial\n' > "$d/doc_python.txt"
printf 'Java language tutorial\n' > "$d/doc_java.txt"
printf 'Python and Java together\n' > "$d/doc_both.txt"
printf 'Windows only\n' > "$d/doc_windows.txt"
/tmp/indexer "$d" /tmp/idx_bool.bin | grep -q "4 док."

hit() {
    echo "$1" | /tmp/searcher /tmp/idx_bool.bin
}

out=$(hit 'python')
echo "$out" | grep -q "Найдено: 2"
echo "$out" | grep -q "doc_python.txt"
echo "$out" | grep -q "doc_both.txt"

out=$(hit 'python && java')
echo "$out" | grep -q "Найдено: 1"
echo "$out" | grep -q "doc_both.txt"

out=$(hit 'python    &&    java')
echo "$out" | grep -q "Найдено: 1"

out=$(hit '(python || java) && !windows')
echo "$out" | grep -q "Найдено: 3"
echo "$out" | grep -q "doc_python.txt"
echo "$out" | grep -q "doc_java.txt"
echo "$out" | grep -q "doc_both.txt"

out=$(hit 'windows')
echo "$out" | grep -q "Найдено: 1"
echo "$out" | grep -q "doc_windows.txt"

echo "[OK] ЛР7-8: и, или, отрицание, лишние пробелы"
