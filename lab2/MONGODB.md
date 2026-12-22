# Установка и запуск MongoDB (для ЛР2)

## Почему не работает `mongod`

У тебя установлен только клиент (`mongosh`), а самого сервера базы данных нет.  
`mongod` — это программа-сервер. Её нужно поставить отдельно.

## Установка сервера MongoDB

Выполняй **из любой папки** (например, из домашней):

```bash
# 1. Добавляем официальный репозиторий
wget -qO - https://www.mongodb.org/static/pgp/server-7.0.asc | sudo gpg --dearmor -o /usr/share/keyrings/mongodb.gpg

echo "deb [ arch=amd64,arm64 signed-by=/usr/share/keyrings/mongodb.gpg ] https://repo.mongodb.org/apt/ubuntu jammy/mongodb-org/7.0 multiverse" | sudo tee /etc/apt/sources.list.d/mongodb-org-7.0.list

# Если у тебя не Ubuntu 22.04, замени "jammy" на свою версию:
# lsb_release -cs   ← покажет кодовое имя

sudo apt update
sudo apt install -y mongodb-org
```

## Где создавать папку для данных и почему sudo

MongoDB по умолчанию хочет хранить файлы в `/data/db`.  
Эта папка находится в корне системы, поэтому создать её может только администратор (`sudo`).

```bash
# Создаём папку (один раз)
sudo mkdir -p /data/db

# Делаем её доступной твоему пользователю
sudo chown -R $USER:$USER /data/db
```

Можно использовать и другую папку, например в домашней директории:

```bash
mkdir -p ~/mongodb_data
mongod --fork --logpath /tmp/mongodb.log --dbpath ~/mongodb_data
```

## Запуск сервера в фоне

```bash
mongod --fork --logpath /tmp/mongodb.log --dbpath /data/db
```

Проверка:

```bash
mongosh --eval "db.runCommand({ping:1})"
```

Если ответит `{ ok: 1 }` — база работает.

## Запуск краулера

```bash
cd ~/workspace/sem7/Information-search/IR/lab2
python3 crawler.py config.yaml
```

Остановить краулер — `Ctrl+C`. Сервер MongoDB продолжит работать в фоне.
