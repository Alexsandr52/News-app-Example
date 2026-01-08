from flask import Blueprint, request, jsonify
from app import db
from app.models.news import News
from app.models.user import User
from app.models.audit_log import AuditLog
from app.utils.jwt_utils import token_required, optional_token
from app.utils.decorators import permission_required


news_bp = Blueprint('news', __name__)

@news_bp.route('/', methods=['GET'])
@optional_token
def get_news(current_user):
    """
    Получить список новостей с фильтрацией и пагинацией

    GET /api/news/
    Query: status, category, author_id, search, page, per_page
    """
    status = request.args.get('status')
    category = request.args.get('category')
    author_id = request.args.get('author_id', type=int)
    search = request.args.get('search')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)

    per_page = min(per_page, 100)

    query = News.query

    if not current_user or not current_user.has_permission('news', 'read_all'):
        query = query.filter_by(status='published')
    elif status:
        query = query.filter_by(status=status)

    if category:
        query = query.filter_by(category=category)

    if author_id:
        query = query.filter_by(author_id=author_id)

    if search:
        query = query.filter(
            db.or_(
                News.title.ilike(f'%{search}%'),
                News.content.ilike(f'%{search}%')
            )
        )

    total = query.count()

    news_list = query.order_by(News.created_at.desc()) \
                     .limit(per_page) \
                     .offset((page - 1) * per_page) \
                     .all()

    pages = (total + per_page - 1) // per_page

    return jsonify({
        'news': [news.to_dict(include_author=True) for news in news_list],
        'total': total,
        'page': page,
        'per_page': per_page,
        'pages': pages
    }), 200


@news_bp.route('/<int:news_id>', methods=['GET'])
@optional_token
def get_news_by_id(current_user, news_id):
    """
    Получить новость по ID

    GET /api/news/<news_id>
    """
    news = News.query.get_or_404(news_id)

    if news.is_draft():
        if not current_user:
            return jsonify({'error': 'Доступ запрещен'}), 403
        if not (current_user.has_permission('news', 'read_all') or news.author_id == current_user.id):
            return jsonify({'error': 'Доступ запрещен'}), 403

    return jsonify({
        'news': news.to_dict(include_author=True, include_comments_count=True)
    }), 200


@news_bp.route('/', methods=['POST'])
@token_required
@permission_required('news', 'create')
def create_news(current_user):
    """
    Создать новую новость

    POST /api/news/
    Body: {title, content, category, status?}
    """
    data = request.get_json()

    required_fields = ['title', 'content', 'category']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'Отсутствует обязательное поле: {field}'}), 400

    status = data.get('status', 'draft')

    if status == 'published' and not current_user.has_permission('news', 'publish'):
        return jsonify({'error': 'Недостаточно прав для публикации новостей'}), 403

    try:
        news = News(
            title=data['title'],
            content=data['content'],
            category=data['category'],
            author_id=current_user.id,
            status=status
        )

        if status == 'published':
            from datetime import datetime
            news.published_at = datetime.now()

        db.session.add(news)
        db.session.commit()

        AuditLog.log_action(
            user=current_user,
            action='create_news',
            resource_id=news.id,
            details={
                'title': news.title,
                'category': news.category,
                'status': news.status
            }
        )

        return jsonify({
            'message': 'Новость успешно создана',
            'news': news.to_dict(include_author=True)
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Ошибка при создании новости: {str(e)}'}), 500


@news_bp.route('/<int:news_id>', methods=['PUT'])
@token_required
@permission_required('news', 'update')
def update_news(current_user, news_id):
    """
    Редактировать новость

    PUT /api/news/<news_id>
    Body: {title?, content?, category?}
    """
    news = News.query.get_or_404(news_id)

    if not news.can_edit(current_user):
        return jsonify({
            'error': 'Недостаточно прав для редактирования или истекло время редактирования (24 часа)'
        }), 403

    try:
        data = request.get_json()

        if 'title' in data:
            news.title = data['title']

        if 'content' in data:
            news.content = data['content']

        if 'category' in data:
            news.category = data['category']

        db.session.commit()

        AuditLog.log_action(
            user=current_user,
            action='update_news',
            resource_id=news.id,
            details={'title': news.title}
        )

        return jsonify({
            'message': 'Новость успешно обновлена',
            'news': news.to_dict(include_author=True)
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Ошибка при обновлении новости: {str(e)}'}), 500


@news_bp.route('/<int:news_id>', methods=['DELETE'])
@token_required
@permission_required('news', 'delete')
def delete_news(current_user, news_id):
    """
    Удалить новость

    DELETE /api/news/<news_id>
    """
    news = News.query.get_or_404(news_id)

    if not news.can_delete(current_user):
        return jsonify({'error': 'Недостаточно прав для удаления этой новости'}), 403

    try:
        AuditLog.log_action(
            user=current_user,
            action='delete_news',
            resource_id=news.id,
            details={
                'title': news.title,
                'author_id': news.author_id
            }
        )

        db.session.delete(news)
        db.session.commit()

        return jsonify({'message': 'Новость успешно удалена'}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Ошибка при удалении новости: {str(e)}'}), 500


@news_bp.route('/<int:news_id>/publish', methods=['POST'])
@token_required
@permission_required('news', 'publish')
def publish_news(current_user, news_id):
    """
    Опубликовать новость

    POST /api/news/<news_id>/publish
    """
    news = News.query.get_or_404(news_id)

    if news.is_published():
        return jsonify({'error': 'Новость уже опубликована'}), 400

    try:
        news.publish()
        db.session.commit()

        AuditLog.log_action(
            user=current_user,
            action='publish_news',
            resource_id=news.id,
            details={'title': news.title}
        )

        return jsonify({
            'message': 'Новость успешно опубликована',
            'news': news.to_dict(include_author=True)
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Ошибка при публикации новости: {str(e)}'}), 500


@news_bp.route('/categories', methods=['GET'])
def get_categories():
    """
    Получить список всех категорий

    GET /api/news/categories
    """
    categories = db.session.query(News.category).distinct().all()
    category_list = [cat[0] for cat in categories]

    return jsonify({'categories': category_list}), 200
