# Кастомная система аутентификации и авторизации

## Описание проекта
Backend-приложение на Django + DRF с собственной системой аутентификации (JWT) и авторизации (RBAC с кастомными правилами доступа). Система не использует встроенные механизмы аутентификации Django, кроме базовых утилит.

## Архитектура базы данных

### 1. Таблица пользователей (`users_user`)
- `id` (PK)
- `email` (unique)
- `password` (hashed)
- `first_name`
- `last_name`
- `middle_name`
- `is_active` (bool, default=True)
- `role_id` (FK → `users_role`)
- `created_at`
- `updated_at`

### 2. Таблица ролей (`users_role`)
- `id` (PK)
- `name` (unique, например: admin, manager, user)
- `description`

### 3. Таблица бизнес-элементов (`users_businesselement`)
- `id` (PK)
- `name` (unique, например: user, product, order)
- `description`

### 4. Таблица правил доступа (`users_accessrule`)
- `id` (PK)
- `role_id` (FK → `users_role`)
- `element_id` (FK → `users_businesselement`)
- `can_read` (bool)
- `can_read_all` (bool)
- `can_create` (bool)
- `can_update` (bool)
- `can_update_all` (bool)
- `can_delete` (bool)
- `can_delete_all` (bool)

### 5. Таблица сессий (`users_session`)
- `id` (PK)
- `user_id` (FK → `users_user`)
- `token` (JWT)
- `expires_at`
- `created_at`

## Правила доступа
- Если `can_read_all = True` → доступны все объекты элемента.
- Если `can_read = True` и `can_read_all = False` → доступны только объекты, созданные пользователем (поле `owner`).
- Аналогично для update/delete.

## API Endpoints (планируемые)

### Аутентификация
- `POST /api/auth/register/`
- `POST /api/auth/login/`
- `POST /api/auth/logout/`
- `POST /api/auth/refresh/`

### Пользователь
- `GET /api/users/me/`
- `PATCH /api/users/me/`
- `DELETE /api/users/me/`

### Админка (только для роли admin)
- `GET /api/admin/roles/`
- `POST /api/admin/roles/`
- `GET /api/admin/access-rules/`
- `POST /api/admin/access-rules/`

### Mock-объекты
- `GET /api/mock/products/`
- `GET /api/mock/orders/`

## Технологии
- Python 3.10+
- Django 4.x
- Django REST Framework
- PostgreSQL
- PyJWT
- bcrypt