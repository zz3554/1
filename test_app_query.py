from app import app, db
from app.models import PurchaseOrder

print("=== 测试应用查询采购订单功能 ===")

# 在应用上下文中查询
with app.app_context():
    print(f"当前应用配置的数据库URI: {app.config['SQLALCHEMY_DATABASE_URI']}")
    print(f"Instance目录: {app.instance_path}")
    
    # 查询所有采购订单
    purchase_orders = PurchaseOrder.query.all()
    print(f"\n查询到的采购订单数量: {len(purchase_orders)}")
    
    if purchase_orders:
        for po in purchase_orders:
            print(f"  订单号: {po.po_number}, 日期: {po.order_date}, 状态: {po.status}, 供应商: {po.supplier.name if po.supplier else '无'}")
            print(f"    明细数量: {len(po.details)}")
            for detail in po.details:
                print(f"      产品: {detail.product_name}, 数量: {detail.quantity}, 金额: {detail.amount}")
    else:
        print("  未查询到任何采购订单")

print("\n=== 测试完成 ===")
