# Лабораторная работа №2. Поисковый робот

## Что сделано

Реализован краулер на Python, который:

- Принимает единственный аргумент — путь к YAML-конфигу (`config.yaml`).
- Секции конфига: `db` (параметры MongoDB) и `logic` (задержка между запросами и др.).
- Сохраняет в MongoDB документы со полями:
  - нормализованный `url`;
  - сырой HTML;
  - название источника;
  - дата обкачки (Unix timestamp).
- Поддерживает остановку в любой момент и продолжение с места остановки.
- Переобкачивает документ только если его содержимое изменилось (по хэшу).

## Результат работы (что демонстрировать)

1. Запущенный MongoDB.
2. Работающий краулер (вывод в консоль).
3. Документы в базе:

```bash
mongosh
use ir_crawler
db.documents.find().limit(3).pretty()
db.documents.countDocuments()
```

## Как запустить

```bash
# MongoDB (без Docker)
mkdir -p ~/mongodb_data
rm -f ~/mongodb_data/mongod.lock /tmp/mongodb-27017.sock
mongod --fork --logpath /tmp/mongodb.log --dbpath ~/mongodb_data

# Краулер
python3 crawler.py config.yaml
```

Подробности по установке MongoDB — в `MONGODB.md`.
