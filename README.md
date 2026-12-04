<h1 align="center">Python + FastAPI</h1>

## Backe
- FastAPI <img src="https://img.shields.io/badge/FastAPI 0.99.0-green?style=for-the-bde&logo=fastapi&logoColor=white" alt="FastAPI 0.99.0">
- PostgreSQL <img src="https://img.shields.io/badge/PostgreSQL-blue?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL">
- Asyncpg <img src="https://img.shields.io/badge/Asyncpg 0.32.0-blue?style=for-the-badge&logo=asyncpg&logoColor=white" alt="Asyncpg">

Данное приложение это учебный проект для закреления работы с моим стеком.\
В данном приложении реализоаны:пул соединения (lifespan), rate limit(slowapi), паттрны репозиториев, depends(для подмены зависимостей в тестах) и интеграционные и unit тесты написанные с помощью библиотеки pytest.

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
