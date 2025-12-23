from app import app, db
from app.models.purchase import PurchaseOrder

with app.app_context():
    orders = PurchaseOrder.query.all()
    print('现有采购订单数量:', len(orders))
    for po in orders:
        print('PO号:', po.po_number)