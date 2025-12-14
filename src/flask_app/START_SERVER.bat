@echo off
chcp 65001 >nul
cls

echo.
echo ╔════════════════════════════════════════════════╗
echo ║   🚀 Asterisk Billing System - Flask Server   ║
echo ╚════════════════════════════════════════════════╝
echo.

cd /d "%~dp0"

REM Check if virtual environment exists
if not exist "venv\" (
    echo [1/4] 📦 Virtual environment үүсгэж байна...
    python -m venv venv
    if errorlevel 1 (
        echo ❌ Virtual environment үүсгэж чадсангүй!
        echo Python суусан эсэхийг шалгаарай.
        pause
        exit /b 1
    )
    echo ✅ Virtual environment амжилттай үүсгэгдлээ!
    echo.
)

REM Activate virtual environment
echo [2/4] 🔧 Virtual environment идэвхжүүлж байна...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ⚠️ Virtual environment идэвхжүүлж чадсангүй, system Python ашиглана.
)

REM Install/Update dependencies
echo [3/4] 📥 Dependencies шалгаж байна...
pip install -q -r requirements.txt
if errorlevel 1 (
    echo ❌ Dependencies суулгаж чадсангүй!
    pause
    exit /b 1
)
echo ✅ Бүх dependencies суугаа!
echo.

REM Start Flask server
echo [4/4] 🌐 Flask server эхлүүлж байна...
echo.
echo ┌────────────────────────────────────────────────┐
echo │                                                │
echo │  ✅ Сервер эхэлсэн!                            │
echo │                                                │
echo │  🌐 Browser дээр нээх:                         │
echo │     http://localhost:5000/login                │
echo │                                                │
echo │  🛑 Зогсоох: Ctrl + C                          │
echo │                                                │
echo └────────────────────────────────────────────────┘
echo.

python app.py

REM If server stopped
echo.
echo 🛑 Сервер зогссон.
pause
