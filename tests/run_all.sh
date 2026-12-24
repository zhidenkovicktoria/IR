#!/bin/bash
# Из корня репозитория: bash tests/run_all.sh
# Сначала блок на C++, потом каждая лабораторная отдельно.
set -e
cd "$(dirname "$0")/.."
echo "=== C++ : токены, основы, индекс ==="
bash tests/run_unit_tests.sh
for s in lab1 lab2 lab3 lab4 lab5 lab6_7; do
    echo
    echo "=== $s ==="
    bash "tests/per_lab/${s}_test.sh"
done
echo
echo "========== ВСЕ ПРОВЕРКИ ПРОЙДЕНЫ =========="
