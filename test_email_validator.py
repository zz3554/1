import sys
print(f"Python version: {sys.version}")
print(f"Python path: {sys.executable}")

# 尝试导入email_validator
print("\n尝试导入email_validator...")
try:
    from wtforms.validators import Email
    print("✓ 成功导入Email验证器")
    
    # 尝试创建一个Email验证器实例
    email_validator = Email()
    print("✓ 成功创建Email验证器实例")
    
    # 尝试使用验证器
    try:
        email_validator(None, None, "test@example.com")
        print("✓ 成功验证有效邮箱")
    except Exception as e:
        print(f"✗ 验证邮箱失败: {e}")
        
    try:
        email_validator(None, None, "invalid-email")
        print("✗ 应该验证失败的邮箱却验证通过了")
    except Exception as e:
        print(f"✓ 成功验证无效邮箱")
        
except Exception as e:
    print(f"✗ 导入或使用Email验证器失败: {e}")
    import traceback
    traceback.print_exc()
