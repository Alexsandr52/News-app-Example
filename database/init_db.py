from app import create_app, db
from app.models.user import User
from app.models.role import Role, Permission
from app.models.news import News


def create_roles_and_permissions():
    """
    Создать роли и разрешения в системе
    
    Система ролей:
    1. admin - Полный доступ ко всем функциям
    2. chief_editor - Главный редактор (управление всем контентом)
    3. editor - Редактор (создание и публикация новостей, редактирование своих в течение 24ч)
    4. journalist - Журналист (только написание новостей, без публикации)
    5. moderator - Модератор (модерация контента и пользователей)
    6. subscriber - Подписчик (доступ к платному контенту + комментарии)
    7. reader - Читатель (базовый доступ только для чтения)
    """
    
    print("=" * 60)
    print("Создание ролей и разрешений...")
    print("=" * 60)
    
    print("\n1. Создание разрешений...")
    
    # Разрешения для новостей
    permissions_data = [
        # Новости
        ('news', 'create', 'Создание новостей'),
        ('news', 'read', 'Чтение новостей'),
        ('news', 'read_all', 'Чтение всех новостей (включая черновики)'),
        ('news', 'update', 'Редактирование новостей'),
        ('news', 'update_own_only', 'Редактирование только своих новостей'),
        ('news', 'delete', 'Удаление новостей'),
        ('news', 'publish', 'Публикация новостей'),
        
        # Пользователи
        ('users', 'create', 'Создание пользователей'),
        ('users', 'read', 'Чтение информации о пользователях'),
        ('users', 'update', 'Редактирование пользователей'),
        ('users', 'delete', 'Удаление пользователей'),
        ('users', 'manage_roles', 'Управление ролями пользователей'),
        
        # Комментарии
        ('comments', 'create', 'Создание комментариев'),
        ('comments', 'read', 'Чтение комментариев'),
        ('comments', 'read_deleted', 'Чтение удаленных комментариев'),
        ('comments', 'update', 'Редактирование комментариев'),
        ('comments', 'delete', 'Удаление комментариев'),
        ('comments', 'moderate', 'Модерация комментариев'),
        
        # Роли
        ('roles', 'create', 'Создание ролей'),
        ('roles', 'read', 'Чтение ролей и разрешений'),
        ('roles', 'update', 'Редактирование ролей'),
        ('roles', 'delete', 'Удаление ролей'),
        ('roles', 'manage_permissions', 'Управление разрешениями ролей'),
        
        # Аудит
        ('audit', 'read', 'Чтение логов аудита'),
    ]
    
    permissions = {}
    for resource, action, description in permissions_data:
        perm = Permission.get_or_create(resource, action, description)
        permissions[f'{resource}:{action}'] = perm
        print(f"   ✓ {resource}:{action}")
    
    print("\n2. Создание ролей...")
    
    # 1. Admin - полный доступ
    admin_role = Role.query.filter_by(name='admin').first()
    if not admin_role:
        admin_role = Role(
            name='admin',
            description='Полный доступ ко всем функциям системы'
        )
        db.session.add(admin_role)
    
    for perm in permissions.values():
        admin_role.add_permission(perm)
    print(f"   ✓ admin (все разрешения)")
    
    # 2. Chief Editor - главный редактор
    chief_editor_role = Role.query.filter_by(name='chief_editor').first()
    if not chief_editor_role:
        chief_editor_role = Role(
            name='chief_editor',
            description='Главный редактор. Управление всем контентом, публикация и отклонение новостей'
        )
        db.session.add(chief_editor_role)
    
    for perm_key in ['news:create', 'news:read', 'news:read_all', 'news:update', 'news:delete', 
                     'news:publish', 'comments:read', 'comments:moderate']:
        chief_editor_role.add_permission(permissions[perm_key])
    print(f"   ✓ chief_editor (главный редактор)")
    
    # 3. Editor - редактор
    editor_role = Role.query.filter_by(name='editor').first()
    if not editor_role:
        editor_role = Role(
            name='editor',
            description='Редактор. Может писать и публиковать новости. Может редактировать свои новости в течение 24 часов после публикации'
        )
        db.session.add(editor_role)
    
    for perm_key in ['news:create', 'news:read', 'news:read_all', 'news:update_own_only', 
                     'news:publish', 'comments:create', 'comments:read']:
        editor_role.add_permission(permissions[perm_key])
    print(f"   ✓ editor (редактор)")
    
    # 4. Journalist - журналист
    journalist_role = Role.query.filter_by(name='journalist').first()
    if not journalist_role:
        journalist_role = Role(
            name='journalist',
            description='Журналист. Может писать новости, но не публиковать (только черновики)'
        )
        db.session.add(journalist_role)
    
    for perm_key in ['news:create', 'news:read', 'news:read_all']:
        journalist_role.add_permission(permissions[perm_key])
    print(f"   ✓ journalist (журналист)")
    
    # 5. Moderator - модератор
    moderator_role = Role.query.filter_by(name='moderator').first()
    if not moderator_role:
        moderator_role = Role(
            name='moderator',
            description='Модератор. Может скрывать/удалять контент и банить пользователей'
        )
        db.session.add(moderator_role)

    for perm_key in ['news:read', 'news:delete', 'comments:read', 'comments:moderate', 
                     'comments:delete', 'users:read']:
        moderator_role.add_permission(permissions[perm_key])
    print(f"   ✓ moderator (модератор)")
    
    # 6. Subscriber - подписчик
    subscriber_role = Role.query.filter_by(name='subscriber').first()
    if not subscriber_role:
        subscriber_role = Role(
            name='subscriber',
            description='Подписчик. Может читать платный контент и оставлять комментарии'
        )
        db.session.add(subscriber_role)
    
    for perm_key in ['news:read', 'comments:create', 'comments:read']:
        subscriber_role.add_permission(permissions[perm_key])
    print(f"   ✓ subscriber (подписчик)")
    
    # 7. Reader - читатель
    reader_role = Role.query.filter_by(name='reader').first()
    if not reader_role:
        reader_role = Role(
            name='reader',
            description='Читатель. Может читать только бесплатные новости'
        )
        db.session.add(reader_role)
    
    for perm_key in ['news:read']:
        reader_role.add_permission(permissions[perm_key])
    print(f"   ✓ reader (читатель)")
    
    # Сохраняем изменения
    db.session.commit()
    
    print("\n" + "=" * 60)
    print("Роли и разрешения успешно созданы!")
    print("=" * 60)


def create_admin_user():
    """
    Создать тестового администратора
    
    Логин: admin
    Пароль: admin123
    """
    print("\n3. Создание администратора...")
    
    # Проверяем, существует ли админ
    admin = User.query.filter_by(short_username='admin').first()
    
    if not admin:
        admin = User(
            short_username='admin',
            username='Администратор',
            secondname='Системный',
            email='admin@news-app.com',
            is_active=True
        )
        admin.set_password('admin123')
        
        # Добавляем роль admin
        admin_role = Role.query.filter_by(name='admin').first()
        if admin_role:
            admin.roles.append(admin_role)
        
        db.session.add(admin)
        db.session.commit()
        
        print("   ✓ Администратор создан")
        print("   Логин: admin")
        print("   Пароль: admin123")
        print("   Email: admin@news-app.com")
    else:
        print("   ✓ Администратор уже существует")


def create_test_users():
    """
    Создать тестовых пользователей для тестирования разных ролей
    """
    print("\n4. Создание тестовых пользователей...")
    
    test_users = [
        {
            'short_username': 'editor1',
            'username': 'Иван',
            'secondname': 'Петров',
            'email': 'editor@news-app.com',
            'password': 'editor123',
            'role': 'editor'
        },
        {
            'short_username': 'journalist1',
            'username': 'Мария',
            'secondname': 'Сидорова',
            'email': 'journalist@news-app.com',
            'password': 'journalist123',
            'role': 'journalist'
        },
        {
            'short_username': 'moderator1',
            'username': 'Александр',
            'secondname': 'Козлов',
            'email': 'moderator@news-app.com',
            'password': 'moderator123',
            'role': 'moderator'
        },
        {
            'short_username': 'reader1',
            'username': 'Елена',
            'secondname': 'Новикова',
            'email': 'reader@news-app.com',
            'password': 'reader123',
            'role': 'reader'
        }
    ]
    
    for user_data in test_users:
        existing = User.query.filter_by(short_username=user_data['short_username']).first()
        
        if not existing:
            user = User(
                short_username=user_data['short_username'],
                username=user_data['username'],
                secondname=user_data['secondname'],
                email=user_data['email'],
                is_active=True
            )
            user.set_password(user_data['password'])
        
            role = Role.query.filter_by(name=user_data['role']).first()
            if role:
                user.roles.append(role)
            
            db.session.add(user)
            print(f"   ✓ {user_data['short_username']} ({user_data['role']})")
    
    db.session.commit()
    print("   ✓ Тестовые пользователи созданы")


def main():
    """
    Главная функция инициализации базы данных
    """
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 10 + "ИНИЦИАЛИЗАЦИЯ БАЗЫ ДАННЫХ NEWS-APP" + " " * 12 + "║")
    print("╚" + "=" * 58 + "╝")
    
    app = create_app('development')
    
    with app.app_context():
        # Создаем все таблицы
        print("\nСоздание таблиц...")
        db.create_all()
        print("   ✓ Таблицы созданы")
        
        # Создаем роли и разрешения
        create_roles_and_permissions()
        
        # Создаем администратора
        create_admin_user()
        
        # Создаем тестовых пользователей
        create_test_users()
        
        print("\n" + "=" * 60)
        print("✓ ИНИЦИАЛИЗАЦИЯ УСПЕШНО ЗАВЕРШЕНА!")
        print("=" * 60)
        print("\nТеперь вы можете:")
        print("  1. Запустить приложение: python run.py")
        print("  2. Войти как админ: login=admin, password=admin123")
        print("=" * 60 + "\n")


if __name__ == '__main__':
    main()
