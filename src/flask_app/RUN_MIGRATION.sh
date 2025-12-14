#!/bin/bash

clear

echo ""
echo "╔════════════════════════════════════════════════╗"
echo "║      🔧 OAuth Fields Migration - MySQL        ║"
echo "╚════════════════════════════════════════════════╝"
echo ""

# Change to script directory
cd "$(dirname "$0")"

echo "[INFO] Migration файл: migrations/add_oauth_fields.sql"
echo ""

# Check if migration file exists
if [ ! -f "migrations/add_oauth_fields.sql" ]; then
    echo "❌ Migration файл олдсонгүй!"
    echo "Байршил: $(pwd)/migrations/add_oauth_fields.sql"
    exit 1
fi

echo "📋 MySQL credentials:"
echo "   User: root"
echo "   Password: 1234"
echo "   Database: billing_db"
echo ""

read -p "✅ Migration ажиллуулах уу? (y/N): " CONFIRM
if [[ ! "$CONFIRM" =~ ^[Yy]$ ]]; then
    echo "❌ Цуцлагдлаа."
    exit 0
fi

echo ""
echo "[1/2] 🔌 MySQL холболт шалгаж байна..."

# Test MySQL connection
mysql -u root -p1234 -e "SELECT 'MySQL холбогдсон!' AS status;" 2>/dev/null

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ MySQL холбогдож чадсангүй!"
    echo ""
    echo "Шалгах зүйлс:"
    echo "  1. MySQL server ажиллаж байгаа эсэх"
    echo "  2. Root нууц үг '1234' зөв эсэх"
    echo ""
    echo "Хэрвээ нууц үг өөр бол дараах command ашиглана уу:"
    echo "  mysql -u root -p < migrations/add_oauth_fields.sql"
    echo ""
    exit 1
fi

echo "✅ MySQL амжилттай холбогдлоо!"
echo ""

echo "[2/2] 🚀 Migration ажиллуулж байна..."
echo ""

mysql -u root -p1234 < migrations/add_oauth_fields.sql

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ Migration алдаатай!"
    echo ""
    exit 1
fi

echo ""
echo "╔════════════════════════════════════════════════╗"
echo "║                                                ║"
echo "║   ✅ Migration амжилттай хийгдлээ!             ║"
echo "║                                                ║"
echo "║   OAuth fields нэмэгдсэн:                      ║"
echo "║   • oauth_provider                             ║"
echo "║   • oauth_id                                   ║"
echo "║   • avatar_url                                 ║"
echo "║                                                ║"
echo "╚════════════════════════════════════════════════╝"
echo ""

echo "📊 Талбаруудыг шалгах:"
echo ""
mysql -u root -p1234 billing_db -e "SELECT COLUMN_NAME, COLUMN_TYPE, IS_NULLABLE FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME='users' AND COLUMN_NAME IN ('oauth_provider','oauth_id','avatar_url');"

echo ""
echo "🎉 Одоо Flask server ажиллуулж болно!"
echo "   Команд: python app.py"
echo ""
