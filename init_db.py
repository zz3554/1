from app import app, db
from app.models import *

with app.app_context():
    db.create_all()
    print("数据库表已成功创建")