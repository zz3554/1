import sys
import os
import traceback

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath('.'))

from app import app, db
from app.forms import PurchaseOrderForm
from app.models import PurchaseOrder, PurchaseOrderDetail, Supplier, Account
from datetime import datetime

# 创建测试客户端
client = app.test_client()

# 测试前禁用CSRF以简化测试
app.config['WTF_CSRF_ENABLED'] = False

def test_purchase_order_save():
    print("=== 测试采购订单保存功能 ===")
    
    # 先检查基础数据是否存在
    print("\n1. 检查基础数据:")
    try:
        with app.app_context():
            supplier = Supplier.query.first()
            if supplier:
                print(f"   ✅ 找到供应商: {supplier.id} - {supplier.name}")
            else:
                print("   ❌ 未找到供应商数据")
                return False
                
            account = Account.query.first()
            if account:
                print(f"   ✅ 找到会计科目: {account.id} - {account.code} - {account.name}")
            else:
                print("   ❌ 未找到会计科目数据")
                return False
    except Exception as e:
        print(f"   ❌ 检查基础数据失败: {str(e)}")
        return False
    
    # 测试1: 直接使用表单验证
    print("\n2. 测试表单验证:")
    try:
        with app.test_request_context():
            form = PurchaseOrderForm()
            
            # 设置表单数据
            form.po_number.data = "PO_TEST_20251222"
            form.order_date.data = datetime.today().date()
            form.supplier_id.data = supplier.id
            form.created_by.data = "测试用户"
            
            # 添加一个明细
            detail = form.details[0]
            detail.product_name.data = "测试产品"
            detail.quantity.data = 10.0
            detail.unit_price.data = 100.0
            detail.account_id.data = account.id
            
            # 验证表单
            if form.validate():
                print("   ✅ 表单验证通过")
            else:
                print("   ❌ 表单验证失败:")
                for field, errors in form.errors.items():
                    print(f"      {field}: {', '.join(errors)}")
                # 检查明细表单错误
                for i, detail_form in enumerate(form.details):
                    if detail_form.errors:
                        print(f"      明细{i+1}: {detail_form.errors}")
                return False
    except Exception as e:
        print(f"   ❌ 表单验证测试失败: {str(e)}")
        traceback.print_exc()
        return False
    
    # 测试2: 通过客户端提交表单
    print("\n3. 测试客户端提交:")
    try:
        # 准备表单数据
        form_data = {
            'po_number': 'PO_TEST_20251222_001',
            'order_date': datetime.today().strftime('%Y-%m-%d'),
            'supplier_id': supplier.id,
            'created_by': '测试用户',
            'details-0-product_name': '测试产品A',
            'details-0-quantity': 10.0,
            'details-0-unit_price': 100.0,
            'details-0-amount': 1000.0,
            'details-0-account_id': account.id,
            'submit': True
        }
        
        # 提交表单
        response = client.post('/purchase_orders/create', data=form_data)
        
        # 检查响应
        print(f"   状态码: {response.status_code}")
        
        # 检查数据库中是否创建了订单
        with app.app_context():
            po = PurchaseOrder.query.filter_by(po_number='PO_TEST_20251222_001').first()
            if po:
                print(f"   ✅ 采购订单已创建: ID={po.id}, 状态={po.status}")
                
                # 检查明细
                details = po.details
                if details:
                    print(f"   ✅ 找到{len(details)}条明细记录")
                    for detail in details:
                        print(f"      - 产品: {detail.product_name}, 数量: {detail.quantity}, 单价: {detail.unit_price}")
                else:
                    print("   ❌ 未找到明细记录")
                
                return True
            else:
                print("   ❌ 采购订单未创建")
                return False
                
    except Exception as e:
        print(f"   ❌ 客户端提交测试失败: {str(e)}")
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_purchase_order_save()
    if success:
        print("\n=== 测试通过！采购订单保存功能正常 ===")
    else:
        print("\n=== 测试失败！采购订单保存功能存在问题 ===")
        sys.exit(1)
