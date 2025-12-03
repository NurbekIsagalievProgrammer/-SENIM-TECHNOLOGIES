# Reports API

Backend-сервис для управления отчётами с JWT аутентификацией.

## Запуск проекта

1. Установите зависимости:
```bash
pip install -r requirements.txt
```

2. Запустите сервер:
```bash
uvicorn app.main:app --reload
```

Сервер будет доступен по адресу: `http://127.0.0.1:8000`

3. Документация API доступна по адресу: `http://127.0.0.1:8000/docs`

## Быстрый старт для тестирования

### Шаг 1: Получение токена

1. Откройте Swagger UI: `http://127.0.0.1:8000/docs`
2. Найдите эндпоинт `POST /auth/login`
3. Нажмите "Try it out"
4. Введите данные администратора:
   - **username:** `admin@example.com`
   - **password:** `admin123`
5. Нажмите "Execute"
6. Скопируйте `access_token` из ответа

### Шаг 2: Авторизация в Swagger UI

1. Нажмите кнопку **"Authorize"** (замок) в правом верхнем углу
2. Найдите схему **"HTTPBearer"**
3. Вставьте токен в поле **"Value"** (только токен, без слова "Bearer")
4. Нажмите **"Authorize"**, затем **"Close"**

### Шаг 3: Тестирование эндпоинтов

#### Тест 1: Получение информации о текущем пользователе
- Эндпоинт: `GET /auth/me`
- Нажмите "Execute"
- **Ожидаемый результат:** 200 OK с данными пользователя
```json
{
  "id": 1,
  "email": "admin@example.com",
  "role": "admin"
}
```

#### Тест 2: Создание отчёта
- Эндпоинт: `POST /reports`
- В Request body введите:
```json
{
  "category": "bug",
  "message": "Найдена ошибка в системе авторизации"
}
```
- Нажмите "Execute"
- **Ожидаемый результат:** 200 OK с данными созданного отчёта

#### Тест 3: Получение списка отчётов
- Эндпоинт: `GET /reports`
- Нажмите "Execute"
- **Ожидаемый результат:** 200 OK с массивом отчётов (admin видит все отчёты)

#### Тест 4: Регистрация нового пользователя
- Эндпоинт: `POST /auth/register`
- В Request body введите:
```json
{
  "email": "staff@example.com",
  "password": "password123",
  "role": "staff"
}
```
- Нажмите "Execute"
- **Ожидаемый результат:** 200 OK с данными созданного пользователя

#### Тест 5: Проверка прав доступа (staff видит только свои отчёты)
1. Зарегистрируйте пользователя с ролью `staff` (см. Тест 4)
2. Получите токен для этого пользователя через `POST /auth/login`
3. Авторизуйтесь с новым токеном
4. Вызовите `GET /reports`
5. **Ожидаемый результат:** только отчёты, созданные этим пользователем

## Аутентификация

API использует JWT (JSON Web Tokens) для аутентификации.

### Регистрация
```bash
POST /auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "password123",
  "role": "staff"  # опционально, по умолчанию "staff"
}
```

**Ответ:** Данные созданного пользователя (без пароля)

### Вход
```bash
POST /auth/login
Content-Type: application/x-www-form-urlencoded

username: user@example.com
password: password123
```

**Ответ:** JWT токен
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

Токен действителен **24 часа**.

### Текущий пользователь
```bash
GET /auth/me
Authorization: Bearer <token>
```

**Ответ:** Данные текущего пользователя

### Роли пользователей

- **admin** — может видеть все отчёты
- **staff** — видит только свои отчёты

**По умолчанию при запуске создаётся администратор:**
- Email: `admin@example.com`
- Password: `admin123`

## Эндпоинты

### Создание отчёта
```bash
POST /reports
Authorization: Bearer <token>
Content-Type: application/json

{
  "category": "bug",
  "message": "Описание проблемы"
}
```

**Требования:**
- `message` не может быть пустым (валидация на сервере)
- Автоматически сохраняется `user_id` (автор) и `created_at` (время создания)

**Ответ:** Данные созданного отчёта
```json
{
  "id": 1,
  "category": "bug",
  "message": "Описание проблемы",
  "created_at": "2025-12-03T19:34:10.546819",
  "user_id": 1
}
```

### Список отчётов
```bash
GET /reports
Authorization: Bearer <token>
```

**Правила доступа:**
- `admin` — видит все отчёты всех пользователей
- `staff` — видит только свои отчёты

**Ответ:** Массив отчётов
```json
[
  {
    "id": 1,
    "category": "bug",
    "message": "Описание проблемы",
    "created_at": "2025-12-03T19:34:10.546819",
    "user_id": 1
  }
]
```

## Структура проекта

```
fastapi-reports/
├── app/
│   ├── __init__.py
│   ├── main.py          # Основное приложение и маршруты
│   ├── models.py        # SQLModel модели (User, Report)
│   ├── schemas.py       # Pydantic схемы для валидации
│   ├── database.py      # Настройка базы данных (SQLite)
│   ├── auth.py          # JWT аутентификация и хеширование паролей
│   └── crud.py          # CRUD операции с БД
├── requirements.txt     # Зависимости проекта
└── README.md           # Документация
```

### Описание модулей

- **main.py** — точка входа, определяет все эндпоинты API
- **models.py** — модели данных для базы (User, Report)
- **schemas.py** — схемы для валидации входящих/исходящих данных
- **database.py** — инициализация SQLite базы данных
- **auth.py** — JWT токены, хеширование паролей (bcrypt), проверка аутентификации
- **crud.py** — операции создания и получения данных из БД

## База данных

Используется SQLite (`reports.db`). База данных создаётся автоматически при первом запуске.

**Таблицы:**
- `user` — пользователи (id, email, hashed_password, role)
- `report` — отчёты (id, category, message, created_at, user_id)

## Безопасность

- Пароли хранятся в хешированном виде (bcrypt)
- JWT токены имеют срок действия (24 часа)
- Все эндпоинты отчётов требуют аутентификации

