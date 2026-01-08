
from app.models.user import User
from app.models.role import Role, Permission
from app.models.news import News
from app.models.comment import Comment
from app.models.audit_log import AuditLog

# Экспорт всех моделей для удобного импорта
__all__ = [
    'User',
    'Role',
    'Permission',
    'News',
    'Comment',
    'AuditLog'
]
