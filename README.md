# Деплой приложения на PaaS (DevOps)

[![hexlet-check](https://github.com)](https://github.com)
[![CI](https://github.com)](https://github.com)

Создайте и задеплойте веб-приложение, подключите базу данных и настройте мониторинг ошибок.

Учебный проект Хекслета: [DevOps-инженер с нуля](https://ru.hexlet.io/programs/devops-engineer-from-scratch)

## Стек

* Python 3.14
* FastAPI & Uvicorn
* `uv`
* Pytest & Ruff
* SQLModel & PostgreSQL
* Node.js & Vite (UI)

## Установка и запуск

1. Клонируйте репозиторий и перейдите в директорию проекта:

   git clone https://github.com/Julia888-M/devops-engineer-from-scratch-project-313.git
   cd devops-engineer-from-scratch-project-313
   

2. Установите зависимости:

   uv sync
   

3. Настройте переменные окружения (создайте файл .env в корне проекта):

   DATABASE_URL=postgresql://postgres@localhost:5432/appdb
   BASE_URL=http://localhost:8080
   SENTRY_DSN=
   Используйте код с осторожностью.
   (Если переменная DATABASE_URL не задана, приложение использует локальную базу SQLite).

4. Запустите приложение:
	Продакшен-режим (бэкенд раздаёт API и собранный UI на http://localhost:8080):

   make run

   Режим разработки (одновременный запуск бэкенда на 8080 и Vite dev-сервера на http://localhost:5173):
   
   make dev

## Проверка работы

После запуска приложение будет доступно по адресу `http://localhost:8080`.
Проверить работоспособность можно через эндпоинт `/ping`:

curl http://localhost:8080/ping

# Ожидаемый ответ: pong


### Тесты и линтер

Запустить проверку кода линтером и автотесты можно командой:

make check

Если нашлись ошибки, исправить их возможно командами:

uv run ruff check --fix
uv run ruff format --check

## Пример запуска

[![asciicast](https://asciinema.org)](https://asciinema.org/a/1vdzKfpzaEqUtTDK)

---

<details>
<summary>Автоматические тесты Хекслета</summary>

Тесты запускаются на каждый коммит. За запуск отвечает файл `.github/workflows/hexlet-check.yml` — не удаляйте и не переименовывайте ни его, ни репозиторий.
</details>

## Опубликованное приложение

https://devops-engineer-from-scratch-project-313-bwzi.onrender.com

## screenshot bugsink

<img width="1514" height="1296" alt="Screenshot 2026-12-07 at 16 31 16" src="https://github.com/user-attachments/assets/b6b2bc13-9545-4650-a899-b33a7a95e69e" />

