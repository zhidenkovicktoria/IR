#!/bin/bash
# Скрипт сборки и автотестов для лабораторных работ
# Запуск из корня репозитория: bash run_tests.sh

set -e
echo "========== АВТОТЕСТЫ ЛАБОРАТОРНЫХ РАБОТ =========="
echo ""

echo "=== ЛР1: Извлечение текста ==="
cd lab1
python3 extract_text.py
echo "ЛР1: OK"
cd ..

echo ""
echo "=== ЛР3: Токенизация ==="
cd lab3
python3 tokenizer.py ../lab1/extracted/ | tail -8
echo "ЛР3: OK"
cd ..

echo ""
echo "=== ЛР4: Стемминг ==="
cd lab4
python3 stemmer.py ../lab1/extracted/ | head -8
echo "ЛР4: OK"
cd ..

echo ""
echo "=== ЛР5: Закон Ципфа ==="
cd lab5
python3 zipf.py ../lab1/extracted/ | head -6
echo "ЛР5: OK (график zipf_plot.png)"
cd ..

echo ""
echo "=== ЛР6: Булев индекс ==="
cd lab6
python3 indexer.py ../lab1/extracted/ index.bin
echo "ЛР6: OK"
cd ..

echo ""
echo "=== ЛР7: Булев поиск (тест запросов) ==="
cd lab7
echo -e "python\npython && язык\n!habr" | python3 search.py ../lab6/index.bin 2>&1 | head -30
echo "ЛР7: OK"
cd ..

echo ""
echo "========== ВСЕ ТЕСТЫ ПРОЙДЕНЫ =========="
