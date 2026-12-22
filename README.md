# Информационный поиск (IR)

**Студент:** Жиденко Виктория Александровна, группа М8О-407Б-23

## Язык реализации

Всё, кроме обвязки и выкачки, на C++:

| Лаб | Что | Язык | Папка |
|-----|-----|------|-------|
| 1 | Извлечение текста из HTML | Python | `lab1/` |
| 2 | Поисковый робот (краулер) | Python | `lab2/` |
| 3 | Токенизация | **C++** | `lab3/` |
| 4 | Стемминг | **C++** | `lab4/` |
| 5 | Закон Ципфа | **C++** | `lab5/` |
| 6–7 | Индекс + булев поиск | **C++** | `cpp_core/` |
| 7 | Веб-интерфейс | Python (обвязка) | `lab7/web.py` |

Структуры индекса в `cpp_core` — собственные, без STL-контейнеров.

## Быстрый запуск

```bash
# Токенизация
cd lab3 && c++ -std=c++17 -o tokenizer tokenizer.cpp && ./tokenizer ../lab1/extracted/

# Стемминг
cd lab4 && c++ -std=c++17 -O2 -o stem stem.cpp && ./stem

# Ципф
cd lab5 && c++ -std=c++17 -o zipf zipf.cpp && ./zipf ../lab1/extracted/

# Индекс + поиск
cd cpp_core
g++ -std=c++17 -Iinclude -o indexer src/index.cpp src/tokenizer.cpp src/indexer_main.cpp
g++ -std=c++17 -Iinclude -o searcher src/index.cpp src/tokenizer.cpp src/search_main.cpp
./indexer ../lab1/extracted index.bin
echo "python" | ./searcher index.bin

# Веб
cd lab7 && python3 web.py ../cpp_core/searcher ../cpp_core/index.bin
```

## Автотесты (C++)

```bash
bash run_tests.sh
# или напрямую:
cd tests && c++ -std=c++17 -I../cpp_core/include -o tests tests.cpp ../cpp_core/src/*.cpp && ./tests
```

## Почему lab6 и lab7 в cpp_core

Индексация (ЛР6) и булев поиск (ЛР7) — это ядро поисковой системы. Они тесно связаны:
- один и тот же бинарный формат индекса (BIDX);
- одни и те же структуры данных;
- поисковик загружает то, что записал индексатор.

Поэтому они собраны в `cpp_core/` (как в примерах TPShipilova — единый C++ проект с CMake).  
Папки `lab6/` и `lab7/` содержат отчёты и веб-обвязку.

## Большой корпус (30k+)

Для демонстрации работы с большим объёмом:

```bash
cd lab1
python3 generate_corpus.py big_corpus 1000   # или 5000, 10000...
# затем индексировать:
cd ../cpp_core
./indexer ../lab1/big_corpus index_big.bin
```

Полные 30–50k можно сгенерировать так же (займёт место на диске пропорционально).  
Реальный корпус из Википедии — через дампы или API (см. отчёт).

## MongoDB без Docker

См. `lab2/MONGODB.md`.
