import jwt
from datetime import datetime, timedelta
from functools import wraps
from flask import request, jsonify, current_app
from app.models.user import User


def generate_tokens(user):
    """
    Сгенерировать access и refresh токены для пользователя
    
    Access токен:
    - Используется для доступа к защищенным ресурсам
    - Короткое время жизни (30 минут)
    - Содержит ID пользователя и список ролей
    
    Refresh токен:
    - Используется для получения нового access токена
    - Долгое время жизни (7 дней)
    - Хранится в базе данных для возможности отзыва
    
    Args:
        user: Объект пользователя User
    
    Returns:
        tuple: (access_token, refresh_token)
    
    Пример использования:
        >>> user = User.query.get(1)
        >>> access_token, refresh_token = generate_tokens(user)
        >>> print(access_token)  # eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
    """
    
    # Payload (данные, которые кодируем в токен)
    access_payload = {
        'user_id': user.id,
        'roles': [role.name for role in user.roles],
        'username': user.short_username,
        'iat': datetime.utcnow(),
        'type': 'access'
    }
    
    # Добавляем время истечения (exp) если указано в конфиге
    if current_app.config.get('JWT_ACCESS_TOKEN_EXPIRES'):
        access_payload['exp'] = datetime.utcnow() + current_app.config['JWT_ACCESS_TOKEN_EXPIRES']
    
    access_token = jwt.encode(
        access_payload,
        current_app.config['JWT_SECRET_KEY'],
        algorithm=current_app.config.get('JWT_ALGORITHM', 'HS256')
    )
    
    refresh_payload = {
        'user_id': user.id,
        'iat': datetime.utcnow(),
        'type': 'refresh'
    }
    
    # Добавляем время истечения
    if current_app.config.get('JWT_REFRESH_TOKEN_EXPIRES'):
        refresh_payload['exp'] = datetime.utcnow() + current_app.config['JWT_REFRESH_TOKEN_EXPIRES']
    
    refresh_token = jwt.encode(
        refresh_payload,
        current_app.config['JWT_SECRET_KEY'],
        algorithm=current_app.config.get('JWT_ALGORITHM', 'HS256')
    )
    
    return access_token, refresh_token


def decode_token(token):
    """
    Декодировать и валидировать JWT токен
    
    Эта функция:
    1. Проверяет подпись токена (используя SECRET_KEY)
    2. Проверяет срок действия токена (exp)
    3. Возвращает payload если токен валиден
    
    Args:
        token: JWT токен (строка)
    
    Returns:
        dict: Payload токена с данными пользователя
        None: Если токен невалиден или просрочен
    
    Пример использования:
        >>> payload = decode_token(token)
        >>> if payload:
        ...     print(f"User ID: {payload['user_id']}")
        ...     print(f"Roles: {payload['roles']}")
    """
    try:
        payload = jwt.decode(
            token,
            current_app.config['JWT_SECRET_KEY'],
            algorithms=[current_app.config.get('JWT_ALGORITHM', 'HS256')]
        )
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


def token_required(f):
    """
    Декоратор для защиты endpoints, требующих аутентификации
    
    Проверяет наличие и валидность JWT токена в заголовке Authorization.
    Если токен невалиден или отсутствует, возвращает 401 ошибку.
    
    Использование:
        @app.route('/api/protected')
        @token_required
        def protected_endpoint(current_user):
            return jsonify({'message': f'Hello {current_user.username}!'})
    
    Заголовок должен быть в формате:
        Authorization: Bearer <token>
    
    Args:
        f: Декорируемая функция
    
    Returns:
        Обернутая функция или JSON ответ с ошибкой
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        
        if not auth_header:
            return jsonify({'error': 'Токен отсутствует'}), 401
        try:
            token = auth_header.split(' ')[1]
        except IndexError:
            return jsonify({'error': 'Неверный формат токена'}), 401
        
        # Декодируем токен и получаем payload
        payload = decode_token(token)
        
        if not payload:
            return jsonify({'error': 'Невалидный или просроченный токен'}), 401
        
        # Проверяем тип токена (должен быть access)
        if payload.get('type') != 'access':
            return jsonify({'error': 'Неверный тип токена'}), 401
        
        # Получаем ID пользователя из payload
        user_id = payload.get('user_id')
        
        # Ищем пользователя в базе данных
        current_user = User.query.get(user_id)
        
        if not current_user:
            return jsonify({'error': 'Пользователь не найден'}), 401
        
        # Проверяем, активен ли пользователь
        if not current_user.is_active:
            return jsonify({'error': 'Пользователь деактивирован'}), 401
        
        # Передаем пользователя в декорируемую функцию
        return f(current_user, *args, **kwargs)
    
    return decorated


def optional_token(f):
    """
    Декоратор для endpoints, где токен опционален
    
    Если токен предоставлен и валиден - передает пользователя.
    Если токен не предоставлен - передает None.
    
    Использование:
        @app.route('/api/news')
        @optional_token
        def get_news(current_user):
            if current_user:
                return jsonify({'message': 'Показываем персональные новости'})
            else:
                return jsonify({'message': 'Показываем общие новости'})
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        
        if not auth_header:
            # Токен не предоставлен, передаем None
            return f(None, *args, **kwargs)
        
        try:
            token = auth_header.split(' ')[1]
            payload = decode_token(token)
            
            if payload and payload.get('type') == 'access':
                user_id = payload.get('user_id')
                current_user = User.query.get(user_id)
                
                if current_user and current_user.is_active:
                    # Токен валиден, передаем пользователя
                    return f(current_user, *args, **kwargs)
        except:
            pass
        
        return f(None, *args, **kwargs)
    
    return decorated
