# MongoDB без Docker (WSL / Ubuntu)

## Вариант 1: Официальный репозиторий MongoDB

```bash
# Импорт ключа и добавление репозитория
wget -qO - https://www.mongodb.org/static/pgp/server-7.0.asc | sudo apt-key add -
echo "deb [ arch=amd64,arm64 ] https://repo.mongodb.org/apt/ubuntu jammy/mongodb-org/7.0 multiverse" | sudo tee /etc/apt/sources.list.d/mongodb-org-7.0.list

sudo apt update
sudo apt install -y mongodb-org

# Запуск
sudo systemctl start mongod
sudo systemctl enable mongod

# Проверка
mongosh --eval "db.runCommand({ ping: 1 })"
```

Если `systemctl` не работает в WSL:

```bash
sudo mkdir -p /data/db
sudo mongod --fork --logpath /var/log/mongodb.log --dbpath /data/db
```

## Вариант 2: Если репозиторий не подходит под твою версию Ubuntu

Узнай версию:

```bash
lsb_release -a
```

Замени `jammy` на свою (например `focal` для 20.04, `noble` для 24.04) в строке репозитория.

## После установки

```bash
cd ~/workspace/sem7/Information-search/IR/lab2
python3 crawler.py config.yaml
```

Робот подключится к `localhost:27017`, база `infopoisk`.
