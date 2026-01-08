from flask import Blueprint, request, jsonify
from app import db
from app.models.role import Role, Permission
from app.models.audit_log import AuditLog
from app.utils.jwt_utils import token_required
from app.utils.decorators import admin_required


roles_bp = Blueprint('roles', __name__)

@roles_bp.route('/', methods=['GET'])
@token_required
@admin_required
def get_roles(current_user):
    """
    Получить список всех ролей

    GET /api/roles/
    Query: include_permissions
    """
    include_permissions = request.args.get('include_permissions', 'false').lower() == 'true'

    roles = Role.query.all()

    return jsonify({
        'roles': [role.to_dict(include_permissions=include_permissions) for role in roles]
    }), 200


@roles_bp.route('/<int:role_id>', methods=['GET'])
@token_required
@admin_required
def get_role_by_id(current_user, role_id):
    """
    Получить информацию о роли по ID

    GET /api/roles/<role_id>
    """
    role = Role.query.get_or_404(role_id)

    return jsonify({
        'role': role.to_dict(include_permissions=True)
    }), 200


@roles_bp.route('/', methods=['POST'])
@token_required
@admin_required
def create_role(current_user):
    """
    Создать новую роль

    POST /api/roles/
    Body: {name, description?}
    """
    data = request.get_json()

    if 'name' not in data:
        return jsonify({'error': 'Необходимо указать название роли'}), 400

    if Role.query.filter_by(name=data['name']).first():
        return jsonify({'error': 'Роль с таким названием уже существует'}), 400

    try:
        role = Role(
            name=data['name'],
            description=data.get('description')
        )

        db.session.add(role)
        db.session.commit()

        AuditLog.log_action(
            user=current_user,
            action='create_role',
            resource_id=role.id,
            details={'name': role.name}
        )

        return jsonify({
            'message': 'Роль создана',
            'role': role.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Ошибка при создании роли: {str(e)}'}), 500


@roles_bp.route('/<int:role_id>/permissions', methods=['POST'])
@token_required
@admin_required
def add_permission_to_role(current_user, role_id):
    """
    Добавить разрешение роли

    POST /api/roles/<role_id>/permissions
    Body: {resource, action, description?}
    """
    role = Role.query.get_or_404(role_id)
    data = request.get_json()

    if 'resource' not in data or 'action' not in data:
        return jsonify({'error': 'Необходимо указать resource и action'}), 400

    try:
        permission = Permission.get_or_create(
            resource=data['resource'],
            action=data['action'],
            description=data.get('description')
        )

        role.add_permission(permission)
        db.session.commit()

        AuditLog.log_action(
            user=current_user,
            action='add_permission',
            resource_id=role.id,
            details={
                'role': role.name,
                'permission': f"{data['resource']}:{data['action']}"
            }
        )

        return jsonify({
            'message': 'Разрешение добавлено к роли',
            'role': role.to_dict(include_permissions=True)
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Ошибка: {str(e)}'}), 500


@roles_bp.route('/<int:role_id>/permissions/<int:permission_id>', methods=['DELETE'])
@token_required
@admin_required
def remove_permission_from_role(current_user, role_id, permission_id):
    """
    Удалить разрешение у роли

    DELETE /api/roles/<role_id>/permissions/<permission_id>
    """
    role = Role.query.get_or_404(role_id)
    permission = Permission.query.get_or_404(permission_id)

    try:
        role.remove_permission(permission)
        db.session.commit()

        AuditLog.log_action(
            user=current_user,
            action='remove_permission',
            resource_id=role.id,
            details={
                'role': role.name,
                'permission': f'{permission.resource}:{permission.action}'
            }
        )

        return jsonify({
            'message': 'Разрешение удалено',
            'role': role.to_dict(include_permissions=True)
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Ошибка: {str(e)}'}), 500


@roles_bp.route('/permissions', methods=['GET'])
@token_required
@admin_required
def get_all_permissions(current_user):
    """
    Получить список всех разрешений в системе

    GET /api/roles/permissions
    """
    permissions = Permission.query.all()

    return jsonify({
        'permissions': [perm.to_dict() for perm in permissions]
    }), 200
