
# ДО 20.01.2026 РАБОТАЕТ [ТЕСТОВАЯ ВЕРСИЯ](http://194.87.201.192:5000)

# News App - Приложение новостей с JWT аутентификацией

Приложение для управления новостями с гибкой системой прав доступа (RBAC - Role-Based Access Control).

## 📋 Описание проекта

**News App** - это полноценное веб-приложение на Flask с REST API и Frontend, которое позволяет:

- Пользователям читать новости с фильтрацией и поиском
- Авторам создавать и публиковать новости
- Админам управлять пользователями, ролями и правами доступа
- Модераторам модерировать контент
- Подписчикам оставлять комментарии

### Ключевые особенности:

- ✅ **JWT аутентификация** (access + refresh токены)
- ✅ **Ролевая модель доступа** (7 ролей с разными правами)
- ✅ **Гибкая система разрешений** (permissions)
- ✅ **SQLAlchemy ORM** для работы с базой данных
- ✅ **PostgreSQL** в качестве СУБД
- ✅ **Аудит действий** пользователей
- ✅ **Подробные комментарии** в коде на русском языке
- ✅ **Docker контейнеризация** (приложение + БД)
- ✅ **Полные тесты** аутентификации и авторизации

---

## 🏗️ Архитектура проекта

```
news-app/
├── app/                        # Основное приложение
│   ├── __init__.py            # Фабрика приложения
│   ├── models/                # Модели базы данных (ORM)
│   │   ├── user.py           # Модель User
│   │   ├── role.py           # Модели Role и Permission
│   │   ├── news.py           # Модель News
│   │   ├── comment.py        # Модель Comment
│   │   └── audit_log.py      # Модель AuditLog
│   ├── routes/                # API endpoints
│   │   ├── auth.py           # Аутентификация (регистрация, вход)
│   │   ├── news.py           # Управление новостями
│   │   ├── users.py          # Управление пользователями
│   │   ├── roles.py          # Управление ролями и разрешениями
│   │   └── comments.py       # Комментарии
│   └── utils/                 # Вспомогательные функции
│       ├── jwt_utils.py      # JWT токены
│       └── decorators.py     # Декораторы доступа
├── config.py                  # Конфигурация приложения
├── run.py                     # Точка входа (запуск сервера)
├── init_db.py                 # Инициализация базы данных
├── requirements.txt           # Зависимости Python
├── .gitignore                 # Исключения для Git
├── init.sql                   # SQL скрипт создания таблиц
└── README.md                  # Этот файл
```

---

## 🚀 Установка и запуск

### Вариант 1: Docker (Рекомендуется)

Самый простой способ запуска - использовать Docker Compose. Всё запустится в 2 контейнерах (приложение + БД):

```bash
# Запуск приложения и базы данных
docker-compose up -d

# Проверка статуса
docker-compose ps

# Просмотр логов
docker-compose logs -f app

# Остановка
docker-compose down
```

Приложение будет доступно по адресу: **http://localhost:5000**

### Вариант 2: Локальная установка

#### 1. Установка зависимостей

```bash
# Перейдите в директорию проекта
cd news-app

# Создайте виртуальное окружение (рекомендуется)
python -m venv venv

# Активируйте виртуальное окружение
# На macOS/Linux:
source venv/bin/activate
# На Windows:
venv\Scripts\activate

# Установите зависимости
pip install -r requirements.txt
```

#### 2. Запуск базы данных

База данных PostgreSQL должна быть запущена. Варианты:

**Вариант A: Docker (рекомендуется)**
```bash
docker run -d \
  --name newsapp-db \
  -e POSTGRES_DB=newsapp_db \
  -e POSTGRES_USER=newsapp \
  -e POSTGRES_PASSWORD=newsapp_password \
  -p 5432:5432 \
  postgres:16-alpine
```

**Вариант B: Локальная PostgreSQL**
Убедитесь, что PostgreSQL установлен и запущен, создайте базу данных.

#### 3. Настройка подключения к БД

Создайте файл `.env` в корне проекта:

```bash
SECRET_KEY=your-secret-key-here
DATABASE_URL=postgresql://newsapp:newsapp_password@localhost:5432/newsapp_db
SQLALCHEMY_DATABASE_URI=postgresql://newsapp:newsapp_password@localhost:5432/newsapp_db
```

#### 4. Инициализация базы данных

Запустите скрипт инициализации:

```bash
python database/init_db.py
```

#### 5. Запуск приложения

```bash
python run.py
```

Приложение будет доступно по адресу: **http://localhost:5000**

### Проверка работоспособности

```bash
curl http://localhost:5000/health
```

Ответ:
```json
{
  "status": "ok",
  "message": "News API работает"
}
```

---

## 🧪 Тестирование

Проект включает полные тесты для проверки аутентификации и авторизации.

### Запуск тестов

```bash
# Установка зависимостей для тестирования
pip install pytest pytest-cov

# Запуск всех тестов
pytest tests/

# Запуск с выводом подробной информации
pytest tests/ -v

# Запуск только тестов аутентификации
pytest tests/test_auth.py -v

# Запуск с coverage отчетом
pytest --cov=app tests/ --cov-report=html

# Запуск конкретного теста
pytest tests/test_auth.py::TestAuthentication::test_login_valid_credentials -v
```

### Особенности тестов

- **Изолированная БД:** Каждый тест использует временную SQLite базу данных в памяти
- **Автоматическая очистка:** БД автоматически удаляется после завершения тестов
- **Fixtures:** Удобные фикстуры для создания тестовых данных (пользователи, роли, новости)
- **Проверка RBAC:** Полное тестирование ролевой модели доступа

### Покрытие тестами

Тесты проверяют:
- ✅ Регистрацию и вход пользователей
- ✅ Получение и обновление JWT токенов
- ✅ Доступ к ресурсам с разными ролями
- ✅ CRUD операции для новостей, комментариев, пользователей
- ✅ Управление ролями и разрешениями
- ✅ Защиту эндпоинтов от неавторизованного доступа

---

## 📚 Документация по управлению доступом

Полное описание системы управления ограничениями доступа (RBAC) находится в файле:

**📄 [ACCESS_CONTROL.md](ACCESS_CONTROL.md)**

В этом файле описано:
- Архитектура системы доступа
- Матрица прав доступа для всех ролей
- Механизмы проверки прав
- API эндпоинты управления доступом
- Примеры использования
- Рекомендации по безопасности

---

## 🎭 Роли и разрешения

### 7 ролей в системе:

| Роль | Описание | Права |
|------|----------|-------|
| **admin** | Полный доступ ко всем функциям | Все разрешения |
| **chief_editor** | Главный редактор | Публикация/отклонение новостей, редактирование любого контента |
| **editor** | Редактор | Создание и публикация новостей, редактирование своих (в течение 24ч) |
| **journalist** | Журналист | Написание новостей (только черновики) |
| **moderator** | Модератор | Скрытие/удаление контента, бан пользователей |
| **subscriber** | Подписчик | Чтение платного контента + комментарии |
| **reader** | Читатель | Чтение бесплатных новостей |

### Система разрешений (Permissions):

Разрешения имеют формат `ресурс:действие`:

**Новости:**
- `news:create` - создавать
- `news:read` - читать
- `news:read_all` - читать все (включая черновики)
- `news:update` - редактировать любые
- `news:update_own_only` - редактировать только свои
- `news:delete` - удалять
- `news:publish` - публиковать

**Пользователи:**
- `users:create`, `users:read`, `users:update`, `users:delete`, `users:manage_roles`

**Комментарии:**
- `comments:create`, `comments:read`, `comments:update`, `comments:delete`, `comments:moderate`

---

## 📡 API Documentation


### Аутентификация

#### Регистрация
```bash
POST api/auth/register
Content-Type: application/json

{
  "short_username": "ivan_ivanov",
  "username": "Иван",
  "secondname": "Иванов",
  "email": "ivan@example.com",
  "password": "password123"
}
```

#### Вход
```bash
POST api/auth/login
Content-Type: application/json

{
  "username": "admin",
  "password": "admin123"
}
```

**Ответ:**
```json
{
  "message": "Успешный вход",
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": 1,
    "short_username": "admin",
    "roles": ["admin"]
  }
}
```

### Новости

#### Получить список новостей
```bash
GET api/news/?status=published&category=Спорт&page=1&per_page=10
Authorization: Bearer <access_token>
```

#### Создать новость
```bash
POST /api/news/
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "title": "Заголовок новости",
  "content": "Содержание новости...",
  "category": "Спорт",
  "status": "draft"
}
```

#### Опубликовать новость
```bash
POST /api/news/<news_id>/publish
Authorization: Bearer <access_token>
```

---

## 🔐 Права доступа

### Примеры проверки прав в коде:

**Проверка роли:**
```python
if user.has_role('admin'):
    print("Пользователь - админ")
```

**Проверка разрешения:**
```python
if user.has_permission('news', 'create'):
    print("Пользователь может создавать новости")
```

**Защита endpoint:**
```python
@news_bp.route('/', methods=['POST'])
@token_required
@permission_required('news', 'create')
def create_news(current_user):
    # Только пользователи с разрешением news:create могут создать новость
    pass
```

---

## 🧪 Тестирование с curl

### Примеры запросов:

```bash
# 1. Регистрация
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"short_username":"test","username":"Тест","secondname":"Тестов","email":"test@test.com","password":"test123"}'

# 2. Вход
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'

# 3. Получить новости
curl http://localhost:5000/api/news/

# 4. Создать новость (с токеном)
curl -X POST http://localhost:5000/api/news/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <access_token>" \
  -d '{"title":"Новость","content":"Текст","category":"Спорт"}'
```

---

## 🛠️ Технологический стек

- **Python 3.8+**
- **Flask 3.0** - веб-фреймворк
- **SQLAlchemy** - ORM для работы с БД
- **PostgreSQL 16** - СУБД
- **JWT** - аутентификация
- **Flask-Bcrypt** - хеширование паролей
- **Flask-CORS** - поддержка CORS
- **Flask-Migrate** - миграции БД

---

## 📝 Дополнительные ресурсы

### Файлы проекта:
- **[ACCESS_CONTROL.md](ACCESS_CONTROL.md)** - Полное описание системы управления доступом (RBAC)
- **[tests/](tests/)** - Тесты аутентификации и авторизации
- **[run_tests.sh](run_tests.sh)** - Скрипт для запуска тестов
- **[docker-compose.yml](docker-compose.yml)** - Docker конфигурация
- **[.env.example](.env.example)** - Пример конфигурации


