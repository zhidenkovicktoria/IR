# Лабораторная работа №4 — Стемминг (C++)

Реализация на C++17 (соответствует требованиям курса).

## Сборка и запуск

```bash
cd lab4_cpp
c++ -std=c++17 -O2 -o stem stem.cpp
./stem                          # только тесты → stem_tests.html
./stem ../lab1/extracted/wiki_python.txt   # + статистика по файлу
```

Генерируется `stem_tests.html` с группами слов и их основами.

## Примечание

Это rule-based стеммер (в духе упрощённого Snowball). Для полной версии Snowball можно расширить набор правил (PERF, REFL, ADJ, VERB, NOUN и т.д.), как в примере lizabeth2616/laba_info.
