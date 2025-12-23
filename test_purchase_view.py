import sys
import os
from datetime import date
from werkzeug.datastructures import MultiDict

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 导入应用和相关模块
try:
    from app import app, db
    from app.views.purchase import create_purchase_order
    from app.models import PurchaseOrder, Supplier, Account
    from app.forms import PurchaseOrderForm
    print("✓ 成功导入所有模块")
    
    with app.test_request_context():
        # 测试数据准备
        supplier = Supplier.query.first()
        account = Account.query.first()
        
        if not supplier or not account:
            print("✗ 缺少必要的测试数据")
            sys.exit(1)
        
        print(f"✓ 测试数据：供应商 {supplier.name}，科目 {account.code} - {account.name}")
        
        # 创建测试表单数据（订单号长度控制在20个字符内）
        test_po_number = f'PO_{date.today().strftime("%Y%m%d%H%M")}'
        print(f"✓ 生成测试订单号: {test_po_number} (长度: {len(test_po_number)})")
        
        # 测试1: 表单验证测试
        print("\n1. 表单验证测试...")
        
        # 在测试环境中，我们可以禁用CSRF验证来简化测试
        app.config['WTF_CSRF_ENABLED'] = False
        
        form_data = MultiDict({
            'po_number': test_po_number,
            'order_date': date.today().strftime('%Y-%m-%d'),
            'supplier_id': supplier.id,
            'created_by': 'Test User',
            'details-0-product_name': '测试产品',
            'details-0-quantity': '10',
            'details-0-unit_price': '50.0',
            'details-0-amount': '500.0',
            'details-0-account_id': account.id,
            'total_amount': '500.0'
        })
        
        form = PurchaseOrderForm(form_data)
        
        # 检查表单验证
        if form.validate():
            print("✓ 表单验证通过！")
        else:
            print("✗ 表单验证失败：")
            for field, errors in form.errors.items():
                print(f"  {field}: {', '.join(errors)}")
            sys.exit(1)
        
        # 测试2: 直接调用视图函数测试
        print("\n2. 调用视图函数测试...")
        
        # 创建请求环境
        with app.test_client() as client:
            # 先获取真实的CSRF令牌
            response = client.get('/purchase_orders/create')
            csrf_token = response.data.decode().split('name="csrf_token" value="')[1].split('"')[0]
            
            # 提交表单数据
            response = client.post(
                '/purchase_orders/create',
                data={
                    'po_number': test_po_number,
                    'order_date': date.today().strftime('%Y-%m-%d'),
                    'supplier_id': supplier.id,
                    'created_by': 'Test User',
                    'details-0-product_name': '测试产品',
                    'details-0-quantity': '10',
                    'details-0-unit_price': '50.0',
                    'details-0-amount': '500.0',
                    'details-0-account_id': account.id,
                    'total_amount': '500.0',
                    'csrf_token': csrf_token
                },
                follow_redirects=True
            )
            
            print(f"✓ 视图函数调用完成，状态码: {response.status_code}")
            
            # 检查响应内容
            response_text = response.data.decode('utf-8', errors='replace')
            
            if '采购订单创建成功' in response_text:
                print("✓ 采购订单创建成功！")
                
                # 验证数据库中是否存在该订单
                po = PurchaseOrder.query.filter_by(po_number=test_po_number).first()
                if po:
                    print(f"  订单ID: {po.id}")
                    print(f"  订单号: {po.po_number}")
                    print(f"  总金额: {po.total_amount}")
                    print(f"  明细数量: {len(po.details)}")
                    
                    # 清理测试数据
                    db.session.delete(po)
                    db.session.commit()
                    print("  ✓ 测试数据已清理")
                else:
                    print("✗ 订单未在数据库中找到")
            
            elif '请' in response_text or '错误' in response_text:
                print("✗ 表单验证失败，响应中包含错误信息")
                # 提取错误信息
                import re
                error_pattern = r'<div class="invalid-feedback">(.*?)</div>'
                errors = re.findall(error_pattern, response_text)
                if errors:
                    for error in errors:
                        print(f"  - {error}")
            
            else:
                print("✗ 未知错误，响应内容未包含预期信息")
                print(f"  响应内容预览: {response_text[:500]}")
                
        print("\n🎉 测试完成！")
        
except Exception as e:
    print(f"✗ 测试失败: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
