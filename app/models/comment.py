from datetime import datetime
from app import db
from sqlalchemy.orm import relationship


class Comment(db.Model):
    """
    Модель комментария
    
    Атрибуты:
        id: Уникальный идентификатор комментария
        news_id: ID новости, к которой оставлен комментарий
        author_id: ID автора комментария
        content: Текст комментария
        is_deleted: Флаг удаления (True = удален, False = активен)
        created_at: Дата создания
        news: Объект новости (relationship)
        author: Объект пользователя-автора (relationship)
    """

    __tablename__ = 'comments'
    
    id = db.Column(
        db.Integer,
        primary_key=True,
        name='id'
    )
    
    # Внешний ключ на новость
    news_id = db.Column(
        db.Integer,
        db.ForeignKey('news.id'),
        nullable=False,
        name='news_id'
    )
    
    # Внешний ключ на автора
    author_id = db.Column(
        db.Integer,
        db.ForeignKey('users.id'),
        nullable=False,
        name='author_id'
    )
    
    # Текст комментария
    content = db.Column(
        db.Text,
        nullable=False,
        name='content'
    )
    
    # Флаг удаления (комментарий остается в БД)
    is_deleted = db.Column(
        db.Boolean,
        default=False,
        name='is_deleted'
    )
    
    # Дата создания
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.now,
        name='created_at'
    )
    
    # Многие-к-одному: многие комментарии к одной новости
    author = relationship('User')
    
    def __repr__(self):
        return f'<Comment by {self.author.short_username} on News {self.news_id}>'
    
    def soft_delete(self):
    # Мягкое удаление комментария
        self.is_deleted = True
    
    def restore(self):
    # Восстановить удаленный комментарий
        self.is_deleted = False
    
    def to_dict(self, include_author=True, include_news=True):
        """
        Преобразовать комментарий в словарь (для JSON сериализации)
        
        Args:
            include_author: Включать ли информацию об авторе
            include_news: Включать ли информацию о новости
        
        Returns:
            dict: Словарь с данными комментария
        """
        data = {
            'id': self.id,
            'content': self.content if not self.is_deleted else '[Комментарий удален]',
            'is_deleted': self.is_deleted,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
        
        if include_author and self.author:
            data['author'] = {
                'id': self.author.id,
                'username': self.author.username,
                'short_username': self.author.short_username
            }
        
        if include_news and self.news:
            data['news'] = {
                'id': self.news.id,
                'title': self.news.title
            }
        
        return data
