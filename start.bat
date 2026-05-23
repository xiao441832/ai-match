@echo off
chcp 65001 >nul
title AI Match 一键启动

set ROOT=%~dp0
set BACKEND_DIR=%ROOT%backend
set FRONTEND_DIR=%ROOT%frontend

echo 正在启动 AI Match 项目...

echo.
echo [1/3] 启动后端 5000...
start "AI Match Backend 5000" cmd /k "cd /d "%BACKEND_DIR%" && call .venv\Scripts\activate.bat && python run.py"

timeout /t 2 >nul

echo.
echo [2/3] 启动前端 8000...
start "AI Match Frontend 8000" cmd /k "cd /d "%FRONTEND_DIR%" && python -m http.server 8000"

timeout /t 1 >nul

echo.
echo [3/3] 打开首页...
start "" "http://127.0.0.1:8000/pages/index.html"

echo.
echo 启动完成。
echo 后端：http://127.0.0.1:5000
echo 前端：http://127.0.0.1:8000/pages/index.html
echo.

pause