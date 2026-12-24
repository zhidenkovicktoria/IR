#!/bin/bash
# Запуск unit-тестов по лабораторным
# Использование: ./run_unit_tests.sh [lab3|lab4|lab5|lab6|all]

set -e
cd "$(dirname "$0")"

echo "=== Unit-тесты ==="

if [ "$1" = "lab3" ] || [ "$1" = "all" ] || [ -z "$1" ]; then
    echo "--- ЛР3 Токенизация ---"
    g++ -std=c++17 -I../cpp_core/include -o /tmp/t3 tests.cpp ../cpp_core/src/tokenizer.cpp 2>/dev/null || true
    # тесты токенизации уже в tests.cpp
fi

echo "Запуск общего набора тестов (все ЛР):"
g++ -std=c++17 -I../cpp_core/include -o /tmp/ir_unit tests.cpp ../cpp_core/src/index.cpp ../cpp_core/src/tokenizer.cpp
/tmp/ir_unit

echo "Готово."
