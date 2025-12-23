from flask import Flask
from werkzeug.datastructures import MultiDict
import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 导入应用和表单
from app import app, db
from app.forms import PurchaseOrderForm
from app.models import Supplier, Account

with app.test_request_context():
    # 初始化数据库连接
    db.create_all()
    
    # 检查是否有供应商和科目数据
    suppliers = Supplier.query.all()
    accounts = Account.query.all()
    print(f"供应商数量: {len(suppliers)}")
    print(f"会计科目数量: {len(accounts)}")
    
    if not suppliers:
        print("错误：没有找到供应商数据")
        sys.exit(1)
    
    if len(accounts) < 1:
        print("错误：没有找到会计科目数据")
        sys.exit(1)
    
    # 准备测试数据
    form_data = {
        'po_number': 'PO001',
        'order_date': '2023-12-22',
        'supplier_id': suppliers[0].id,  # 使用第一个供应商ID
        'created_by': 'Test User',
        'details-0-product_name': 'Test Product',
        'details-0-quantity': '10',
        'details-0-unit_price': '50.0',
        'details-0-amount': '500.0',
        'details-0-account_id': accounts[0].id,  # 使用第一个科目ID
        'total_amount': '500.0'
    }
    
    # 创建表单对象
    form = PurchaseOrderForm(MultiDict(form_data))
    
    # 打印表单验证结果
    print("\n表单验证结果:", form.validate())
    
    # 打印错误信息
    if not form.validate():
        print("\n错误信息:")
        for field_name, errors in form.errors.items():
            print(f"  {field_name}: {errors}")
    else:
        print("\n表单验证通过!")
