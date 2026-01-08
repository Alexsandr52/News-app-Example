from app.routes.auth import auth_bp
from app.routes.news import news_bp
from app.routes.users import users_bp
from app.routes.roles import roles_bp
from app.routes.comments import comments_bp

__all__ = ['auth_bp', 'news_bp', 'users_bp', 'roles_bp', 'comments_bp']
