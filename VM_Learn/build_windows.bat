@echo off
chcp 65001 >nul
cd /d "%~dp0"

where py >nul 2>nul
if errorlevel 1 (
echo 未检测到 Python 3.11。
pause
exit /b 1
)

if not exist .venv (
py -3.11 -m venv .venv
)

call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt

if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

pyinstaller VM-Learn.spec --noconfirm --clean

if errorlevel 1 (
echo 打包失败。
pause
exit /b 1
)

echo.
echo 打包成功：
echo %cd%\dist\VM-Learn\VM-Learn.exe
pause
