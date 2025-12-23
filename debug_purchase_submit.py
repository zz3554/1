import sys
import os
import requests
from bs4 import BeautifulSoup
from datetime import date

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 导入应用和模型用于准备测试数据
from app import app, db
from app.models import Supplier, Account

# 准备测试数据
with app.app_context():
    supplier = Supplier.query.first()
    account = Account.query.first()
    
    if not supplier or not account:
        print("✗ 错误：数据库中缺少必要的供应商或会计科目数据")
        sys.exit(1)

# 服务器URL
BASE_URL = "http://127.0.0.1:5000"

# 步骤1: 获取表单页面，提取CSRF令牌
try:
    print("\n1. 获取采购订单创建页面...")
    response = requests.get(f"{BASE_URL}/purchase_orders/create")
    
    if response.status_code != 200:
        print(f"✗ 无法访问页面，状态码: {response.status_code}")
        sys.exit(1)
    
    soup = BeautifulSoup(response.text, 'html.parser')
    csrf_token = soup.find('input', {'name': 'csrf_token'})['value']
    
    print(f"✓ 成功获取页面，CSRF令牌: {csrf_token[:10]}...")
    
except Exception as e:
    print(f"✗ 获取页面失败: {str(e)}")
    sys.exit(1)

# 步骤2: 提交表单数据
try:
    print("\n2. 提交采购订单表单...")
    
    form_data = {
        'po_number': f'PO_TEST_{date.today().strftime("%Y%m%d%H%M%S")}',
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
    }
    
    response = requests.post(
        f"{BASE_URL}/purchase_orders/create",
        data=form_data,
        allow_redirects=False  # 不自动重定向，以便查看响应头
    )
    
    print(f"✓ 表单提交完成，状态码: {response.status_code}")
    print(f"  响应头: {dict(response.headers)}")
    
    # 检查是否有重定向
    if response.status_code in [301, 302]:
        print(f"  重定向到: {response.headers.get('Location')}")
        # 跟随重定向查看最终页面
        redirect_response = requests.get(f"{BASE_URL}{response.headers.get('Location')}")
        print(f"  重定向后状态码: {redirect_response.status_code}")
        
        # 检查是否包含成功消息
        if "采购订单创建成功" in redirect_response.text:
            print("✓ 采购订单创建成功！")
        else:
            print("✗ 采购订单创建失败，页面中未找到成功消息")
            
    else:
        print("✗ 表单提交未触发重定向")
        # 打印表单内容和错误信息
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 查找错误信息
        error_messages = soup.find_all('div', {'class': 'alert-danger'})
        if error_messages:
            print("  页面中的错误信息:")
            for error in error_messages:
                print(f"    - {error.text.strip()}")
        
        # 查找表单字段错误
        form_errors = soup.find_all('div', {'class': 'invalid-feedback'})
        if form_errors:
            print("  字段验证错误:")
            for error in form_errors:
                print(f"    - {error.text.strip()}")
        
except Exception as e:
    print(f"✗ 表单提交失败: {str(e)}")
    import traceback
    traceback.print_exc()

# 步骤3: 检查服务器日志
print("\n3. 服务器日志将显示在终端窗口中，请查看是否有错误信息...")
