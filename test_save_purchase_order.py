import sys
import os
from datetime import date

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 导入应用和模型
from app import app, db
from app.models import PurchaseOrder, PurchaseOrderDetail, Supplier, Account

with app.app_context():
    try:
        # 检查必要的数据是否存在
        supplier = Supplier.query.first()
        if not supplier:
            print("✗ 错误：没有找到供应商数据")
            sys.exit(1)
        
        account = Account.query.first()
        if not account:
            print("✗ 错误：没有找到会计科目数据")
            sys.exit(1)
        
        print(f"✓ 供应商数据：{supplier.name} (ID: {supplier.id})")
        print(f"✓ 会计科目数据：{account.code} - {account.name} (ID: {account.id})")
        
        # 创建采购订单
        purchase_order = PurchaseOrder(
            po_number='PO_TEST_001',
            order_date=date.today(),
            supplier_id=supplier.id,
            total_amount=0,
            status='draft',
            created_by='Test User'
        )
        db.session.add(purchase_order)
        db.session.flush()  # 获取临时ID
        
        # 创建采购订单明细
        detail = PurchaseOrderDetail(
            purchase_order_id=purchase_order.id,
            product_name='测试产品',
            quantity=10.0,
            unit_price=50.0,
            amount=500.0,
            account_id=account.id
        )
        db.session.add(detail)
        
        # 更新订单总金额
        purchase_order.total_amount = 500.0
        
        # 提交事务
        db.session.commit()
        
        print("\n✓ 采购订单保存成功！")
        print(f"  订单ID: {purchase_order.id}")
        print(f"  订单号: {purchase_order.po_number}")
        print(f"  总金额: {purchase_order.total_amount}")
        print(f"  明细数量: {len(purchase_order.details)}")
        
        # 清理测试数据
        db.session.delete(purchase_order)
        db.session.commit()
        print("\n✓ 测试数据已清理")
        
    except Exception as e:
        db.session.rollback()
        print(f"\n✗ 保存失败: {str(e)}")
        import traceback
        traceback.print_exc()
