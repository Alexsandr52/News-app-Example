#!/usr/bin/env python
from app import create_app, db
from app.models.user import User
from app.models.role import Role, Permission
from app.models.news import News
from app.models.comment import Comment
from app.models.audit_log import AuditLog

app = create_app('production')

with app.app_context():
    db.create_all()
    print("Таблицы созданы")
