# Pulsea — API абонементов фитнес-клуба

Небольшой backend на FastAPI и SQLite для регистрации клиентов, продажи абонементов и учёта посещений.

## Запуск

Требуется Python 3.10 или новее.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
fastapi dev app/main.py
```

При старте приложение создаёт таблицы и добавляет три тарифных плана, если их ещё нет. SQLite-файл `database.db` создаётся в текущей рабочей папке.

Интерактивная документация API: <http://127.0.0.1:8000/docs>.

## Примеры запросов

Создать клиента:

```powershell
Invoke-RestMethod -Method Post `
  -Uri http://127.0.0.1:8000/clients `
  -ContentType "application/json" `
  -Body '{"name":"Иван Петров","phone":"+79991234567"}'
```

Купить клиенту абонемент с тарифом `2`:

```powershell
Invoke-RestMethod -Method Post `
  -Uri http://127.0.0.1:8000/clients/1/memberships `
  -ContentType "application/json" `
  -Body '{"plan_id":2}'
```

Отметить посещение:

```powershell
Invoke-RestMethod -Method Post `
  -Uri http://127.0.0.1:8000/clients/1/visits
```

## Тесты

Установите зависимости проекта, включая `pytest` и `httpx`, затем из корня репозитория выполните:

```powershell
python -m pytest
```

Тесты используют отдельную временную SQLite-базу и не изменяют рабочий `database.db`.