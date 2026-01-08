from functools import wraps
from flask import jsonify
from app.utils.jwt_utils import token_required


def role_required(*required_roles):
    """
    Декоратор для проверки наличия у пользователя определенной роли
    
    Пользователь должен иметь хотя бы одну из указанных ролей.
    Если у пользователя нет нужной роли, возвращается ошибка 403.
    
    Использование:
        # Требуется роль admin
        @app.route('/admin/users')
        @token_required
        @role_required('admin')
        def admin_panel(current_user):
            return jsonify({'message': 'Добро пожаловать, админ!'})
        
        # Требуется роль admin ИЛИ moderator
        @app.route('/moderate/content')
        @token_required
        @role_required('admin', 'moderator')
        def moderate_content(current_user):
            return jsonify({'message': 'Панель модерации'})
    
    Args:
        *required_roles: Одна или несколько ролей, которые требуются
    
    Returns:
        Декорированная функция или JSON ответ с ошибкой 403
    """
    def decorator(f):
        @wraps(f)
        def decorated(current_user, *args, **kwargs):

            if not any(current_user.has_role(role) for role in required_roles):
                return jsonify({
                    'error': f'Требуется одна из ролей: {", ".join(required_roles)}'
                }), 403
            
            return f(current_user, *args, **kwargs)
        
        return decorated
    
    return decorator


def permission_required(resource, action):
    """
    Декоратор для проверки наличия у пользователя определенного разрешения
    
    Разрешение проверяется через роли пользователя.
    Если хотя бы одна роль имеет нужное разрешение, доступ разрешается.
    
    Использование:
        # Требуется разрешение news:create (создание новостей)
        @app.route('/api/news', methods=['POST'])
        @token_required
        @permission_required('news', 'create')
        def create_news(current_user):
            return jsonify({'message': 'Новость создана'})
        
        # Требуется разрешение users:delete (удаление пользователей)
        @app.route('/api/users/<int:user_id>', methods=['DELETE'])
        @token_required
        @permission_required('users', 'delete')
        def delete_user(current_user, user_id):
            return jsonify({'message': 'Пользователь удален'})
    
    Args:
        resource: Ресурс (например, 'news', 'users', 'comments')
        action: Действие (например, 'create', 'read', 'update', 'delete')
    
    Returns:
        Декорированная функция или JSON ответ с ошибкой 403
    """
    def decorator(f):
        @wraps(f)
        def decorated(current_user, *args, **kwargs):
            # Проверяем, есть ли у пользователя нужное разрешение
            if not current_user.has_permission(resource, action):
                return jsonify({
                    'error': f'Недостаточно прав для выполнения действия: {resource}:{action}'
                }), 403
            
            # Разрешение есть, вызываем оригинальную функцию
            return f(current_user, *args, **kwargs)
        
        return decorated
    
    return decorator


def admin_required(f):
    """
    Декоратор для проверки, является ли пользователь администратором
    
    Это сокращение для @role_required('admin').
    
    Использование:
        @app.route('/admin/settings')
        @token_required
        @admin_required
        def admin_settings(current_user):
            return jsonify({'message': 'Настройки админки'})
    
    Args:
        f: Декорируемая функция
    
    Returns:
        Декорированная функция или JSON ответ с ошибкой 403
    """
    @wraps(f)
    def decorated(current_user, *args, **kwargs):
        if not current_user.has_role('admin'):
            return jsonify({'error': 'Требуется роль администратора'}), 403
        
        return f(current_user, *args, **kwargs)
    
    return decorated
