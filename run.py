"""
========================================
API endpoints:
    - Аутентификация: http://localhost:5050/api/auth/...
    - Новости: http://localhost:5050/api/news/...
    - Пользователи: http://localhost:5050/api/users/...
    - Роли: http://localhost:5050/api/roles/...
    - Комментарии: http://localhost:5050/api/comments/...
========================================
"""

from app import create_app


#'development', 'production', 'testing'
app = create_app('production')


if __name__ == '__main__':
    print("\n" + "=" * 60)
    print("Запуск News API Server...")
    print("=" * 60)
    print("Адрес: http://localhost:5000")
    print("API документация: http://localhost:5000/health")
    print("=" * 60 + "\n")
    
    app.run(
        host='0.0.0.0',  
        port=5000,       
        debug=False
    )
