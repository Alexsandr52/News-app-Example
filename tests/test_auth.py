"""
Тесты аутентификации и авторизации

Проверяют:
1. Регистрацию пользователей
2. Вход в систему (login)
3. Получение и обновление токенов
4. Доступ к защищенным ресурсам
5. Проверку прав доступа (RBAC)
"""

import pytest
import json
from app.models.user import User
from app.models.role import Role


class TestAuthentication:
    """Тесты аутентификации"""

    def test_register_new_user(self, client):
        """Тест регистрации нового пользователя"""
        response = client.post('/api/auth/register', json={
            'username': 'newuser',
            'email': 'newuser@test.com',
            'password': 'password123',
            'full_name': 'New User'
        })

        data = response.get_json()

        assert response.status_code == 201
        assert data['message'] == 'Пользователь создан'
        assert 'user' in data
        assert data['user']['username'] == 'newuser'
        assert data['user']['email'] == 'newuser@test.com'
        assert 'password' not in data['user']  # Пароль не должен возвращаться

    def test_register_duplicate_username(self, client, test_users):
        """Тест регистрации с существующим username"""
        response = client.post('/api/auth/register', json={
            'username': 'admin',  # Уже существует
            'email': 'another@test.com',
            'password': 'password123'
        })

        data = response.get_json()

        assert response.status_code == 400
        assert 'error' in data

    def test_register_missing_fields(self, client):
        """Тест регистрации без обязательных полей"""
        response = client.post('/api/auth/register', json={
            'username': 'testuser'
            # Нет password
        })

        data = response.get_json()

        assert response.status_code == 400
        assert 'error' in data

    def test_login_valid_credentials(self, client, test_users):
        """Тест входа с валидными данными"""
        response = client.post('/api/auth/login', json={
            'username': 'admin',
            'password': 'admin123'
        })

        data = response.get_json()

        assert response.status_code == 200
        assert 'access_token' in data
        assert 'refresh_token' in data
        assert 'user' in data
        assert data['user']['username'] == 'admin'

    def test_login_invalid_username(self, client):
        """Тест входа с несуществующим username"""
        response = client.post('/api/auth/login', json={
            'username': 'nonexistent',
            'password': 'password123'
        })

        data = response.get_json()

        assert response.status_code == 401
        assert 'error' in data

    def test_login_invalid_password(self, client, test_users):
        """Тест входа с неверным паролем"""
        response = client.post('/api/auth/login', json={
            'username': 'admin',
            'password': 'wrongpassword'
        })

        data = response.get_json()

        assert response.status_code == 401
        assert 'error' in data

    def test_get_current_user(self, client, auth_headers):
        """Тест получения текущего пользователя"""
        response = client.get('/api/auth/me', headers=auth_headers['admin'])

        data = response.get_json()

        assert response.status_code == 200
        assert 'user' in data
        assert data['user']['username'] == 'admin'
        assert 'roles' in data['user']

    def test_get_current_user_without_token(self, client):
        """Тест получения пользователя без токена"""
        response = client.get('/api/auth/me')

        assert response.status_code == 401

    def test_refresh_token(self, client, test_users):
        """Тест обновления токена"""
        # Сначала логинимся
        login_response = client.post('/api/auth/login', json={
            'username': 'admin',
            'password': 'admin123'
        })
        refresh_token = login_response.get_json()['refresh_token']

        # Обновляем токен
        response = client.post('/api/auth/refresh', json={
            'refresh_token': refresh_token
        })

        data = response.get_json()

        assert response.status_code == 200
        assert 'access_token' in data
        assert 'refresh_token' in data

    def test_refresh_invalid_token(self, client):
        """Тест обновления с невалидным токеном"""
        response = client.post('/api/auth/refresh', json={
            'refresh_token': 'invalid_token'
        })

        assert response.status_code == 401

    def test_logout(self, client, auth_headers):
        """Тест выхода из системы"""
        response = client.post('/api/auth/logout', headers=auth_headers['admin'])

        data = response.get_json()

        assert response.status_code == 200
        assert 'message' in data


class TestAuthorization:
    """Тесты авторизации и прав доступа"""

    # Тесты доступа к пользователям

    def test_get_all_users_as_admin(self, client, auth_headers):
        """Тест получения списка пользователей администратором"""
        response = client.get('/api/users/', headers=auth_headers['admin'])

        data = response.get_json()

        assert response.status_code == 200
        assert 'users' in data
        assert len(data['users']) > 0

    def test_get_all_users_as_reader_forbidden(self, client, auth_headers):
        """Тест получения списка пользователей обычным читателем"""
        response = client.get('/api/users/', headers=auth_headers['reader'])

        assert response.status_code == 403

    def test_get_user_by_id_as_admin(self, client, auth_headers, test_users):
        """Тест получения пользователя по ID администратором"""
        response = client.get(f"/api/users/{test_users['editor'].id}",
                            headers=auth_headers['admin'])

        data = response.get_json()

        assert response.status_code == 200
        assert 'user' in data
        assert data['user']['username'] == 'editor'

    def test_update_user_by_admin(self, client, auth_headers, test_users):
        """Тест обновления пользователя администратором"""
        response = client.put(f"/api/users/{test_users['reader'].id}",
                            headers=auth_headers['admin'],
                            json={
                                'full_name': 'Updated Name',
                                'email': 'updated@test.com'
                            })

        data = response.get_json()

        assert response.status_code == 200
        assert 'message' in data

    def test_delete_user_by_admin(self, client, auth_headers, test_users, app):
        """Тест удаления пользователя администратором"""
        user_id = test_users['reader'].id

        response = client.delete(f'/api/users/{user_id}',
                               headers=auth_headers['admin'])

        assert response.status_code in [200, 204]  # Может быть 204 No Content

        # Проверяем, что пользователь помечен как удаленный
        with app.app_context():
            user = User.query.get(user_id)
            assert user is not None  # Soft delete
            assert user.is_active is False

    def test_delete_user_by_reader_forbidden(self, client, auth_headers, test_users):
        """Тест что обычный пользователь не может удалять"""
        response = client.delete(f"/api/users/{test_users['journalist'].id}",
                               headers=auth_headers['reader'])

        assert response.status_code == 403

    # Тесты управления ролями

    def test_add_role_to_user_as_admin(self, client, auth_headers, test_users):
        """Тест добавления роли пользователю администратором"""
        response = client.post(f"/api/users/{test_users['reader'].id}/roles",
                             headers=auth_headers['admin'],
                             json={'role': 'subscriber'})

        data = response.get_json()

        assert response.status_code == 200
        assert 'message' in data

    def test_remove_role_from_user_as_admin(self, client, auth_headers, test_users):
        """Тест удаления роли у пользователя администратором"""
        response = client.delete(f"/api/users/{test_users['subscriber'].id}/roles/subscriber",
                               headers=auth_headers['admin'])

        data = response.get_json()

        assert response.status_code == 200
        assert 'message' in data

    def test_manage_roles_by_editor_forbidden(self, client, auth_headers, test_users):
        """Тест что редактор не может управлять ролями"""
        response = client.post(f"/api/users/{test_users['reader'].id}/roles",
                             headers=auth_headers['editor'],
                             json={'role': 'subscriber'})

        assert response.status_code == 403

    # Тесты управления ролями и разрешениями

    def test_get_all_roles_as_admin(self, client, auth_headers):
        """Тест получения всех ролей администратором"""
        response = client.get('/api/roles/', headers=auth_headers['admin'])

        data = response.get_json()

        assert response.status_code == 200
        assert 'roles' in data
        assert len(data['roles']) > 0

    def test_get_roles_forbidden_for_reader(self, client, auth_headers):
        """Тест что обычный пользователь не может получить список ролей"""
        response = client.get('/api/roles/', headers=auth_headers['reader'])

        assert response.status_code == 403

    def test_create_role_as_admin(self, client, auth_headers):
        """Тест создания новой роли администратором"""
        response = client.post('/api/roles/',
                             headers=auth_headers['admin'],
                             json={
                                 'name': 'custom_role',
                                 'description': 'Custom test role'
                             })

        data = response.get_json()

        assert response.status_code == 201
        assert 'message' in data
        assert 'role' in data
        assert data['role']['name'] == 'custom_role'

    def test_create_duplicate_role(self, client, auth_headers):
        """Тест создания роли с существующим именем"""
        response = client.post('/api/roles/',
                             headers=auth_headers['admin'],
                             json={
                                 'name': 'admin',  # Уже существует
                                 'description': 'Duplicate'
                             })

        data = response.get_json()

        assert response.status_code == 400
        assert 'error' in data

    def test_add_permission_to_role(self, client, auth_headers, app, init_roles):
        """Тест добавления разрешения роли"""
        with app.app_context():
            role_id = init_roles['reader'].id

        response = client.post(f'/api/roles/{role_id}/permissions',
                             headers=auth_headers['admin'],
                             json={
                                 'resource': 'comments',
                                 'action': 'create',
                                 'description': 'Allow comments'
                             })

        data = response.get_json()

        assert response.status_code == 200
        assert 'message' in data
        assert 'role' in data

    def test_remove_permission_from_role(self, client, auth_headers, app, init_roles):
        """Тест удаления разрешения у роли"""
        with app.app_context():
            # Сначала добавляем разрешение
            from app.models.permission import Permission
            perm = Permission(resource='test', action='delete', description='Test')
            role = init_roles['reader']
            role.add_permission(perm)
            perm_id = perm.id
            db.session = db.get SQLAlchemy().__init__.session
            db.session.commit()

        response = client.delete(f'/api/roles/{role.id}/permissions/{perm_id}',
                               headers=auth_headers['admin'])

        data = response.get_json()

        assert response.status_code == 200
        assert 'message' in data


class TestNewsAccessControl:
    """Тесты контроля доступа к новостям"""

    def test_create_news_by_journalist(self, client, auth_headers):
        """Тест создания новости журналистом"""
        response = client.post('/api/news/',
                             headers=auth_headers['journalist'],
                             json={
                                 'title': 'Test News',
                                 'content': 'Test content',
                                 'category': 'technology'
                             })

        data = response.get_json()

        assert response.status_code == 201
        assert 'message' in data
        assert 'news' in data

    def test_create_news_by_reader_forbidden(self, client, auth_headers):
        """Тест что читатель не может создавать новости"""
        response = client.post('/api/news/',
                             headers=auth_headers['reader'],
                             json={
                                 'title': 'Test News',
                                 'content': 'Test content',
                                 'category': 'technology'
                             })

        assert response.status_code == 403

    def test_publish_news_by_editor(self, client, auth_headers, test_news):
        """Тест публикации новости редактором"""
        response = client.post(f'/api/news/{test_news[1].id}/publish',
                             headers=auth_headers['editor'])

        data = response.get_json()

        assert response.status_code == 200
        assert 'message' in data

    def test_publish_news_by_journalist_forbidden(self, client, auth_headers, test_news):
        """Тест что журналист не может публиковать"""
        response = client.post(f'/api/news/{test_news[1].id}/publish',
                             headers=auth_headers['journalist'])

        assert response.status_code == 403

    def test_update_own_news_by_author(self, client, auth_headers, test_news):
        """Тест редактирования своей новости автором"""
        response = client.put(f'/api/news/{test_news[0].id}',
                             headers=auth_headers['journalist'],
                             json={
                                 'title': 'Updated Title',
                                 'content': 'Updated content'
                             })

        data = response.get_json()

        assert response.status_code == 200
        assert 'message' in data

    def test_delete_news_by_admin(self, client, auth_headers, test_news):
        """Тест удаления новости администратором"""
        response = client.delete(f'/api/news/{test_news[0].id}',
                               headers=auth_headers['admin'])

        assert response.status_code in [200, 204]


class TestCommentsAccessControl:
    """Тесты контроля доступа к комментариям"""

    def test_create_comment_by_subscriber(self, client, auth_headers, test_news):
        """Тест создания комментария подписчиком"""
        response = client.post(f'/api/comments/news/{test_news[0].id}',
                             headers=auth_headers['subscriber'],
                             json={
                                 'content': 'Test comment'
                             })

        data = response.get_json()

        assert response.status_code == 201
        assert 'message' in data
        assert 'comment' in data

    def test_create_comment_by_reader_forbidden(self, client, auth_headers, test_news):
        """Тест что читатель без роли не может комментировать"""
        response = client.post(f'/api/comments/news/{test_news[0].id}',
                             headers=auth_headers['reader'],
                             json={
                                 'content': 'Test comment'
                             })

        assert response.status_code == 403

    def test_delete_own_comment(self, client, auth_headers, test_comments):
        """Тест удаления своего комментария"""
        response = client.delete(f'/api/comments/{test_comments[0].id}',
                               headers=auth_headers['subscriber'])

        assert response.status_code == 200

    def test_delete_any_comment_by_moderator(self, client, auth_headers, test_comments):
        """Тест удаления любого комментария модератором"""
        response = client.delete(f'/api/comments/{test_comments[1].id}',
                               headers=auth_headers['moderator'])

        assert response.status_code == 200

    def test_delete_foreign_comment_forbidden(self, client, auth_headers, test_comments):
        """Тест что нельзя удалить чужой комментарий без прав модератора"""
        # reader пытается удалить комментарий subscriber
        response = client.delete(f'/api/comments/{test_comments[0].id}',
                               headers=auth_headers['reader'])

        assert response.status_code == 403

    def test_update_own_comment(self, client, auth_headers, test_comments):
        """Тест редактирования своего комментария"""
        response = client.put(f'/api/comments/{test_comments[0].id}',
                             headers=auth_headers['subscriber'],
                             json={
                                 'content': 'Updated comment'
                             })

        data = response.get_json()

        assert response.status_code == 200
        assert 'message' in data

    def test_update_foreign_comment_forbidden(self, client, auth_headers, test_comments):
        """Тест что нельзя редактировать чужой комментарий"""
        response = client.put(f'/api/comments/{test_comments[0].id}',
                             headers=auth_headers['reader'],
                             json={
                                 'content': 'Trying to edit'
                             })

        assert response.status_code == 403


class TestProtectedEndpoints:
    """Тесты защиты эндпоинтов"""

    def test_news_list_without_auth(self, client):
        """Тест получения списка новостей без авторизации (должно быть доступно)"""
        response = client.get('/api/news/')

        assert response.status_code == 200

    def test_protected_endpoint_without_token(self, client):
        """Тест доступа к защищенному эндпоинту без токена"""
        response = client.post('/api/news/',
                             json={
                                 'title': 'Test',
                                 'content': 'Test'
                             })

        assert response.status_code == 401

    def test_protected_endpoint_with_invalid_token(self, client):
        """Тест доступа с невалидным токеном"""
        response = client.post('/api/news/',
                             headers={
                                 'Authorization': 'Bearer invalid_token'
                             },
                             json={
                                 'title': 'Test',
                                 'content': 'Test'
                             })

        assert response.status_code == 422  # Unprocessable Entity

    def test_admin_endpoint_without_admin_role(self, client, auth_headers):
        """Тест доступа к admin эндпоинту без роли admin"""
        response = client.get('/api/users/', headers=auth_headers['editor'])

        assert response.status_code == 403
