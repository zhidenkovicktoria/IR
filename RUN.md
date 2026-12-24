# Инструкции по запуску лабораторных (для демонстрации)

Все команды из корня репозитория: `~/workspace/sem7/Information-search/IR`

## ЛР1 — Корпус

```bash
cd lab1
python3 extract_text.py          # примеры из samples/
# или скачать реальные документы из двух источников:
python3 fetch_dump.py --part 4
python3 dump_corpus.py --limit 35000
python3 lenta_corpus.py --limit 25000
find corpus corpus_lenta -name '*.txt' | wc -l
```

## ЛР2 — Краулер (нужна MongoDB)

См. `lab2/MONGODB.md` — установка и запуск сервера.

```bash
cd lab2
python3 crawler.py config.yaml
```

## ЛР3 — Токенизация

```bash
cd lab3
c++ -std=c++17 -o tokenizer tokenizer.cpp
./tokenizer ../lab1/extracted/
```

## ЛР4 — Стемминг

```bash
cd lab4
c++ -std=c++17 -O2 -o stem stem.cpp
./stem
# открыть stem_tests.html в браузере
```

## ЛР5 — Ципф

```bash
cd lab5
c++ -std=c++17 -o zipf zipf.cpp
./zipf ../lab1/extracted/
```

## ЛР6–7 — Индекс и поиск

```bash
cd cpp_core
g++ -std=c++17 -Iinclude -o indexer src/index.cpp src/tokenizer.cpp src/indexer_main.cpp
g++ -std=c++17 -Iinclude -o searcher src/index.cpp src/tokenizer.cpp src/search_main.cpp
./indexer ../lab1/extracted index.bin
echo "python" | ./searcher index.bin
echo "(python || java) && язык" | ./searcher index.bin
```

Веб:

```bash
cd lab7
python3 web.py ../cpp_core/searcher ../cpp_core/index.bin
# браузер: http://127.0.0.1:5000
```

## Все тесты

```bash
bash run_tests.sh
```
