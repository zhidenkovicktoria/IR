# Информационный поиск (IR)

Репозиторий с лабораторными работами по курсу «Информационный поиск».

## Лабораторная работа №1 — Добыча корпуса документов

Отчёт и материалы находятся в папке `lab1/`.

### Структура lab1/

- `report.md` — отчёт
- `samples/` — примеры сырых документов (HTML)
- `extracted/` — выделенный текст
- `extract_text.py` — скрипт извлечения текста
- `stats.json` — статистика по примерам

### Запуск извлечения текста

```bash
cd lab1
python3 extract_text.py
```

Требуется: Python 3, beautifulsoup4, lxml.

## Лабораторная работа №2 — Поисковый робот

Отчёт и код находятся в папке `lab2/`.

### Структура lab2/

- `crawler.py` — поисковый робот
- `config.yaml` — пример конфигурации
- `requirements.txt` — зависимости
- `report.md` — отчёт

### Запуск

```bash
# Запустить MongoDB
docker run --name ir-mongo -d -p 27017:27017 mongo

cd lab2
pip install -r requirements.txt
python3 crawler.py config.yaml
```

## Лабораторная работа №3 — Токенизация

Отчёт и код находятся в папке `lab3/`.

### Структура lab3/

- `tokenizer.py` — токенизатор
- `report.md` — отчёт с правилами, статистикой и анализом скорости

### Запуск

```bash
cd lab3
python3 tokenizer.py ../lab1/extracted/
```

## Лабораторная работа №4 — Стемминг

Отчёт и код находятся в папке `lab4/`.

### Структура lab4/

- `stemmer.py` — стеммер (суффиксный, русский + английский)
- `report.md` — отчёт

### Запуск

```bash
cd lab4
python3 stemmer.py ../lab1/extracted/
```

## Лабораторная работа №5 — Закон Ципфа

Отчёт, код и график находятся в папке `lab5/`.

### Структура lab5/

- `zipf.py` — скрипт построения распределения и графика
- `zipf_plot.png` — график (log-log + Ципф + Мандельброт)
- `report.md` — отчёт

### Запуск

```bash
cd lab5
python3 zipf.py ../lab1/extracted/
```

Требуется matplotlib.
