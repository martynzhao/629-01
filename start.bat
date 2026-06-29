@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"

set BACKEND_PORT=5000
for /L %%P in (5000,1,5099) do (
  netstat -ano | findstr ":%%P " >nul
  if errorlevel 1 (
    set BACKEND_PORT=%%P
    goto port_found
  )
)
echo 5000-5099端口均被占用，无法启动后端。
pause
exit /b 1

:port_found
echo VITE_API_TARGET=http://127.0.0.1:%BACKEND_PORT%> frontend\.env.local

if not exist backend\.venv (
  python -m venv backend\.venv
)
call backend\.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
python backend\init_db.py
deactivate

if not exist frontend\node_modules (
  cd frontend
  npm install
  cd ..
)

start "ERP Backend" cmd /k "cd /d %~dp0backend && call .venv\Scripts\activate && set ERP_BACKEND_PORT=%BACKEND_PORT%&& python run.py"
start "ERP Frontend" cmd /k "cd /d %~dp0frontend && npm run dev -- --port 5173"
timeout /t 5 /nobreak >nul
start http://127.0.0.1:5173

echo.
echo 后端地址：http://127.0.0.1:%BACKEND_PORT%
echo 前端地址：http://127.0.0.1:5173
echo 默认管理员：admin / admin123
echo 默认财务：finance / finance123
pause
