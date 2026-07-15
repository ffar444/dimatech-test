# Тестовое веб-приложение для Dimatech

Асинхронное приложение в парадигме REST API. 

Стек: **Python, Sanic, PostgreSQL, SQLAlchemy, Alembic, Docker Compose**

## Тестовые учетные данные (накатываются автоматически при миграции):

**Пользователь:**
* Email: `user@test.com`
* Пароль: `password123`

**Администратор:**
* Email: `admin@test.com`
* Пароль: `password123`

## Запуск через Docker Compose

Убедитесь, что Docker Desktop запущен. Перейдите в папку проекта и запустите локальную сборку и старт контейнеров:

*docker-compose up -d --build*

Приложение будет доступно по адресу http://localhost:8000.

## Запуск без Docker Compose

Убедитесь, что у вас запущен локальный сервер PostgreSQL.

В корне проекта создайте пустой файл .env и заполните его следующими переменными:


*DB_USER=dimatech_user*

*DB_PASSWORD=supersecret*

*DB_NAME=dimatech_db*

*DB_HOST=localhost*

*DB_PORT=5432*

*SECRET_KEY=123*

*WEBHOOK_SECRET_KEY=gfdmhghif38yrf9ew0jkf32*

*SANIC_DEV=true*

*SQL_ECHO=false*

Создайте виртуальное окружение и установите зависимости:

*python -m venv .venv*

 *.\.venv\Scripts\activate* (Windows) | *source .venv/bin/activate* (Linux/macOS)

Установите зависимости:

*pip install -r requirements.txt*

Примените миграции (создание таблиц и заполнение таблиц тестовыми данными):

 *.\.venv\Scripts\alembic upgrade head* (Windows) | *alembic upgrade head* (Linux/macOS)

Запустите сервер:

*python src/main.py*

## Автотесты

Тесты используют уже смигрированную и заполненную тестовыми данными базу. Каждый тест выполняется в отдельной транзакции с savepoint, которая откатывается после теста.

Запуск автотестов:

*python -m pytest*
