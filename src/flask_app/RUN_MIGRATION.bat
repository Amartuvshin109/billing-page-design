@echo off
chcp 65001 >nul
cls

echo.
echo ╔════════════════════════════════════════════════╗
echo ║      🔧 OAuth Fields Migration - MySQL        ║
echo ╚════════════════════════════════════════════════╝
echo.

cd /d "%~dp0"

echo [INFO] Migration файл: migrations/add_oauth_fields.sql
echo.

REM Check if migration file exists
if not exist "migrations\add_oauth_fields.sql" (
    echo ❌ Migration файл олдсонгүй!
    echo Байршил: %~dp0migrations\add_oauth_fields.sql
    pause
    exit /b 1
)

echo 📋 MySQL credentials:
echo    User: root
echo    Password: 1234
echo    Database: billing_db
echo.

set /p CONFIRM="✅ Migration ажиллуулах уу? (Y/N): "
if /i not "%CONFIRM%"=="Y" (
    echo ❌ Цуцлагдлаа.
    pause
    exit /b 0
)

echo.
echo [1/2] 🔌 MySQL холболт шалгаж байна...
mysql -u root -p1234 -e "SELECT 'MySQL холбогдсон!' AS status;" 2>nul
if errorlevel 1 (
    echo.
    echo ❌ MySQL холбогдож чадсангүй!
    echo.
    echo Шалгах зүйлс:
    echo   1. MySQL server ажиллаж байгаа эсэх
    echo   2. Root нууц үг "1234" зөв эсэх
    echo.
    echo Хэрвээ нууц үг өөр бол дараах command ашиглана уу:
    echo   mysql -u root -p ^< migrations\add_oauth_fields.sql
    echo.
    pause
    exit /b 1
)

echo ✅ MySQL амжилттай холбогдлоо!
echo.

echo [2/2] 🚀 Migration ажиллуулж байна...
echo.

mysql -u root -p1234 < migrations\add_oauth_fields.sql

if errorlevel 1 (
    echo.
    echo ❌ Migration алдаатай!
    echo.
    pause
    exit /b 1
)

echo.
echo ╔════════════════════════════════════════════════╗
echo ║                                                ║
echo ║   ✅ Migration амжилттай хийгдлээ!             ║
echo ║                                                ║
echo ║   OAuth fields нэмэгдсэн:                      ║
echo ║   • oauth_provider                             ║
echo ║   • oauth_id                                   ║
echo ║   • avatar_url                                 ║
echo ║                                                ║
echo ╚════════════════════════════════════════════════╝
echo.

echo 📊 Талбаруудыг шалгах:
echo.
mysql -u root -p1234 billing_db -e "SELECT COLUMN_NAME, COLUMN_TYPE, IS_NULLABLE FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME='users' AND COLUMN_NAME IN ('oauth_provider','oauth_id','avatar_url');"

echo.
echo 🎉 Одоо Flask server ажиллуулж болно!
echo    Команд: python app.py
echo.

pause
