@echo off
echo ========================================
echo 微信聊天生成器 - 启动脚本
echo ========================================

cd /d %~dp0

echo.
echo [1/2] 启动后端服务...
cd backend
start "微信聊天后端" cmd /k "pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple && python main.py"

timeout /t 3 /nobreak > nul

echo [2/2] 启动前端服务...
cd ../frontend
start "微信聊天前端" cmd /k "npm install --registry=https://registry.npmmirror.com && npm run dev"

echo.
echo ========================================
echo 服务启动中...
echo 后端地址：http://localhost:8000
echo 前端地址：http://localhost:3000
echo ========================================
