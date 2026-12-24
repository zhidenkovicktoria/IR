#!/bin/bash
# ./run_unit_tests.sh            все блоки
# ./run_unit_tests.sh lab3       только токены
# ./run_unit_tests.sh lab4       только основы индекса
# ./run_unit_tests.sh lab6       только индекс
set -e
cd "$(dirname "$0")"
g++ -std=c++17 -I../cpp_core/include -o /tmp/ir_unit tests.cpp ../cpp_core/src/index.cpp ../cpp_core/src/tokenizer.cpp
/tmp/ir_unit "$@"
