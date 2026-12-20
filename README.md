# Информационный поиск (IR)

Репозиторий лабораторных работ по курсу «Информационный поиск».

**Студент:** Жиденко Виктория Александровна, группа М8О-407Б-23

## Соответствие требованиям по языку

- **Основные компоненты (C/C++ без STL для структур индекса):**
  - `cpp_core/` — индексатор и булев поиск
  - `lab4/` — стемминг
- **Python (только обвязка и выкачка):**
  - `lab1/` — извлечение текста из HTML
  - `lab2/` — поисковый робот
  - `lab7/web.py` — тонкая веб-обвязка над C++ поисковиком
- **Анализ:**
  - `lab5/` — закон Ципфа (график)

## Сборка и запуск C++ ядра

```bash
cd cpp_core
g++ -std=c++17 -Iinclude -o indexer src/index.cpp src/tokenizer.cpp src/indexer_main.cpp
g++ -std=c++17 -Iinclude -o searcher src/index.cpp src/tokenizer.cpp src/search_main.cpp

./indexer ../lab1/extracted index.bin
echo "python && язык" | ./searcher index.bin
```

## Стемминг

```bash
cd lab4
c++ -std=c++17 -O2 -o stem stem.cpp
./stem
./stem ../lab1/extracted/wiki_python.txt
```

## Веб-интерфейс

```bash
cd lab7
python3 web.py ../cpp_core/searcher ../cpp_core/index.bin
# http://localhost:5000
```

## Автотесты

```bash
bash run_tests.sh
```

## Отчёт

- `Отчет_ИП_Жиденко.docx`
- `Отчет_ИП_Жиденко.pdf`
