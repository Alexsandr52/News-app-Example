# Система управления ограничениями доступа (RBAC)

## Обзор системы

News App использует **Role-Based Access Control (RBAC)** - систему управления доступом на основе ролей. Это позволяет гибко настраивать права доступа различных пользователей к ресурсам системы.

### Основные компоненты

1. **Пользователи (Users)** - аккаунты в системе
2. **Роли (Roles)** - наборы прав доступа
3. **Разрешения (Permissions)** - права на выполнение действий над ресурсами
4. **Ресурсы (Resources)** - сущности системы (новости, пользователи, комментарии и т.д.)

---

## Архитектура системы доступа

### Модель данных

```
┌─────────────┐         ┌─────────────┐         ┌──────────────┐
│   Users     │────────>│ User_Roles  │<────────│    Roles     │
│             │  1:N    │             │    N:1  │              │
└─────────────┘         └─────────────┘         └──────┬───────┘
                                                        │
                                                        │ 1:N
                                                        │
                                               ┌────────┴────────┐
                                               │ Role_Permissions│
                                               └────────┬────────┘
                                                        │ N:1
                                               ┌────────┴────────┐
                                               │   Permissions   │
                                               │                 │
                                               │ resource:action │
                                               └─────────────────┘
```

### Формат разрешений

Разрешения имеют формат `resource:action`:

- `news:create` - создание новостей
- `news:read` - чтение новостей
- `news:update` - редактирование новостей
- `news:delete` - удаление новостей
- `news:publish` - публикация новостей
- `users:read` - чтение данных пользователей
- `users:update` - редактирование пользователей
- `users:delete` - удаление пользователей
- `comments:create` - создание комментариев
- `comments:read` - чтение комментариев
- `comments:delete` - удаление комментариев

---

## Предопределенные роли

### 1. **admin** (Администратор)
**Описание:** Полный доступ ко всем функциям системы

**Разрешения:**
- Все права на новости: `news:create`, `news:read`, `news:update`, `news:delete`, `news:publish`
- Все права на пользователей: `users:read`, `users:update`, `users:delete`
- Все права на комментарии: `comments:create`, `comments:read`, `comments:delete`
- Управление ролями и разрешениями

**Дополнительные возможности:**
- Управление ролями пользователей
- Создание/удаление ролей
- Добавление/удаление разрешений у ролей
- Просмотр всех пользователей
- Удаление любого контента

---

### 2. **chief_editor** (Главный редактор)
**Описание:** Руководитель редакции, контролирует весь контент

**Разрешения:**
- Полные права на новости: `news:create`, `news:read`, `news:update`, `news:delete`, `news:publish`
- Чтение пользователей: `users:read`
- Чтение и удаление комментариев: `comments:read`, `comments:delete`

**Дополнительные возможности:**
- Публикация любых новостей (включая черновики)
- Редактирование любой новости
- Удаление любого комментария

---

### 3. **editor** (Редактор)
**Описание:** Редактор контента, отвечает за публикацию

**Разрешения:**
- Полные права на новости: `news:create`, `news:read`, `news:update`, `news:delete`, `news:publish`
- Чтение комментариев: `comments:read`

**Дополнительные возможности:**
- Создание и публикация новостей
- Редактирование любых новостей
- Просмотр статистики

---

### 4. **journalist** (Журналист)
**Описание:** Автор контента, пишет статьи

**Разрешения:**
- Создание новостей: `news:create`
- Чтение новостей: `news:read`

**Ограничения:**
- Может создавать только черновики
- Не может публиковать новости (требует одобрение редактора)
- Может редактировать только свои новости в течение 24 часов

---

### 5. **moderator** (Модератор)
**Описание:** Модерирует пользовательский контент

**Разрешения:**
- Чтение новостей: `news:read`
- Чтение комментариев: `comments:read`
- Удаление комментариев: `comments:delete`

**Дополнительные возможности:**
- Удаление любого комментария
- Блокировка пользователей (в разработке)

---

### 6. **subscriber** (Подписчик)
**Описание:** Платный подписчик с расширенными возможностями

**Разрешения:**
- Чтение новостей: `news:read`
- Создание комментариев: `comments:create`

**Дополнительные возможности:**
- Доступ к премиум-контенту
- Возможность комментировать

---

### 7. **reader** (Читатель)
**Описание:** Обычный пользователь без специальных прав

**Разрешения:**
- Чтение новостей: `news:read`

**Ограничения:**
- Только чтение публичных новостей
- Не может комментировать

---

## Матрица доступа

| Роль         | Новости                         | Пользователи                  | Комментарии              | Админка  |
|--------------|---------------------------------|-------------------------------|--------------------------|----------|
|              | Create Read Update Delete Pub   | Read Update Delete            | Create Read Delete       |          |
| **admin**    | ✅ ✅ ✅ ✅ ✅                    | ✅ ✅ ✅                       | ✅ ✅ ✅                  | ✅       |
| **chief_editor** | ✅ ✅ ✅ ✅ ✅                | ✅                            | ✅ ✅                     | ❌       |
| **editor**   | ✅ ✅ ✅ ✅ ✅                    | ❌                            | ✅                       | ❌       |
| **journalist** | ✅ ✅ (только свои)           | ❌                            | ❌                       | ❌       |
| **moderator** | ❌ ✅                          | ❌                            | ❌ ✅ ✅                  | ❌       |
| **subscriber** | ❌ ✅                         | ❌                            | ✅ ✅                     | ❌       |
| **reader**   | ❌ ✅                           | ❌                            | ❌ ✅                     | ❌       |

---

## Механизмы проверки прав доступа

### 1. Декораторы защиты маршрутов

#### `@token_required`
Требует валидный JWT токен:
```python
@app.route('/api/news/<int:id>', methods=['PUT'])
@token_required
def update_news(current_user, news_id):
    # current_user автоматически доступен
    pass
```

#### `@admin_required`
Требует роль admin:
```python
@app.route('/api/users/', methods=['GET'])
@token_required
@admin_required
def get_all_users(current_user):
    # Только для администраторов
    pass
```

#### `@permission_required(resource, action)`
Требует конкретное разрешение:
```python
@app.route('/api/news/', methods=['POST'])
@token_required
@permission_required('news', 'create')
def create_news(current_user):
    # Требует разрешение news:create
    pass
```

### 2. Проверка прав в коде

#### Проверка роли:
```python
if current_user.has_role('admin'):
    # Пользователь является администратором
    pass
```

#### Проверка разрешения:
```python
if current_user.has_permission('news', 'publish'):
    # Пользователь может публиковать новости
    pass
```

#### Проверка множественных ролей:
```python
if current_user.has_any_role(['admin', 'moderator']):
    # Пользователь - админ или модератор
    pass
```

### 3. Проверка владения ресурсом

Для операций редактирования/удаления:

```python
@news_bp.route('/<int:news_id>', methods=['PUT'])
@token_required
def update_news(current_user, news_id):
    news = News.query.get_or_404(news_id)

    # Проверка: автор или админ/редактор
    if news.author_id != current_user.id and not current_user.has_any_role(['admin', 'editor']):
        return {'error': 'Недостаточно прав'}, 403

    # Продолжаем редактирование
    pass
```

---

## Безопасность

### Аутентификация

1. **JWT токены:**
   - Access token: 30 минут
   - Refresh token: 7 дней
   - Автоматическое обновление при истечении

2. **Хеширование паролей:**
   - Используется bcrypt
   - Соль добавляется автоматически

### Авторизация

1. **Проверка на каждом защищенном эндпоинте**
2. **Логирование всех действий в audit_logs**
3. **Soft delete для комментариев (сохраняется история)**

### Защита от распространенных атак

1. **SQL Injection:** Использование ORM (SQLAlchemy)
2. **XSS:** Экранирование данных в шаблонах
3. **CSRF:** Отключено для API (используется JWT)
4. **Brute Force:** Можно добавить rate limiting

---

## API эндпоинты управления доступом

### Управление пользователями

#### Получить всех пользователей (только admin)
```
GET /api/users/
Authorization: Bearer <admin_token>
```

#### Добавить роль пользователю (только admin)
```
POST /api/users/{user_id}/roles
Authorization: Bearer <admin_token>
Body: {"role": "editor"}
```

#### Удалить роль у пользователя (только admin)
```
DELETE /api/users/{user_id}/roles/{role_name}
Authorization: Bearer <admin_token>
```

### Управление ролями

#### Получить все роли (только admin)
```
GET /api/roles/
Authorization: Bearer <admin_token>
```

#### Создать новую роль (только admin)
```
POST /api/roles/
Authorization: Bearer <admin_token>
Body: {
  "name": "custom_role",
  "description": "Описание роли"
}
```

#### Добавить разрешение роли (только admin)
```
POST /api/roles/{role_id}/permissions
Authorization: Bearer <admin_token>
Body: {
  "resource": "news",
  "action": "publish",
  "description": "Публикация новостей"
}
```

#### Удалить разрешение у роли (только admin)
```
DELETE /api/roles/{role_id}/permissions/{permission_id}
Authorization: Bearer <admin_token>
```

#### Получить все разрешения (только admin)
```
GET /api/roles/permissions
Authorization: Bearer <admin_token>
```

---

## Примеры использования

### Пример 1: Журналист создает новость

```python
# 1. Журналист логинится
POST /api/auth/login
Body: {"username": "journalist", "password": "password"}

# 2. Получает токен
Response: {"access_token": "...", "user": {...}}

# 3. Создает новость
POST /api/news/
Authorization: Bearer <access_token>
Body: {
  "title": "Новая статья",
  "content": "Содержание статьи",
  "category": "technology"
}

# 4. Новость создается как черновик (status=draft)
```

### Пример 2: Редактор публикует новость

```python
# 1. Редактор авторизуется
POST /api/auth/login
Body: {"username": "editor", "password": "password"}

# 2. Публикует черновик
POST /api/news/123/publish
Authorization: Bearer <editor_access_token>

# 3. Новость меняет статус на published
```

### Пример 3: Админ управляет ролями

```python
# 1. Админ авторизуется
POST /api/auth/login
Body: {"username": "admin", "password": "password"}

# 2. Добавляет роль подписчика пользователю
POST /api/users/456/roles
Authorization: Bearer <admin_token>
Body: {"role": "subscriber"}

# 3. Пользователь теперь может комментировать
```

---

## Рекомендации по безопасности

1. **Используйте HTTPS в production**
2. **Храните SECRET_KEY в переменных окружения**
3. **Регулярно обновляйте зависимости**
4. **Логируйте все попытки несанкционированного доступа**
5. **Реализуйте rate limiting для API**
6. **Используйте разные базы для тестирования и production**
7. **Регулярно делайте бэкапы базы данных**

---

## Тестирование системы доступа

Запуск тестов проверки прав доступа:

```bash
# Установка зависимостей для тестов
pip install pytest pytest-cov

# Запуск всех тестов
pytest tests/

# Запуск только тестов авторизации
pytest tests/test_auth.py

# С coverage отчетом
pytest --cov=app tests/
```

Все тесты автоматически используют изолированную тестовую базу данных, которая удаляется после завершения тестов.

---

## Дополнительные ресурсы

- [Документация API](README.md)
- [Тесты](tests/)
- [Модели данных](app/models/)
