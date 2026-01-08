from app import db
from sqlalchemy.orm import relationship
from sqlalchemy import Table, Column, Integer, ForeignKey


role_permissions = Table(
    'role_permissions',
    db.Model.metadata,
    Column('role_id', Integer, ForeignKey('roles.id'), primary_key=True),
    Column('permission_id', Integer, ForeignKey('permissions.id'), primary_key=True)
)

class Role(db.Model):
    """
    Модель роли
    
    Роль определяет набор разрешений (прав) в системе.
    Пользователь может иметь несколько ролей, и если хотя бы одна роль
    имеет нужное разрешение, пользователь может выполнять действие.
    
    Примеры ролей:
    - admin: полный доступ ко всему
    - editor: может создавать и редактировать новости
    - reader: может только читать новости
    
    Атрибуты:
        id: Уникальный идентификатор роли
        name: Название роли (уникальное, например 'admin', 'editor')
        description: Описание роли для документации
        permissions: Список разрешений, связанных с этой ролью
        users: Список пользователей, имеющих эту роль
    """
    
    __tablename__ = 'roles'
    
    id = db.Column(
        db.Integer,
        primary_key=True,
        name='id'
    )
    
    # Название роли (уникальное)
    name = db.Column(
        db.String(50),
        unique=True,
        nullable=False,
        name='name'
    )
    
    # Описание роли
    description = db.Column(
        db.Text,
        name='description'
    )
    
    permissions = relationship(
        'Permission',
        secondary=role_permissions,
        lazy='subquery',
        backref=db.backref('roles', lazy='dynamic')
    )
    
    def __repr__(self):
        return f'<Role {self.name}>'
    
    def has_permission(self, resource, action):
        """
        Проверить, есть ли у роли указанное разрешение
        
        Args:
            resource: Ресурс (например, 'news', 'users', 'comments')
            action: Действие (например, 'create', 'read', 'update', 'delete')
        
        Returns:
            bool: True если у роли есть это разрешение, False в противном случае
        """
        for perm in self.permissions:
            if perm.resource == resource and perm.action == action:
                return True
        return False
    
    def add_permission(self, permission):
        """
        Добавить разрешение роли
        
        Args:
            permission: Объект Permission для добавления
        """
        if permission not in self.permissions:
            self.permissions.append(permission)
    
    def remove_permission(self, permission):
        """
        Удалить разрешение у роли
        
        Args:
            permission: Объект Permission для удаления
        """
        if permission in self.permissions:
            self.permissions.remove(permission)
    
    def to_dict(self, include_permissions=False):
        """
        Преобразовать роль в словарь (для JSON сериализации)
        
        Args:
            include_permissions: Включать ли список разрешений в ответ
        
        Returns:
            dict: Словарь с данными роли
        """
        data = {
            'id': self.id,
            'name': self.name,
            'description': self.description
        }
        
        if include_permissions:
            data['permissions'] = [
                f'{perm.resource}:{perm.action}' 
                for perm in self.permissions
            ]
        
        return data


class Permission(db.Model):
    """
    Модель разрешения (Permission)
    
    Разрешение определяет конкретное действие над конкретным ресурсом.
    Это строительный блок для системы контроля доступа.
    
    Примеры разрешений:
    - resource='news', action='create': право создавать новости
    - resource='news', action='read': право читать новости
    - resource='users', action='delete': право удалять пользователей
    
    Атрибуты:
        id: Уникальный идентификатор разрешения
        resource: Ресурс (сущность, над которой выполняется действие)
        action: Действие (операция, которую можно выполнить)
        description: Описание разрешения для документации
        roles: Список ролей, которые имеют это разрешение
    """
    
    __tablename__ = 'permissions'
    
    id = db.Column(
        db.Integer,
        primary_key=True,
        name='id'
    )
    
    # Ресурс ('news', 'users', 'comments', 'roles')
    resource = db.Column(
        db.String(50),
        nullable=False,
        name='resource'
    )
    
    # Действие ('create', 'read', 'update', 'delete', 'publish')
    action = db.Column(
        db.String(50),
        nullable=False,
        name='action'
    )
    
    # Описание разрешения
    description = db.Column(
        db.Text,
        name='description'
    )
    
    
    def __repr__(self):
        return f'<Permission {self.resource}:{self.action}>'
    
    def to_dict(self):
        """
        Преобразовать разрешение в словарь (для JSON сериализации)
        
        Returns:
            dict: Словарь с данными разрешения
        """
        return {
            'id': self.id,
            'resource': self.resource,
            'action': self.action,
            'description': self.description,
            'full_name': f'{self.resource}:{self.action}'
        }
    
    @staticmethod
    def get_or_create(resource, action, description=None):
        """
        Получить существующее разрешение или создать новое
        
        Это вспомогательный метод для упрощения работы с разрешениями.
        Если разрешение с указанными ресурсом и действием уже существует,
        оно возвращается. Иначе создается новое разрешение.
        
        Args:
            resource: Ресурс (например, 'news')
            action: Действие (например, 'create')
            description: Описание разрешения (только для новых разрешений)
        
        Returns:
            Permission: Объект разрешения
        """
        permission = Permission.query.filter_by(
            resource=resource,
            action=action
        ).first()
        
        if not permission:
            permission = Permission(
                resource=resource,
                action=action,
                description=description
            )
            db.session.add(permission)
            db.session.commit()
        
        return permission
