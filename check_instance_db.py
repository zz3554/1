import sqlite3
import os
from app import app

# 获取实际的数据库路径
if app.config['SQLALCHEMY_DATABASE_URI'].startswith('sqlite:///'):
    # Flask会将相对路径的数据库文件放在instance目录下
    db_file = app.config['SQLALCHEMY_DATABASE_URI'].replace('sqlite:///', '')
    
    # 检查instance目录下的数据库文件
    instance_db_path = os.path.join(app.instance_path, db_file)
    print(f"Instance目录下的数据库路径: {instance_db_path}")
    print(f"Instance目录下的数据库是否存在: {os.path.exists(instance_db_path)}")
    
    if os.path.exists(instance_db_path):
        # 连接到instance目录下的数据库并查询
        print("\n=== 查询Instance目录下的数据库内容 ===")
        conn = sqlite3.connect(instance_db_path)
        cursor = conn.cursor()
        
        try:
            # 查询采购订单表
            cursor.execute("SELECT * FROM purchase_orders;")
            orders = cursor.fetchall()
            print(f"采购订单数量: {len(orders)}")
            
            if orders:
                for order in orders:
                    print(f"  ID: {order[0]}, 订单号: {order[1]}, 日期: {order[2]}, 状态: {order[5]}")
            
            # 查询采购订单明细
            cursor.execute("SELECT * FROM purchase_order_details;")
            details = cursor.fetchall()
            print(f"采购订单明细数量: {len(details)}")
            
            if details:
                for detail in details:
                    print(f"  产品: {detail[2]}, 数量: {detail[3]}, 金额: {detail[5]}")
            
        except sqlite3.Error as e:
            print(f"数据库查询错误: {e}")
        finally:
            conn.close()
            
    # 同时检查项目根目录下的数据库
    root_db_path = os.path.abspath(db_file)
    print(f"\n根目录下的数据库路径: {root_db_path}")
    print(f"根目录下的数据库是否存在: {os.path.exists(root_db_path)}")
    
    if os.path.exists(root_db_path):
        conn = sqlite3.connect(root_db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute("SELECT * FROM purchase_orders;")
            orders = cursor.fetchall()
            print(f"根目录数据库中的采购订单数量: {len(orders)}")
        except sqlite3.Error as e:
            print(f"根目录数据库查询错误: {e}")
        finally:
            conn.close()
