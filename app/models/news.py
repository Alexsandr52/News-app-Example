from datetime import datetime
from app import db
from sqlalchemy.orm import relationship


class News(db.Model):
    """
    Модель новости
    
    Атрибуты:
        id: Уникальный идентификатор новости
        title: Заголовок новости
        content: Содержание новости (текст)
        status: Статус новости (draft, published, archived)
        author_id: ID автора новости (внешний ключ на users)
        category: Категория новости
        published_at: Дата публикации (None если не опубликована)
        created_at: Дата создания
        updated_at: Дата последнего обновления
        author: Объект пользователя-автора (relationship)
        comments: Список комментариев к новости
    """
    
    __tablename__ = 'news'
    
    # Первичный ключ
    id = db.Column(
        db.Integer,
        primary_key=True,
        name='id'
    )
    
    # Заголовок новости
    title = db.Column(
        db.String(255),
        nullable=False,
        name='title'
    )
    
    # Содержание новости
    content = db.Column(
        db.Text,
        nullable=False,
        name='content'
    )
    
    # Статус новости
    # Значения:
    # - 'draft': черновик (не опубликована)
    # - 'published': опубликована
    # - 'archived': в архиве
    status = db.Column(
        db.String(20),
        nullable=False,
        default='draft',
        name='status'
    )
    
    # Внешний ключ на автора новости
    author_id = db.Column(
        db.Integer,
        db.ForeignKey('users.id'),
        nullable=False,
        name='author_id'
    )
    
    # Категория новости
    category = db.Column(
        db.String(50),
        nullable=False,
        name='category'
    )
    
    # Дата публикации
    published_at = db.Column(
        db.DateTime,
        name='published_at'
    )
    
    # Дата создания
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.now,
        name='created_at'
    )
    
    # Дата последнего обновления
    updated_at = db.Column(
        db.DateTime,
        name='updated_at',
        default=datetime.now,
        onupdate=datetime.now
    )
    
    author = relationship(
        'User'
    )
    
    comments = relationship(
        'Comment',
        backref='news',
        lazy='dynamic',
        cascade='all, delete-orphan'
    )
    
    def __repr__(self):
        return f'<News {self.title}>'
    
    def can_edit(self, user):
        """
        Проверить, может ли пользователь редактировать эту новость
        
        Правила редактирования:
        1. Админ может редактировать любую новость
        2. Автор может редактировать свою новость только в течение 24 часов после публикации
        3. Главный редактор может редактировать любую новость
        
        Args:
            user: Объект пользователя, который пытается редактировать
        
        Returns:
            bool: True если пользователь может редактировать, False в противном случае
        """
        if user.has_role('admin'):
            return True
        
        # Главный редактор может редактировать любые новости
        if user.has_role('chief_editor'):
            return True
        
        # Проверяем, является ли пользователь автором
        if self.author_id != user.id:
            return False
        
        # Автор может редактировать только в течение 24 часов после публикации
        if self.published_at:
            time_diff = datetime.now() - self.published_at
            if time_diff.total_seconds() > 86400:
                return False
        
        return True
    
    def can_delete(self, user):
        """
        Проверить, может ли пользователь удалить эту новость
        
        Правила удаления:
        1. Админ может удалить любую новость
        2. Автор может удалить только свою новость
        3. Модератор может удалить любую новость
        
        Args:
            user: Объект пользователя, который пытается удалить
        
        Returns:
            bool: True если пользователь может удалить, False в противном случае
        """

        if user.has_role('admin'):
            return True
        
        # Модератор может удалять любые новости
        if user.has_role('moderator'):
            return True
        
        # Только автор может удалять свои новости
        if self.author_id != user.id:
            return False
        
        return True
    
    def publish(self):
        """
        Опубликовать новость
        
        Изменяет статус на 'published' и устанавливает дату публикации
        """
        self.status = 'published'
        self.published_at = datetime.now()
    
    def archive(self):
        """
        Отправить новость в архив
        
        Изменяет статус на 'archived'
        """
        self.status = 'archived'
    
    def is_published(self):
        """
        Проверить, опубликована ли новость
        
        Returns:
            bool: True если статус 'published', False в противном случае
        """
        return self.status == 'published'
    
    def is_draft(self):
        """
        Проверить, является ли новость черновиком
        
        Returns:
            bool: True если статус 'draft', False в противном случае
        """
        return self.status == 'draft'
    
    def to_dict(self, include_author=True, include_comments_count=True):
        """
        Преобразовать новость в словарь (для JSON сериализации)
        
        Args:
            include_author: Включать ли информацию об авторе
            include_comments_count: Включать ли количество комментариев
        
        Returns:
            dict: Словарь с данными новости
        """
        data = {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'status': self.status,
            'category': self.category,
            'author_id': self.author_id,
            'published_at': self.published_at.isoformat() if self.published_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_author and self.author:
            data['author'] = {
                'id': self.author.id,
                'username': self.author.username,
                'short_username': self.author.short_username,
                'full_name': self.author.get_full_name()
            }
    
        if include_comments_count:
            data['comments_count'] = self.comments.count()
        
        return data
    
    @staticmethod
    def get_published_news(category=None, limit=None, offset=0):
        """
        Получить список опубликованных новостей с фильтрацией и пагинацией
        
        Args:
            category: Фильтр по категории (None = все категории)
            limit: Максимальное количество новостей (None = без ограничения)
            offset: Смещение для пагинации (по умолчанию 0)
        
        Returns:
            list: Список опубликованных новостей
        """

        query = News.query.filter_by(status='published')
        
        if category:
            query = query.filter_by(category=category)
        
        query = query.order_by(News.published_at.desc())
        
        if limit:
            query = query.limit(limit).offset(offset)
        
        return query.all()
    
    @staticmethod
    def search_news(search_term, category=None):
        """
        Поиск новостей по заголовку и содержанию
        
        Args:
            search_term: Строка для поиска
            category: Фильтр по категории (опционально)
        
        Returns:
            list: Список найденных новостей
        """

        query = News.query.filter(
            db.or_(
                News.title.ilike(f'%{search_term}%'),
                News.content.ilike(f'%{search_term}%')
            )
        )
        
        query = query.filter_by(status='published')
        
        if category:
            query = query.filter_by(category=category)
        
        return query.order_by(News.published_at.desc()).all()
