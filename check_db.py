import sqlite3
import os

db_path = os.path.join(os.getcwd(), 'caiwuxitong.db')

print(f"检查数据库: {db_path}")
print(f"数据库是否存在: {os.path.exists(db_path)}")

if os.path.exists(db_path):
    # 连接到数据库
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # 检查采购订单表
        print("\n=== 检查采购订单表 (purchase_orders) ===")
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='purchase_orders';")
        if cursor.fetchone():
            print("✅ 采购订单表存在")
            
            # 查询所有采购订单
            cursor.execute("SELECT * FROM purchase_orders;")
            orders = cursor.fetchall()
            print(f"   订单数量: {len(orders)}")
            
            if orders:
                print("   订单详情:")
                for order in orders:
                    print(f"     ID: {order[0]}, 订单号: {order[1]}, 日期: {order[2]}, 供应商ID: {order[3]}, 总金额: {order[4]}, 状态: {order[5]}, 制单人: {order[6]}")
            
            # 检查采购订单明细表
            print("\n=== 检查采购订单明细表 (purchase_order_details) ===")
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='purchase_order_details';")
            if cursor.fetchone():
                print("✅ 采购订单明细表存在")
                
                # 查询所有明细
                cursor.execute("SELECT * FROM purchase_order_details;")
                details = cursor.fetchall()
                print(f"   明细数量: {len(details)}")
                
                if details:
                    print("   明细详情:")
                    for detail in details:
                        print(f"     ID: {detail[0]}, 订单ID: {detail[1]}, 产品: {detail[2]}, 数量: {detail[3]}, 单价: {detail[4]}, 金额: {detail[5]}, 科目ID: {detail[6]}")
            else:
                print("❌ 采购订单明细表不存在")
        else:
            print("❌ 采购订单表不存在")
            
        # 检查供应商和会计科目表
        print("\n=== 检查基础数据表 ===")
        cursor.execute("SELECT COUNT(*) FROM suppliers;")
        supplier_count = cursor.fetchone()[0]
        print(f"供应商数量: {supplier_count}")
        
        cursor.execute("SELECT COUNT(*) FROM accounts;")
        account_count = cursor.fetchone()[0]
        print(f"会计科目数量: {account_count}")
        
    except sqlite3.Error as e:
        print(f"数据库查询错误: {e}")
    finally:
        # 关闭连接
        conn.close()
else:
    print("❌ 数据库文件不存在")
