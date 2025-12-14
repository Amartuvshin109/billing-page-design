#!/bin/bash

# ============================================
# Asterisk Billing System - Quick Start Script
# ============================================

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo ""
echo "========================================================================"
echo -e "${BLUE}🚀 ASTERISK BILLING SYSTEM v2.0${NC}"
echo "========================================================================"
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo -e "${YELLOW}⚠️  .env файл олдсонгүй!${NC}"
    echo ""
    echo "Үүсгэж байна..."
    cp .env.example .env
    echo -e "${GREEN}✅ .env файл үүсгэгдлээ!${NC}"
    echo ""
    echo -e "${YELLOW}📌 Дараагийн алхам:${NC}"
    echo "   1. .env файл нээх"
    echo "   2. GOOGLE_CLIENT_ID болон GOOGLE_CLIENT_SECRET засах"
    echo "   3. python app.py дахин ажиллуулах"
    echo ""
    echo "========================================================================"
    exit 1
fi

# Check if MySQL is running
echo -e "${BLUE}🔍 MySQL Server шалгаж байна...${NC}"

if command -v mysql &> /dev/null; then
    if mysql -u root -p1234 -e "SELECT 1" &> /dev/null; then
        echo -e "${GREEN}✅ MySQL Server ажиллаж байна!${NC}"
    else
        echo -e "${RED}❌ MySQL Server холболт амжилтгүй!${NC}"
        echo ""
        echo -e "${YELLOW}📌 Шалгах:${NC}"
        echo "   1. XAMPP/WAMP MySQL эхэлсэн эсэх"
        echo "   2. .env файл дахь DB_PASSWORD зөв эсэх"
        echo ""
        echo "========================================================================"
        exit 1
    fi
else
    echo -e "${YELLOW}⚠️  mysql command олдсонгүй${NC}"
    echo "   XAMPP/WAMP Control Panel дээр MySQL шалгаарай"
    echo ""
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo ""
    echo -e "${YELLOW}⚠️  Virtual environment олдсонгүй${NC}"
    echo -e "${BLUE}Үүсгэж байна...${NC}"
    python3 -m venv venv
    echo -e "${GREEN}✅ Virtual environment үүсгэгдлээ!${NC}"
fi

# Activate virtual environment
echo ""
echo -e "${BLUE}📦 Virtual environment идэвхжүүлж байна...${NC}"
source venv/bin/activate

# Install dependencies
echo -e "${BLUE}📦 Dependencies шалгаж байна...${NC}"
pip install -q -r requirements.txt
echo -e "${GREEN}✅ Dependencies бэлэн!${NC}"

# Start Flask
echo ""
echo "========================================================================"
echo -e "${GREEN}▶️  Flask сервер эхэлж байна...${NC}"
echo "========================================================================"
echo ""

python app.py
