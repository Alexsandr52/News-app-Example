#!/bin/bash
set -e

echo "========================================="
echo "Запуск News App"
echo "========================================="

# Инициализация БД при первом запуске
echo "Проверка БД..."
python -c "
import sys
sys.path.insert(0, '/app')
from app import create_app, db
from app.models.user import User
from app.models.role import Role, Permission
from app.models.news import News
from app.models.comment import Comment
from app.models.audit_log import AuditLog

app = create_app('production')
with app.app_context():
    # Проверяем, существуют ли таблицы
    from sqlalchemy import inspect
    inspector = inspect(db.engine)
    tables = inspector.get_table_names()

    if not tables:
        print('Создание таблиц...')
        db.create_all()
        print('✅ Таблицы созданы')

        # Создаем роли и разрешения
        print('Создание ролей и разрешений...')

        # Создаем разрешения
        permissions = [
            # Новости
            ('news', 'create', 'Создание новостей'),
            ('news', 'read', 'Чтение новостей'),
            ('news', 'update', 'Редактирование новостей'),
            ('news', 'delete', 'Удаление новостей'),
            ('news', 'publish', 'Публикация новостей'),
            # Комментарии
            ('comments', 'create', 'Создание комментариев'),
            ('comments', 'read', 'Чтение комментариев'),
            ('comments', 'update', 'Редактирование комментариев'),
            ('comments', 'delete', 'Удаление комментариев'),
            # Пользователи
            ('users', 'create', 'Создание пользователей'),
            ('users', 'read', 'Чтение пользователей'),
            ('users', 'update', 'Редактирование пользователей'),
            ('users', 'delete', 'Удаление пользователей'),
            # Роли
            ('roles', 'create', 'Создание ролей'),
            ('roles', 'read', 'Чтение ролей'),
            ('roles', 'update', 'Редактирование ролей'),
            ('roles', 'delete', 'Удаление ролей'),
        ]

        perm_objects = {}
        for resource, action, desc in permissions:
            perm = Permission.query.filter_by(resource=resource, action=action).first()
            if not perm:
                perm = Permission(resource=resource, action=action, description=desc)
                db.session.add(perm)
            perm_objects[f'{resource}:{action}'] = perm

        # Создаем роли
        roles_data = {
            'admin': {
                'description': 'Администратор системы',
                'permissions': list(perm_objects.values())
            },
            'editor': {
                'description': 'Редактор новостей',
                'permissions': [
                    perm_objects['news:create'],
                    perm_objects['news:read'],
                    perm_objects['news:update'],
                    perm_objects['news:publish'],
                    perm_objects['comments:create'],
                    perm_objects['comments:read'],
                    perm_objects['comments:update'],
                    perm_objects['comments:delete'],
                ]
            },
            'journalist': {
                'description': 'Журналист',
                'permissions': [
                    perm_objects['news:create'],
                    perm_objects['news:read'],
                    perm_objects['news:update'],
                    perm_objects['comments:create'],
                    perm_objects['comments:read'],
                    perm_objects['comments:update'],
                ]
            },
            'reader': {
                'description': 'Читатель',
                'permissions': [
                    perm_objects['news:read'],
                    perm_objects['comments:create'],
                    perm_objects['comments:read'],
                    perm_objects['comments:update'],
                ]
            }
        }

        for role_name, role_info in roles_data.items():
            role = Role.query.filter_by(name=role_name).first()
            if not role:
                role = Role(name=role_name, description=role_info['description'])
                role.permissions = role_info['permissions']
                db.session.add(role)

        db.session.commit()
        print('✅ Роли и разрешения созданы')

        # Создаем тестовых пользователей
        print('Создание тестовых пользователей...')

        test_users = [
            {
                'short_username': 'admin',
                'username': 'Admin',
                'secondname': 'User',
                'email': 'admin@newsapp.com',
                'password': 'admin123',
                'role': 'admin'
            },
            {
                'short_username': 'editor1',
                'username': 'Editor',
                'secondname': 'One',
                'email': 'editor1@newsapp.com',
                'password': 'editor123',
                'role': 'editor'
            },
            {
                'short_username': 'journalist1',
                'username': 'Journalist',
                'secondname': 'One',
                'email': 'journalist1@newsapp.com',
                'password': 'journalist123',
                'role': 'journalist'
            },
            {
                'short_username': 'reader1',
                'username': 'Reader',
                'secondname': 'One',
                'email': 'reader1@newsapp.com',
                'password': 'reader123',
                'role': 'reader'
            }
        ]

        for user_data in test_users:
            user = User.query.filter_by(short_username=user_data['short_username']).first()
            if not user:
                user = User(
                    short_username=user_data['short_username'],
                    username=user_data['username'],
                    secondname=user_data['secondname'],
                    email=user_data['email']
                )
                user.set_password(user_data['password'])
                role = Role.query.filter_by(name=user_data['role']).first()
                if role:
                    user.roles.append(role)
                db.session.add(user)

        db.session.commit()
        print('✅ Тестовые пользователи созданы')
        print('📝 Тестовые аккаунты:')
        print('   - admin / admin123 (Админ)')
        print('   - editor1 / editor123 (Редактор)')
        print('   - journalist1 / journalist123 (Журналист)')
        print('   - reader1 / reader123 (Читатель)')
    else:
        print(f'✅ БД уже инициализирована ({len(tables)} таблиц)')
"

echo "========================================="
echo "Запуск Gunicorn..."
echo "========================================="
exec "$@"
