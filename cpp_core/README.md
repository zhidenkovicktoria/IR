# Лабораторные работы №6 и №7. Индекс и булев поиск

## Что сделано

В папке `cpp_core/` реализовано ядро:

- Построение инвертированного индекса (бинарный формат BIDX).
- Булев поиск с поддержкой `&&`, `||`, `!` и скобок.
- Собственные контейнеры (без STL).

## Как запустить

```bash
cd ../cpp_core
g++ -std=c++17 -Iinclude -o indexer src/index.cpp src/tokenizer.cpp src/indexer_main.cpp
g++ -std=c++17 -Iinclude -o searcher src/index.cpp src/tokenizer.cpp src/search_main.cpp

./indexer ../lab1/corpus index.bin
echo "москва && река" | ./searcher index.bin
```

Веб-интерфейс:

```bash
cd ../lab7
python3 web.py ../cpp_core/searcher ../cpp_core/index.bin
```

## Отчёт

`../lab6/report.pdf` и `../lab7/report.pdf`
