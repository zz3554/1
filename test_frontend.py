import requests

print("=== 测试前端采购订单列表功能 ===")

# 发送GET请求到采购订单列表页面
url = 'http://127.0.0.1:5000/purchase_orders'
response = requests.get(url)

print(f"请求URL: {url}")
print(f"响应状态码: {response.status_code}")
print(f"响应内容长度: {len(response.text)}字符")

# 检查响应内容
if response.status_code == 200:
    # 检查是否包含采购订单列表
    if '<h1>采购订单列表</h1>' in response.text:
        print("✅ 成功加载采购订单列表页面")
    else:
        print("❌ 未找到采购订单列表页面标题")
        
    # 检查是否包含我们测试创建的采购订单
    test_order_number = "PO_TEST_20251222_001"
    if test_order_number in response.text:
        print(f"✅ 页面中包含测试订单: {test_order_number}")
    else:
        print(f"❌ 页面中未找到测试订单: {test_order_number}")
        
    # 检查是否显示"暂无采购订单记录"
    if "暂无采购订单记录" in response.text:
        print("⚠️  页面显示'暂无采购订单记录'")
    else:
        print("✅ 页面未显示'暂无采购订单记录'")
        
    # 查看页面中的订单数量
    import re
    order_links = re.findall(r'<a href="/purchase_orders/\d+">(PO_.*?)</a>', response.text)
    print(f"页面中找到的订单数量: {len(order_links)}")
    if order_links:
        print(f"找到的订单号: {', '.join(order_links)}")

else:
    print(f"❌ 请求失败，状态码: {response.status_code}")
    print(f"响应内容: {response.text[:500]}...")

print("\n=== 测试完成 ===")
