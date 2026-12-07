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

## Установка и запуск

1. Клонируйте репозиторий и перейдите в директорию проекта:
   ```bash
   git clone https://github.com/Julia888-M/devops-engineer-from-scratch-project-313.git
   cd devops-engineer-from-scratch-project-313
   ```

2. Установите зависимости:
   ```bash
   uv sync
   ```

3. Запустите сервер на порту 8080:
   ```bash
   make run
   ```

## Проверка работы

После запуска приложение будет доступно по адресу `http://localhost:8080`.
Проверить работоспособность можно через эндпоинт `/ping`:

```bash
curl http://localhost:8080/ping
# Ожидаемый ответ: pong
```

### Тесты и линтер

Запустить проверку кода линтером и автотесты можно командой:
```bash
make check
```

## Пример запуска

[![asciicast](https://asciinema.org)](https://asciinema.org/a/1vdzKfpzaEqUtTDK)

---

<details>
<summary>Автоматические тесты Хекслета</summary>

Тесты запускаются на каждый коммит. За запуск отвечает файл `.github/workflows/hexlet-check.yml` — не удаляйте и не переименовывайте ни его, ни репозиторий.
</details>

#опубликованное приложение
https://devops-engineer-from-scratch-project-313-bwzi.onrender.com

#screenshot bugsink

<img width="1514" height="1296" alt="Screenshot 2026-12-07 at 16 31 16" src="https://github.com/user-attachments/assets/b6b2bc13-9545-4650-a899-b33a7a95e69e" />

