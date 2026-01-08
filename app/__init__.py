import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_bcrypt import Bcrypt
from flask_cors import CORS

# Инициализация расширений
db = SQLAlchemy()
migrate = Migrate()
bcrypt = Bcrypt()
cors = CORS()

def create_app(config_name='development'):

    # Получаем путь к директории app
    basedir = os.path.abspath(os.path.dirname(__file__))

    app = Flask(__name__,
                static_folder=os.path.join(basedir, 'static'),
                static_url_path='/static')

    from config import get_config
    app.config.from_object(get_config(config_name))

    # База данных
    db.init_app(app)
    migrate.init_app(app, db)
    
    bcrypt.init_app(app)
    
    cors.init_app(app, resources={r"/api/*": {"origins": "*"}})
    
    # Роуты аутентификации (регистрация, вход, обновление токена)
    from app.routes import auth_bp
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    
    # Роуты для работы с новостями
    from app.routes import news_bp
    app.register_blueprint(news_bp, url_prefix='/api/news')
    
    # Роуты для управления пользователями (админка)
    from app.routes import users_bp
    app.register_blueprint(users_bp, url_prefix='/api/users')
    
    # Роуты для управления ролями и разрешениями (админка)
    from app.routes import roles_bp
    app.register_blueprint(roles_bp, url_prefix='/api/roles')
    
    # Роуты для комментариев
    from app.routes import comments_bp
    app.register_blueprint(comments_bp, url_prefix='/api/comments')
    
    @app.errorhandler(404)
    def not_found(error):
        """Обработчик ошибки 404 (ресурс не найден)"""
        return {'error': 'Ресурс не найден'}, 404
    
    @app.errorhandler(500)
    def internal_error(error):
        """Обработчик ошибки 500 (внутренняя ошибка сервера)"""
        db.session.rollback()
        return {'error': 'Внутренняя ошибка сервера'}, 500
    
    @app.errorhandler(403)
    def forbidden(error):
        """Обработчик ошибки 403 (доступ запрещен)"""
        return {'error': 'Доступ запрещен'}, 403

    @app.route('/health')
    def health_check():
        return {'status': 'ok', 'message': 'News API работает'}

    # Фронтенд)

    from flask import render_template, redirect, url_for
    from app.models.news import News
    from app.models.user import User

    @app.route('/')
    def index():
        return render_template('index.html')

    @app.route('/news')
    def news_list():

        return render_template('news.html')
    @app.route('/news/<int:news_id>')
    def news_detail(news_id):
        news = News.query.get_or_404(news_id)
        if news.is_draft():
            from flask import session
            # TODO: Написать проверку токена из сессии
            pass

        return render_template('news-detail.html',
            news_id=news.id,
            title=news.title,
            content=news.content,
            category=news.category,
            author_name=news.author.get_full_name() if news.author else 'Аноним',
            publish_date=news.published_at.isoformat() if news.published_at else None
        )

    @app.route('/login')
    def login_page():
        return render_template('login.html')

    @app.route('/register')
    def register_page():
        return render_template('register.html')

    @app.route('/admin')
    def admin_page():
        return render_template('admin.html')

    @app.route('/create')
    def create_news_page():
        return redirect('/news')

    @app.route('/profile')
    def profile_page():
        return render_template('profile.html')  

    return app
