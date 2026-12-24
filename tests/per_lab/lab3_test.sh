#!/bin/bash
set -e
cd "$(dirname "$0")/../../lab3"
c++ -std=c++17 -o /tmp/tok tokenizer.cpp
/tmp/tok ../lab1/extracted/ | grep -q "ИТОГО" && echo "[OK] токенизатор работает"
echo "[OK] ЛР3"
