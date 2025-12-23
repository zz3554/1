import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 导入应用和数据库
try:
    from app import app, db
    print("✓ 成功导入应用和数据库")
    
    with app.app_context():
        # 测试数据库连接
        try:
            from sqlalchemy import text
            db.session.execute(text('SELECT 1'))
            print("✓ 数据库连接正常")
            
            # 测试模型导入
            from app.models import PurchaseOrder, PurchaseOrderDetail, Supplier, Account
            print("✓ 成功导入所有模型")
            
            # 测试数据查询
            suppliers = Supplier.query.all()
            accounts = Account.query.all()
            print(f"✓ 供应商数量: {len(suppliers)}")
            print(f"✓ 会计科目数量: {len(accounts)}")
            
            print("\n🎉 应用基本功能正常！")
            
        except Exception as e:
            print(f"✗ 数据库操作失败: {str(e)}")
            import traceback
            traceback.print_exc()
            
except Exception as e:
    print(f"✗ 导入应用失败: {str(e)}")
    import traceback
    traceback.print_exc()
