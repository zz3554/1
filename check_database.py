from app import app, db
from app.models import Supplier, Account

with app.app_context():
    # Check suppliers
    suppliers = Supplier.query.all()
    print(f"可用供应商数量: {len(suppliers)}")
    for supplier in suppliers:
        print(f"  供应商ID: {supplier.id}, 名称: {supplier.name}, 编码: {supplier.supplier_code}")
    
    # Check accounts
    accounts = Account.query.all()
    print(f"\n可用会计科目数量: {len(accounts)}")
    for account in accounts[:10]:  # Show first 10 accounts
        print(f"  科目ID: {account.id}, 编码: {account.code}, 名称: {account.name}")
    
    if len(suppliers) == 0:
        print("\n⚠️  数据库中没有供应商记录，这可能导致采购订单无法保存")
    
    if len(accounts) == 0:
        print("\n⚠️  数据库中没有会计科目记录，这可能导致采购订单无法保存")