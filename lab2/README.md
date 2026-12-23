# Лабораторная работа №2. Поисковый робот

## Что сделано

Реализован краулер на Python, который:

- Читает YAML-конфиг (секции `db` и `logic`).
- Сохраняет документы в MongoDB (поля: нормализованный url, сырой HTML, источник, Unix timestamp).
- Умеет останавливаться и продолжать с места остановки.
- Переобкачивает документы только при изменении.

## Как запустить

```bash
# MongoDB (без Docker)
mkdir -p ~/mongodb_data
mongod --fork --logpath /tmp/mongodb.log --dbpath ~/mongodb_data

# Краулер
python3 crawler.py config.yaml
```

Подробности по установке MongoDB — в `MONGODB.md`.

## Отчёт

`report.pdf`
