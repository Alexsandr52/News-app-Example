from datetime import datetime
from app import db
from sqlalchemy.orm import relationship


class AuditLog(db.Model):
    """
    Модель записи аудита
    
    Каждое важное действие в системе должно быть залогировано.
    Это позволяет:
    - Отслеживать кто что делал
    - Расследовать инциденты безопасности
    - Анализировать активность пользователей
    
    Атрибуты:
        id: Уникальный идентификатор записи
        user_id: ID пользователя, совершившего действие
        action: Выполненное действие (например, 'create_news', 'delete_user')
        resource_id: ID затронутого ресурса (опционально)
        details: Дополнительная информация в формате JSON (опционально)
        timestamp: Время совершения действия
        user: Объект пользователя (relationship)
    """
    
    __tablename__ = 'audit_logs'
    
    id = db.Column(
        db.Integer, 
        primary_key=True, 
        name='id')
    
    # Внешний ключ на пользователя
    user_id = db.Column(
        db.Integer,
        db.ForeignKey('users.id'),
        nullable=False,
        name='user_id'
    )
    
    # Выполненное действие
    # Примеры: 'create_news', 'delete_user', 'update_role', 'login', 'logout'
    action = db.Column(
        db.String(100),
        nullable=False,
        name='action'
    )
    
    # ID затронутого ресурса
    resource_id = db.Column(
        db.Integer,
        name='resource_id'
    )
    
    # Дополнительная информация в формате JSON
    details = db.Column(
        db.JSON,
        name='details'
    )
    
    # Время совершения действия
    timestamp = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.now,
        name='timestamp'
    )
    
    
    user = relationship('User')
    
    def __repr__(self):
        return f'<AuditLog {self.action} by User {self.user_id}>'
    
    def to_dict(self, include_user=False):
        """
        Преобразовать запись аудита в словарь (для JSON сериализации)
        
        Args:
            include_user: Включать ли информацию о пользователе
        
        Returns:
            dict: Словарь с данными записи
        """
        data = {
            'id': self.id,
            'action': self.action,
            'resource_id': self.resource_id,
            'details': self.details,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }
        
        if include_user and self.user:
            data['user'] = {
                'id': self.user.id,
                'username': self.user.short_username,
                'full_name': self.user.get_full_name()
            }
        
        return data
    
    @staticmethod
    def log_action(user, action, resource_id=None, details=None):
        """
        Создать запись в логе аудита
        
        Это статический метод-помощник для упрощения логирования.
        Просто вызываем AuditLog.log_action(...) и запись создается.
        
        Args:
            user: Объект пользователя, совершившего действие
            action: Описание действия (например, 'create_news')
            resource_id: ID затронутого ресурса (опционально)
            details: Дополнительные данные (словарь, будет преобразован в JSON)
        
        Returns:
            AuditLog: Созданная запись аудита
        """
        log_entry = AuditLog(
            user_id=user.id,
            action=action,
            resource_id=resource_id,
            details=details
        )
        
        db.session.add(log_entry)
        db.session.commit()
        
        return log_entry
