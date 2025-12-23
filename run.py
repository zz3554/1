from app import app
import os

if __name__ == "__main__":
    host = os.getenv('HOST', '127.0.0.1')
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('DEBUG', 'True').lower() == 'true'
    
    print(f"启动财务管理系统...")
    print(f"访问地址: http://{host}:{port}")
    print(f"调试模式: {debug}")
    print("按 Ctrl+C 停止服务器")
    print("=" * 50)
    
    app.run(host=host, port=port, debug=debug)
