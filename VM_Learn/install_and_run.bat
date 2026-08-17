@echo off
chcp 65001 >nul
cd /d "%~dp0"

where py >nul 2>nul
if errorlevel 1 (
echo 未检测到 Python。
echo 请从 https://www.python.org/downloads/ 安装 Python 3.11。
echo 安装时请勾选 Add Python to PATH。
pause
exit /b 1
)

if not exist .venv (
py -3.11 -m venv .venv
)

call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
pause
