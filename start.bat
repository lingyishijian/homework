@echo off
rem ============================================================
rem  生产模式启动脚本（Waitress）
rem  真实密码放在根目录 .env（由 python-dotenv 读取），本脚本不写密码。
rem  .env 不要提交到代码仓库。
rem ============================================================
setlocal
cd /d "%~dp0"

rem 激活 uv 创建的虚拟环境
if exist ".venv\Scripts\activate.bat" call ".venv\Scripts\activate.bat"

rem 生产环境变量
if not defined SECRET_KEY set SECRET_KEY=change-me-in-production
set FLASK_CONFIG=production

rem 用 Waitress 启动；--call 用于应用工厂
waitress-serve --host 127.0.0.1 --port 8080 --call run:create_app

endlocal
