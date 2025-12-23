from app import app, db
from app.models import *

# 创建所有数据库表
with app.app_context():
    try:
        db.create_all()
        print("数据库表创建成功！")
    except Exception as e:
        print(f"数据库表创建失败：{str(e)}")