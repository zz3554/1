# 财务管理系统启动脚本
Write-Host "==================== 财务管理系统启动脚本 ====================" -ForegroundColor Green

# 确保在项目根目录
Set-Location -Path (Split-Path -Parent $MyInvocation.MyCommand.Path)

# 激活虚拟环境
Write-Host "激活虚拟环境..." -ForegroundColor Cyan
."./venv/Scripts/Activate.ps1"

# 检查是否安装了Gunicorn
$gunicornInstalled = pip list | Select-String -Pattern "gunicorn" -Quiet

if ($gunicornInstalled) {
    # 使用Gunicorn启动（生产环境推荐）
    Write-Host "使用Gunicorn启动生产服务器..." -ForegroundColor Green
    Write-Host "服务器将在 http://0.0.0.0:5000 上运行"
    Write-Host "按 Ctrl+C 停止服务器"
    Write-Host "=" * 60
    gunicorn -w 4 -b 0.0.0.0:5000 run:app
} else {
    # 使用Flask内置服务器（开发环境）
    Write-Host "使用Flask内置服务器启动（仅用于开发）..." -ForegroundColor Yellow
    Write-Host "服务器将在 http://127.0.0.1:5000 上运行"
    Write-Host "按 Ctrl+C 停止服务器"
    Write-Host "=" * 60
    python run.py
}
