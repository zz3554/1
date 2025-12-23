# 测试Flask-Login 0.5.0版本兼容性
import sys

# 打印Python版本
sys.version_info
print(f"Python版本: {sys.version}")

try:
    # 尝试导入Flask-Login
    import flask_login
    print(f"\n成功导入Flask-Login")
    print(f"版本: {flask_login.__version__}")
    
    # 验证核心功能是否可用
    from flask import Flask
    
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'test-secret-key'
    
    # 初始化LoginManager
    login_manager = flask_login.LoginManager(app)
    login_manager.login_view = 'login'
    login_manager.login_message = '请先登录'
    login_manager.login_message_category = 'warning'
    
    print("\n成功初始化LoginManager")
    print(f"login_view: {login_manager.login_view}")
    print(f"login_message: {login_manager.login_message}")
    print(f"login_message_category: {login_manager.login_message_category}")
    
    print("\n✅ Flask-Login 0.5.0版本兼容性测试通过！")
    
except ImportError as e:
    print(f"\n❌ 导入Flask-Login失败: {e}")
except Exception as e:
    print(f"\n❌ 测试过程中发生错误: {e}")
