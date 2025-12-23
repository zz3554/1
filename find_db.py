import os
import sqlite3
from app import app, db

print("=== 查找数据库文件 ===")
print(f"当前工作目录: {os.getcwd()}")
print(f"数据库URI配置: {app.config['SQLALCHEMY_DATABASE_URI']}")

# 从URI中提取数据库文件名
if app.config['SQLALCHEMY_DATABASE_URI'].startswith('sqlite:///'):
    db_file = app.config['SQLALCHEMY_DATABASE_URI'].replace('sqlite:///', '')
    print(f"配置中的数据库文件: {db_file}")
    
    # 检查数据库文件是否存在
    db_path = os.path.abspath(db_file)
    print(f"数据库文件绝对路径: {db_path}")
    print(f"数据库文件是否存在: {os.path.exists(db_path)}")
    
    if os.path.exists(db_path):
        # 连接到数据库并查询
        print("\n=== 查询数据库内容 ===")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        try:
            # 查询采购订单表
            cursor.execute("SELECT * FROM purchase_orders;")
            orders = cursor.fetchall()
            print(f"采购订单数量: {len(orders)}")
            
            if orders:
                for order in orders:
                    print(f"  ID: {order[0]}, 订单号: {order[1]}, 状态: {order[5]}")
            
            # 查询采购订单明细
            cursor.execute("SELECT * FROM purchase_order_details;")
            details = cursor.fetchall()
            print(f"采购订单明细数量: {len(details)}")
            
        except sqlite3.Error as e:
            print(f"数据库查询错误: {e}")
        finally:
            conn.close()
    else:
        # 搜索当前目录及其子目录中的SQLite数据库文件
        print("\n=== 搜索SQLite数据库文件 ===")
        for root, dirs, files in os.walk('.'):
            for file in files:
                if file.endswith('.db'):
                    file_path = os.path.join(root, file)
                    print(f"找到数据库文件: {file_path}")
                    
                    # 检查是否是我们的数据库
                    try:
                        conn = sqlite3.connect(file_path)
                        cursor = conn.cursor()
                        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='purchase_orders';")
                        if cursor.fetchone():
                            print(f"  ✅ 包含采购订单表")
                            
                            # 查询订单数量
                            cursor.execute("SELECT COUNT(*) FROM purchase_orders;")
                            count = cursor.fetchone()[0]
                            print(f"  采购订单数量: {count}")
                    except sqlite3.Error:
                        pass
                    finally:
                        conn.close()
else:
    print("不是SQLite数据库配置")
