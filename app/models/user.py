from datetime import datetime
from app import db, bcrypt
from sqlalchemy.orm import relationship
from sqlalchemy import Table, Column, Integer, ForeignKey

user_roles = Table(
    'user_roles',
    db.Model.metadata,
    Column('user_id', Integer, ForeignKey('users.id'), primary_key=True),
    Column('role_id', Integer, ForeignKey('roles.id'), primary_key=True)
)


class User(db.Model):
    """
    Модель пользователя
    
    Атрибуты:
        id: Уникальный идентификатор пользователя
        short_username: Короткое уникальное имя пользователя (логин)
        username: Имя пользователя
        secondname: Фамилия пользователя
        email: Email адрес (уникальный)
        password_hash: Хеш пароля (НЕ храним пароль в открытом виде!)
        is_active: Флаг активности (True - пользователь активен, False - заблокирован)
        created_at: Время создания аккаунта
        roles: Список ролей пользователя (отношение многие-ко-многим)
        news: Новости, созданные пользователем
        comments: Комментарии, оставленные пользователем
        audit_logs: Записи аудита, связанные с пользователем
    """

    __tablename__ = 'users'
    
    id = db.Column(
        db.Integer,
        primary_key=True,
        name='id'
    )
    
    # Короткое уникальное имя пользователя (логин)
    short_username = db.Column(
        db.String(50),
        unique=True,
        nullable=False,
        name='short_username'
    )
    
    # Имя пользователя
    username = db.Column(
        db.String(50),
        nullable=False,
        name='username'
    )
    
    # Фамилия пользователя
    secondname = db.Column(
        db.String(50),
        nullable=False,
        name='secondname'
    )
    
    # Email адрес (уникальный)
    email = db.Column(
        db.String(100),
        unique=True,
        nullable=False,
        name='email'
    )
    
    # Хеш пароля
    password_hash = db.Column(
        db.Text,
        nullable=False,
        name='password_hash'
    )
    
    # Флаг активности
    is_active = db.Column(
        db.Boolean,
        nullable=False,
        default=True,
        name='is_active'
    )
    
    # Время создания аккаунта
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.now,
        name='created_at'
    )
    
    roles = relationship(
        'Role',
        secondary=user_roles,
        lazy='subquery',
        backref=db.backref('users', lazy='dynamic')
    )
    
    news = relationship(
        'News',
        back_populates='author',
        lazy='dynamic'
    )
    
    comments = relationship(
        'Comment',
        back_populates='author',
        lazy='dynamic'
    )
    
    audit_logs = relationship(
        'AuditLog',
        backref='user_audit',
        lazy='dynamic'
    )
    
    def __repr__(self):
        return f'<User {self.short_username}>'
    
    def set_password(self, password):
        """
        Установить пароль пользователя
        
        Args:
            password: Пароль в открытом виде
        """
        # generate_password_hash создает хеш пароля с солью
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
    
    def check_password(self, password):
        """
        Проверить пароль
        
        Сравнивает введенный пароль с сохраненным хешем.
        Bcrypt автоматически извлекает соль из хеша и использует её для проверки.
        
        Args:
            password: Пароль в открытом виде для проверки
        
        Returns:
            bool: True если пароль правильный, False в противном случае
        """
        return bcrypt.check_password_hash(self.password_hash, password)
    
    def has_role(self, role_name):
        """
        Проверить, есть ли у пользователя указанная роль
        
        Args:
            role_name: Название роли ('admin', 'editor')
        
        Returns:
            bool: True если у пользователя есть эта роль, False в противном случае
        """

        return any(role.name == role_name for role in self.roles)
    
    def has_permission(self, resource, action):
        """
        Проверить, есть ли у пользователя разрешение на действие
        
        Разрешения проверяются через роли пользователя.
        У пользователя может быть несколько ролей, и если хотя бы одна
        из ролей имеет нужное разрешение, возвращаем True.
        
        Args:
            resource: Ресурс (например, 'news', 'users', 'comments')
            action: Действие (например, 'create', 'read', 'update', 'delete')
        
        Returns:
            bool: True если у пользователя есть разрешение, False в противном случае

        """

        for role in self.roles:
            if role.has_permission(resource, action):
                return True
        return False
    
    def get_full_name(self):
        """
        Получить полное имя пользователя
        
        Returns:
            str: Полное имя (имя + фамилия)
        """
        return f'{self.username} {self.secondname}'
    
    def to_dict(self, include_roles=True):
        """
        Преобразовать пользователя в словарь (для JSON сериализации)
        
        Это полезно при отправке данных пользователю через API.
        Мы не включаем чувствительные данные вроде хеша пароля!
        
        Args:
            include_roles: Включать ли список ролей в ответ
        
        Returns:
            dict: Словарь с данными пользователя
        
        """
        data = {
            'id': self.id,
            'short_username': self.short_username,
            'username': self.username,
            'secondname': self.secondname,
            'email': self.email,
            'full_name': self.get_full_name(),
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
        
        if include_roles:
            data['roles'] = [role.name for role in self.roles]
        
        return data
