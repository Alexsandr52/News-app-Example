from flask import Blueprint, request, jsonify
from app import db
from app.models.user import User
from app.models.audit_log import AuditLog
from app.utils.jwt_utils import generate_tokens, decode_token, token_required


auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['POST'])
def register():
    """
    Регистрация нового пользователя

    POST /api/auth/register
    Body: {short_username, username, secondname, email, password}
    """
    data = request.get_json()

    required_fields = ['short_username', 'username', 'secondname', 'email', 'password']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'Отсутствует обязательное поле: {field}'}), 400

    if User.query.filter_by(short_username=data['short_username']).first():
        return jsonify({'error': 'Пользователь с таким логином уже существует'}), 400

    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Пользователь с таким email уже существует'}), 400

    try:
        user = User(
            short_username=data['short_username'],
            username=data['username'],
            secondname=data['secondname'],
            email=data['email']
        )
        user.set_password(data['password'])
        db.session.add(user)
        db.session.commit()

        from app.models.role import Role
        reader_role = Role.query.filter_by(name='reader').first()
        if reader_role:
            user.roles.append(reader_role)
            db.session.commit()

        AuditLog.log_action(
            user=user,
            action='user_registered',
            details={'email': user.email, 'username': user.short_username}
        )

        return jsonify({
            'message': 'Пользователь успешно зарегистрирован',
            'user': user.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Ошибка при регистрации: {str(e)}'}), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    """
    Вход в систему

    POST /api/auth/login
    Body: {username, password}
    """
    data = request.get_json()

    if not data or 'username' not in data or 'password' not in data:
        return jsonify({'error': 'Необходимо указать логин и пароль'}), 400

    username = data['username']
    password = data['password']

    user = User.query.filter(
        (User.short_username == username) | (User.email == username)
    ).first()

    if not user or not user.check_password(password):
        return jsonify({'error': 'Неверный логин или пароль'}), 401

    if not user.is_active:
        return jsonify({'error': 'Пользователь деактивирован'}), 403

    access_token, refresh_token = generate_tokens(user)

    AuditLog.log_action(
        user=user,
        action='login',
        details={'ip': request.remote_addr}
    )

    return jsonify({
        'message': 'Успешный вход',
        'access_token': access_token,
        'refresh_token': refresh_token,
        'user': user.to_dict(include_roles=True)
    }), 200


@auth_bp.route('/refresh', methods=['POST'])
def refresh():
    """
    Обновление access токена

    POST /api/auth/refresh
    Body: {refresh_token}
    """
    data = request.get_json()

    if not data or 'refresh_token' not in data:
        return jsonify({'error': 'Необходимо указать refresh_token'}), 400

    refresh_token = data['refresh_token']
    payload = decode_token(refresh_token)

    if not payload or payload.get('type') != 'refresh':
        return jsonify({'error': 'Невалидный refresh токен'}), 401

    user_id = payload.get('user_id')
    user = User.query.get(user_id)

    if not user or not user.is_active:
        return jsonify({'error': 'Пользователь не найден или деактивирован'}), 401

    new_access_token, new_refresh_token = generate_tokens(user)

    return jsonify({
        'access_token': new_access_token,
        'refresh_token': new_refresh_token
    }), 200


@auth_bp.route('/me', methods=['GET'])
@token_required
def get_current_user(current_user):
    """
    Получить информацию о текущем пользователе

    GET /api/auth/me
    Headers: Authorization: Bearer <token>
    """
    return jsonify({
        'user': current_user.to_dict(include_roles=True)
    }), 200


@auth_bp.route('/logout', methods=['POST'])
@token_required
def logout(current_user):
    """
    Выход из системы

    POST /api/auth/logout
    Headers: Authorization: Bearer <token>
    """
    AuditLog.log_action(
        user=current_user,
        action='logout',
        details={'ip': request.remote_addr}
    )

    return jsonify({'message': 'Успешный выход'}), 200
