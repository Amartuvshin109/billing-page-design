@echo off
REM ============================================
REM Asterisk Billing System - Quick Start Script (Windows)
REM ============================================

echo.
echo ========================================================================
echo   ASTERISK BILLING SYSTEM v2.0
echo ========================================================================
echo.

REM Check if .env exists
if not exist .env (
    echo [WARNING] .env файл олдсонгүй!
    echo.
    echo Үүсгэж байна...
    copy .env.example .env
    echo [OK] .env файл үүсгэгдлээ!
    echo.
    echo [INFO] Дараагийн алхам:
    echo    1. .env файл нээх
    echo    2. GOOGLE_CLIENT_ID болон GOOGLE_CLIENT_SECRET засах
    echo    3. start.bat дахин ажиллуулах
    echo.
    echo ========================================================================
    pause
    exit /b
)

REM Check if MySQL is running
echo [INFO] MySQL Server шалгаж байна...
netstat -an | findstr :3306 >nul
if %errorlevel% equ 0 (
    echo [OK] MySQL Server ажиллаж байна!
) else (
    echo [ERROR] MySQL Server ажиллахгүй байна!
    echo.
    echo [INFO] Шалгах:
    echo    1. XAMPP/WAMP Control Panel нээх
    echo    2. MySQL "Start" дарах
    echo.
    echo ========================================================================
    pause
    exit /b
)

echo.
echo ========================================================================
echo   Flask сервер эхэлж байна...
echo ========================================================================
echo.

REM Start Flask
python app.py

pause
