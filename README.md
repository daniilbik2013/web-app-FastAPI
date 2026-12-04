<h1 align="center">Python + FastAPI</h1>

## Backend
- FastAPI ![FastAPI](https://shields.io)
- PostgreSQL ![PostgreSQL](https://shields.io)
- Asyncpg ![Asyncpg](https://shields.io)

Данное приложение это учебный проект для закреления работы с моим стеком.\
В данном приложении реализованы: пул соединения (lifespan), rate limit(slowapi), паттерны репозиториев, depends(для подмены зависимостей в тестах) и интеграционные и unit тесты написанные с помощью библиотеки pytest.

### База данных
Я реализовал базу данных и подключения к ней через lifespan, asyncpg, и контекстные менеджеры. Здесь я применил хеширование(bcrypt) для безопасности паролей пользователей.
## Запуск

После установки zip архива репозитория следуйте по шагам данной инструкции:

1. Установка зависимостей

```bash
pip install -r requirements.txt

```

2. Запуск приложения

```bash
python -m src.app.app
```
