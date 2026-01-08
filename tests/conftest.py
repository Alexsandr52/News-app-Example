import pytest
import tempfile
import os
from app import create_app, db
from app.models.user import User
from app.models.role import Role, Permission
from app.models.news import News
from app.models.comment import Comment


@pytest.fixture
def app():
    """
    Создает приложение с временной тестовой базой данных
    Использует SQLite в памяти для быстрых тестов
    """
    # Создаем временный файл для БД (автоматически удаляется)
    db_fd, db_path = tempfile.mkstemp(suffix='.db')

    # Конфигурация для тестов
    test_config = {
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': f'sqlite:///{db_path}',
        'SQLALCHEMY_TRACK_MODIFICATIONS': False,
        'SECRET_KEY': 'test-secret-key',
        'JWT_ACCESS_TOKEN_EXPIRES': 3600,
        'JWT_REFRESH_TOKEN_EXPIRES': 86400,
        'WTF_CSRF_ENABLED': False,
    }

    app = create_app(test_config)

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

    # Закрываем и удаляем временный файл
    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture
def client(app):
    """Создает тестовый клиент Flask"""
    return app.test_client()


@pytest.fixture
def runner(app):
    """Создает тестовый runner для CLI команд"""
    return app.test_cli_runner()


@pytest.fixture
def init_roles(app):
    """Инициализирует базовые роли и разрешения в БД"""
    with app.app_context():
        # Создаем разрешения
        permissions = [
            # Новости
            Permission(resource='news', action='create', description='Создание новостей'),
            Permission(resource='news', action='read', description='Чтение новостей'),
            Permission(resource='news', action='update', description='Редактирование новостей'),
            Permission(resource='news', action='delete', description='Удаление новостей'),
            Permission(resource='news', action='publish', description='Публикация новостей'),

            # Пользователи
            Permission(resource='users', action='read', description='Чтение пользователей'),
            Permission(resource='users', action='update', description='Редактирование пользователей'),
            Permission(resource='users', action='delete', description='Удаление пользователей'),

            # Комментарии
            Permission(resource='comments', action='create', description='Создание комментариев'),
            Permission(resource='comments', action='read', description='Чтение комментариев'),
            Permission(resource='comments', action='delete', description='Удаление комментариев'),
        ]
        db.session.bulk_save_objects(permissions)

        # Создаем роли
        admin_role = Role(name='admin', description='Администратор')
        editor_role = Role(name='editor', description='Редактор')
        journalist_role = Role(name='journalist', description='Журналист')
        moderator_role = Role(name='moderator', description='Модератор')
        subscriber_role = Role(name='subscriber', description='Подписчик')
        reader_role = Role(name='reader', description='Читатель')

        db.session.add_all([admin_role, editor_role, journalist_role,
                           moderator_role, subscriber_role, reader_role])

        # Добавляем разрешения ролям
        # Admin - все разрешения
        for perm in permissions:
            admin_role.add_permission(perm)

        # Editor - полные права на новости
        for perm in permissions:
            if perm.resource == 'news':
                editor_role.add_permission(perm)

        # Journalist - только создание новостей
        journalist_role.add_permission(
            Permission.query.filter_by(resource='news', action='create').first()
        )
        journalist_role.add_permission(
            Permission.query.filter_by(resource='news', action='read').first()
        )

        # Moderator - удаление комментариев
        moderator_role.add_permission(
            Permission.query.filter_by(resource='comments', action='read').first()
        )
        moderator_role.add_permission(
            Permission.query.filter_by(resource='comments', action='delete').first()
        )

        # Subscriber - создание комментариев
        subscriber_role.add_permission(
            Permission.query.filter_by(resource='comments', action='create').first()
        )
        subscriber_role.add_permission(
            Permission.query.filter_by(resource='news', action='read').first()
        )

        # Reader - только чтение
        reader_role.add_permission(
            Permission.query.filter_by(resource='news', action='read').first()
        )

        db.session.commit()

        return {
            'admin': admin_role,
            'editor': editor_role,
            'journalist': journalist_role,
            'moderator': moderator_role,
            'subscriber': subscriber_role,
            'reader': reader_role,
        }


@pytest.fixture
def test_users(app, init_roles):
    """Создает тестовых пользователей с разными ролями"""
    with app.app_context():
        users = {}

        # Admin
        admin = User(
            username='admin',
            email='admin@test.com',
            full_name='Admin User',
            short_username='admin'
        )
        admin.set_password('admin123')
        admin.add_role(init_roles['admin'])
        db.session.add(admin)
        users['admin'] = admin

        # Editor
        editor = User(
            username='editor',
            email='editor@test.com',
            full_name='Editor User',
            short_username='editor'
        )
        editor.set_password('editor123')
        editor.add_role(init_roles['editor'])
        db.session.add(editor)
        users['editor'] = editor

        # Journalist
        journalist = User(
            username='journalist',
            email='journalist@test.com',
            full_name='Journalist User',
            short_username='journalist'
        )
        journalist.set_password('journalist123')
        journalist.add_role(init_roles['journalist'])
        db.session.add(journalist)
        users['journalist'] = journalist

        # Moderator
        moderator = User(
            username='moderator',
            email='moderator@test.com',
            full_name='Moderator User',
            short_username='moderator'
        )
        moderator.set_password('moderator123')
        moderator.add_role(init_roles['moderator'])
        db.session.add(moderator)
        users['moderator'] = moderator

        # Subscriber
        subscriber = User(
            username='subscriber',
            email='subscriber@test.com',
            full_name='Subscriber User',
            short_username='subscriber'
        )
        subscriber.set_password('subscriber123')
        subscriber.add_role(init_roles['subscriber'])
        db.session.add(subscriber)
        users['subscriber'] = subscriber

        # Reader (обычный пользователь без ролей)
        reader = User(
            username='reader',
            email='reader@test.com',
            full_name='Reader User',
            short_username='reader'
        )
        reader.set_password('reader123')
        db.session.add(reader)
        users['reader'] = reader

        db.session.commit()

        # Обновляем данные из БД
        for key in users:
            db.session.refresh(users[key])

        return users


@pytest.fixture
def auth_headers(client, test_users):
    """Создает заголовки авторизации для разных пользователей"""
    headers = {}

    for key, user in test_users.items():
        response = client.post('/api/auth/login', json={
            'username': user.username,
            'password': user.username + '123'  # пароль = username + '123'
        })

        if response.status_code == 200:
            data = response.get_json()
            headers[key] = {'Authorization': f'Bearer {data["access_token"]}'}

    return headers


@pytest.fixture
def test_news(app, test_users):
    """Создает тестовые новости"""
    with app.app_context():
        news_list = []

        # Опубликованная новость
        news1 = News(
            title='Test News 1',
            content='Content of test news 1',
            category='technology',
            author_id=test_users['journalist'].id,
            status='published'
        )
        db.session.add(news1)

        # Черновик
        news2 = News(
            title='Test Draft',
            content='Draft content',
            category='politics',
            author_id=test_users['journalist'].id,
            status='draft'
        )
        db.session.add(news2)

        # Архивная новость
        news3 = News(
            title='Archived News',
            content='Archived content',
            category='sports',
            author_id=test_users['editor'].id,
            status='archived'
        )
        db.session.add(news3)

        db.session.commit()

        for news in [news1, news2, news3]:
            db.session.refresh(news)
            news_list.append(news)

        return news_list


@pytest.fixture
def test_comments(app, test_news, test_users):
    """Создает тестовые комментарии"""
    with app.app_context():
        comments = []

        comment1 = Comment(
            news_id=test_news[0].id,
            author_id=test_users['subscriber'].id,
            content='Test comment 1'
        )
        db.session.add(comment1)

        comment2 = Comment(
            news_id=test_news[0].id,
            author_id=test_users['reader'].id,
            content='Test comment 2'
        )
        db.session.add(comment2)

        db.session.commit()

        for comment in [comment1, comment2]:
            db.session.refresh(comment)
            comments.append(comment)

        return comments


def get_token(client, username, password):
    """Вспомогательная функция для получения токена"""
    response = client.post('/api/auth/login', json={
        'username': username,
        'password': password
    })
    return response.get_json().get('access_token')
