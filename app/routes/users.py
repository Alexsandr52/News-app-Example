from flask import Blueprint, request, jsonify
from app import db
from app.models.user import User
from app.models.role import Role
from app.models.audit_log import AuditLog
from app.utils.jwt_utils import token_required
from app.utils.decorators import admin_required


users_bp = Blueprint('users', __name__)


@users_bp.route('/profile', methods=['GET'])
@token_required
def get_profile(current_user):
    """
    Получить профиль текущего пользователя

    GET /api/profile
    """
    return jsonify({
        'user': current_user.to_dict(include_roles=True)
    }), 200


@users_bp.route('/profile', methods=['PUT'])
@token_required
def update_profile(current_user):
    """
    Обновить профиль текущего пользователя

    PUT /api/profile
    Body: {username?, secondname?, email?}
    """
    data = request.get_json()

    try:
        if 'username' in data:
            current_user.username = data['username']

        if 'secondname' in data:
            current_user.secondname = data['secondname']

        if 'email' in data:
            if User.query.filter(
                User.email == data['email'],
                User.id != current_user.id
            ).first():
                return jsonify({'error': 'Email уже занят'}), 400
            current_user.email = data['email']

        db.session.commit()

        return jsonify({
            'message': 'Профиль обновлен',
            'user': current_user.to_dict(include_roles=True)
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Ошибка при обновлении профиля: {str(e)}'}), 500


@users_bp.route('/profile/password', methods=['PUT'])
@token_required
def change_password(current_user):
    """
    Изменить пароль текущего пользователя

    PUT /api/profile/password
    Body: {current_password, new_password}
    """
    data = request.get_json()

    if 'current_password' not in data or 'new_password' not in data:
        return jsonify({'error': 'Необходимо указать текущий и новый пароли'}), 400

    if not current_user.check_password(data['current_password']):
        return jsonify({'error': 'Неверный текущий пароль'}), 400

    if len(data['new_password']) < 6:
        return jsonify({'error': 'Новый пароль должен быть не менее 6 символов'}), 400

    try:
        current_user.set_password(data['new_password'])
        db.session.commit()

        return jsonify({'message': 'Пароль изменен'}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Ошибка при изменении пароля: {str(e)}'}), 500


@users_bp.route('/', methods=['GET'])
@token_required
@admin_required
def get_users(current_user):
    """
    Получить список пользователей

    GET /api/users/
    Query: page, per_page, search, role
    """
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    search = request.args.get('search', '')
    role_filter = request.args.get('role', '')

    per_page = min(per_page, 100)

    query = User.query

    if search:
        query = query.filter(
            db.or_(
                User.username.ilike(f'%{search}%'),
                User.email.ilike(f'%{search}%'),
                User.short_username.ilike(f'%{search}%')
            )
        )

    if role_filter:
        query = query.join(User.roles).filter(Role.name == role_filter)

    total = query.count()

    users_list = query.order_by(User.created_at.desc()) \
                     .limit(per_page) \
                     .offset((page - 1) * per_page) \
                     .all()

    pages = (total + per_page - 1) // per_page if per_page > 0 else 0

    return jsonify({
        'users': [user.to_dict(include_roles=True) for user in users_list],
        'total': total,
        'page': page,
        'per_page': per_page,
        'pages': pages
    }), 200


@users_bp.route('/<int:user_id>', methods=['GET'])
@token_required
def get_user_by_id(current_user, user_id):
    """
    Получить пользователя по ID

    GET /api/users/<user_id>
    """
    user = User.query.get_or_404(user_id)

    return jsonify({
        'user': user.to_dict(include_roles=True, include_stats=True)
    }), 200


@users_bp.route('/<int:user_id>', methods=['PUT'])
@token_required
@admin_required
def update_user(current_user, user_id):
    """
    Обновить данные пользователя

    PUT /api/users/<user_id>
    Body: {email?, full_name?, is_active?}
    """
    user = User.query.get_or_404(user_id)

    data = request.get_json()

    try:
        if 'email' in data:
            if User.query.filter(User.email == data['email'], User.id != user_id).first():
                return jsonify({'error': 'Email уже занят'}), 400
            user.email = data['email']

        if 'full_name' in data:
            user.full_name = data['full_name']

        if 'username' in data:
            user.username = data['username']

        if 'secondname' in data:
            user.secondname = data['secondname']

        if 'is_active' in data:
            user.is_active = data['is_active']

        db.session.commit()

        AuditLog.log_action(
            user=current_user,
            action='update_user',
            resource_id=user.id,
            details={'updated_fields': list(data.keys())}
        )

        return jsonify({
            'message': 'Пользователь обновлен',
            'user': user.to_dict(include_roles=True)
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Ошибка при обновлении пользователя: {str(e)}'}), 500


@users_bp.route('/<int:user_id>', methods=['DELETE'])
@token_required
@admin_required
def delete_user(current_user, user_id):
    """
    Удалить пользователя (soft delete)

    DELETE /api/users/<user_id>
    """
    if user_id == current_user.id:
        return jsonify({'error': 'Нельзя удалить самого себя'}), 400

    user = User.query.get_or_404(user_id)

    try:
        user.is_active = False
        db.session.commit()

        AuditLog.log_action(
            user=current_user,
            action='delete_user',
            resource_id=user.id,
            details={
                'username': user.short_username,
                'email': user.email
            }
        )

        return jsonify({'message': 'Пользователь удален'}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Ошибка при удалении пользователя: {str(e)}'}), 500


@users_bp.route('/<int:user_id>/roles', methods=['POST'])
@token_required
@admin_required
def add_role_to_user(current_user, user_id):
    """
    Добавить роль пользователю

    POST /api/users/<user_id>/roles
    Body: {role}
    """
    user = User.query.get_or_404(user_id)

    data = request.get_json()

    if 'role' not in data:
        return jsonify({'error': 'Необходимо указать роль'}), 400

    role = Role.query.filter_by(name=data['role']).first()

    if not role:
        return jsonify({'error': 'Роль не найдена'}), 404

    if role in user.roles:
        return jsonify({'error': 'У пользователя уже есть эта роль'}), 400

    try:
        user.roles.append(role)
        db.session.commit()

        AuditLog.log_action(
            user=current_user,
            action='add_role',
            resource_id=user.id,
            details={
                'username': user.short_username,
                'role': role.name
            }
        )

        return jsonify({
            'message': 'Роль добавлена',
            'user': user.to_dict(include_roles=True)
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Ошибка при добавлении роли: {str(e)}'}), 500


@users_bp.route('/<int:user_id>/roles/<role_name>', methods=['DELETE'])
@token_required
@admin_required
def remove_role_from_user(current_user, user_id, role_name):
    """
    Удалить роль у пользователя

    DELETE /api/users/<user_id>/roles/<role_name>
    """
    user = User.query.get_or_404(user_id)

    role = Role.query.filter_by(name=role_name).first()

    if not role:
        return jsonify({'error': 'Роль не найдена'}), 404

    if role not in user.roles:
        return jsonify({'error': 'У пользователя нет этой роли'}), 400

    try:
        user.roles.remove(role)
        db.session.commit()

        AuditLog.log_action(
            user=current_user,
            action='remove_role',
            resource_id=user.id,
            details={
                'username': user.short_username,
                'role': role.name
            }
        )

        return jsonify({
            'message': 'Роль удалена',
            'user': user.to_dict(include_roles=True)
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Ошибка при удалении роли: {str(e)}'}), 500
