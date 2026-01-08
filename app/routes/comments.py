from flask import Blueprint, request, jsonify
from app import db
from app.models.comment import Comment
from app.models.news import News
from app.models.audit_log import AuditLog
from app.utils.jwt_utils import token_required, optional_token
from app.utils.decorators import permission_required


comments_bp = Blueprint('comments', __name__)

@comments_bp.route('/news/<int:news_id>', methods=['GET'])
@optional_token
def get_news_comments(current_user, news_id):
    """
    Получить комментарии к новости

    GET /api/comments/news/<news_id>
    Query: page, per_page
    """
    news = News.query.get_or_404(news_id)

    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)

    per_page = min(per_page, 100)

    if not current_user or not current_user.has_permission('comments', 'read_deleted'):
        query = Comment.query.filter_by(news_id=news_id, is_deleted=False)
    else:
        query = Comment.query.filter_by(news_id=news_id)

    total = query.count()
    comments_list = query.order_by(Comment.created_at.desc()) \
                          .limit(per_page) \
                          .offset((page - 1) * per_page) \
                          .all()

    return jsonify({
        'comments': [comment.to_dict(include_author=True) for comment in comments_list],
        'total': total,
        'page': page
    }), 200


@comments_bp.route('/news/<int:news_id>', methods=['POST'])
@token_required
@permission_required('comments', 'create')
def create_comment(current_user, news_id):
    """
    Создать комментарий к новости

    POST /api/comments/news/<news_id>
    Body: {content}
    """
    news = News.query.get_or_404(news_id)

    data = request.get_json()

    if 'content' not in data:
        return jsonify({'error': 'Необходимо указать content'}), 400

    if not data['content'].strip():
        return jsonify({'error': 'Комментарий не может быть пустым'}), 400

    try:
        comment = Comment(
            news_id=news_id,
            author_id=current_user.id,
            content=data['content']
        )

        db.session.add(comment)
        db.session.commit()

        AuditLog.log_action(
            user=current_user,
            action='create_comment',
            resource_id=comment.id,
            details={
                'news_id': news_id,
                'content': data['content'][:100]
            }
        )

        return jsonify({
            'message': 'Комментарий создан',
            'comment': comment.to_dict(include_author=True)
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Ошибка при создании комментария: {str(e)}'}), 500


@comments_bp.route('/<int:comment_id>', methods=['DELETE'])
@token_required
@permission_required('comments', 'delete')
def delete_comment(current_user, comment_id):
    """
    Удалить комментарий

    DELETE /api/comments/<comment_id>
    """
    comment = Comment.query.get_or_404(comment_id)

    is_author = comment.author_id == current_user.id
    is_moderator = current_user.has_role('admin') or current_user.has_role('moderator')

    if not (is_author or is_moderator):
        return jsonify({'error': 'Недостаточно прав для удаления этого комментария'}), 403

    try:
        comment.soft_delete()
        db.session.commit()

        AuditLog.log_action(
            user=current_user,
            action='delete_comment',
            resource_id=comment.id,
            details={
                'news_id': comment.news_id,
                'author_id': comment.author_id
            }
        )

        return jsonify({'message': 'Комментарий удален'}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Ошибка при удалении комментария: {str(e)}'}), 500


@comments_bp.route('/<int:comment_id>', methods=['PUT'])
@token_required
def update_comment(current_user, comment_id):
    """
    Редактировать комментарий

    PUT /api/comments/<comment_id>
    Body: {content}
    """
    comment = Comment.query.get_or_404(comment_id)

    if comment.author_id != current_user.id:
        return jsonify({'error': 'Недостаточно прав'}), 403

    if comment.is_deleted:
        return jsonify({'error': 'Нельзя редактировать удаленный комментарий'}), 400

    data = request.get_json()

    if 'content' not in data:
        return jsonify({'error': 'Необходимо указать content'}), 400

    if not data['content'].strip():
        return jsonify({'error': 'Комментарий не может быть пустым'}), 400

    try:
        comment.content = data['content']
        db.session.commit()

        AuditLog.log_action(
            user=current_user,
            action='update_comment',
            resource_id=comment.id,
            details={'content': data['content'][:100]}
        )

        return jsonify({
            'message': 'Комментарий обновлен',
            'comment': comment.to_dict(include_author=True)
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Ошибка: {str(e)}'}), 500
