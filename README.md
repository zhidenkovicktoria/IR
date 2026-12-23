# Информационный поиск (МАИ)

**Студент:** Жиденко Виктория Александровна  
**Группа:** М8О-407Б-23

Репозиторий содержит лабораторные работы по курсу «Информационный поиск».

## Структура

| Папка       | Лабораторная | Описание |
|-------------|--------------|----------|
| `lab1/`     | №1           | Добыча и анализ корпуса (Википедия + Habr) |
| `lab2/`     | №2           | Поисковый робот (краулер) + MongoDB |
| `lab3/`     | №3           | Токенизация (C++) |
| `lab4/`     | №4           | Стемминг (C++) |
| `lab5/`     | №5           | Закон Ципфа (C++) |
| `cpp_core/` | №6–7         | Инвертированный индекс и булев поиск (C++) |
| `lab7/`     | №7           | Веб-интерфейс к поиску |
| `tests/`    | —            | Автотесты на C++ |

## Корпус документов

- **Википедия**: 35 000 статей (из официального дампа, тематика — география/история по категориям).
- **Habr**: несколько тысяч статей (второй источник).

Файлы лежат в `lab1/corpus/` и `lab1/corpus_habr/`.

## Быстрый запуск всех компонентов

```bash
# 1. Корпус уже скачан. Извлечение текста (если нужно):
cd lab1
python3 extract_text.py

# 2. Токенизация
cd ../lab3
g++ -std=c++17 -o tokenizer tokenizer.cpp
./tokenizer ../lab1/corpus/

# 3. Стемминг
cd ../lab4
g++ -std=c++17 -O2 -o stem stem.cpp
./stem

# 4. Закон Ципфа
cd ../lab5
g++ -std=c++17 -o zipf zipf.cpp
./zipf ../lab1/corpus/

# 5. Индекс + поиск
cd ../cpp_core
g++ -std=c++17 -Iinclude -o indexer src/index.cpp src/tokenizer.cpp src/indexer_main.cpp
g++ -std=c++17 -Iinclude -o searcher src/index.cpp src/tokenizer.cpp src/search_main.cpp
./indexer ../lab1/corpus index.bin
echo "москва" | ./searcher index.bin

# 6. Веб-интерфейс
cd ../lab7
python3 web.py ../cpp_core/searcher ../cpp_core/index.bin
```

## Автотесты

```bash
bash run_tests.sh
```

## Отчёты

PDF-отчёты по каждой лабораторной лежат в соответствующих папках (`labN/report.pdf`).

## Требования к запуску

- Linux / WSL
- g++ (C++17)
- Python 3.8+
- Для лабораторной №2: MongoDB
