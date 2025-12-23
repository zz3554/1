# 财务管理系统部署脚本
# 适用于Windows服务器环境

Write-Host "==================== 财务管理系统部署脚本 ====================" -ForegroundColor Green

# 1. 检查Python环境
Write-Host "1. 检查Python环境..." -ForegroundColor Cyan
$pythonVersion = python --version 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "Python未安装，请先安装Python 3.7+" -ForegroundColor Red
    exit 1
}
Write-Host "Python版本: $pythonVersion" -ForegroundColor Green

$pipVersion = pip --version 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "pip未安装，请先安装pip" -ForegroundColor Red
    exit 1
}
Write-Host "pip版本: $pipVersion" -ForegroundColor Green

# 2. 设置执行策略以允许运行脚本
Write-Host "2. 设置PowerShell执行策略..." -ForegroundColor Cyan
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser -Force
Write-Host "执行策略设置完成" -ForegroundColor Green

# 3. 确保在项目根目录
Set-Location -Path (Split-Path -Parent $MyInvocation.MyCommand.Path)
Write-Host "当前工作目录: $(Get-Location)" -ForegroundColor Green

# 4. 创建或激活虚拟环境
Write-Host "3. 处理虚拟环境..." -ForegroundColor Cyan
if (-not (Test-Path -Path "./venv")) {
    Write-Host "创建虚拟环境..." -ForegroundColor Yellow
    python -m venv venv
    if ($LASTEXITCODE -ne 0) {
        Write-Host "虚拟环境创建失败" -ForegroundColor Red
        exit 1
    }
    Write-Host "虚拟环境创建成功" -ForegroundColor Green
}

# 激活虚拟环境
Write-Host "激活虚拟环境..." -ForegroundColor Yellow
."./venv/Scripts/Activate.ps1"
Write-Host "虚拟环境已激活" -ForegroundColor Green

# 5. 更新pip并安装依赖
Write-Host "4. 安装项目依赖..." -ForegroundColor Cyan
pip install --upgrade pip
pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "依赖安装失败" -ForegroundColor Red
    exit 1
}
Write-Host "依赖安装完成" -ForegroundColor Green

# 6. 初始化数据库
Write-Host "5. 初始化数据库..." -ForegroundColor Cyan
python create_tables.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "数据库初始化失败" -ForegroundColor Red
    exit 1
}
Write-Host "数据库初始化完成" -ForegroundColor Green

# 7. 配置环境变量（可选，根据需要修改）
Write-Host "6. 配置环境变量..." -ForegroundColor Cyan
if (-not (Test-Path -Path "./.env")) {
    Write-Host "创建.env文件..." -ForegroundColor Yellow
    @"
# Flask应用配置
HOST=0.0.0.0
PORT=5000
DEBUG=False

# 数据库配置
DATABASE_URL=sqlite:///instance/caiwuxitong.db

# 安全配置
SECRET_KEY=your_secret_key_here
"@ | Out-File -FilePath "./.env" -Encoding UTF8
    Write-Host ".env文件创建完成，请根据需要修改配置" -ForegroundColor Yellow
} else {
    Write-Host ".env文件已存在，跳过创建" -ForegroundColor Green
}

# 8. 启动应用程序
Write-Host "7. 启动应用程序..." -ForegroundColor Cyan
Write-Host "使用Gunicorn启动生产服务器（推荐）" -ForegroundColor Yellow
Write-Host "注意：如果未安装Gunicorn，请先运行：pip install gunicorn"
Write-Host "然后使用命令：gunicorn -w 4 -b 0.0.0.0:5000 run:app"
Write-Host ""
Write-Host "或使用Flask内置服务器（仅用于开发）：" -ForegroundColor Yellow
Write-Host "python run.py"
Write-Host ""
Write-Host "==================== 部署脚本执行完成 ====================" -ForegroundColor Green
