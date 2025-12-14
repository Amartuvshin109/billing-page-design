#!/bin/bash

clear

echo ""
echo "╔════════════════════════════════════════════════╗"
echo "║   🚀 Asterisk Billing System - Flask Server   ║"
echo "╚════════════════════════════════════════════════╝"
echo ""

# Change to script directory
cd "$(dirname "$0")"

# Detect Python command
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
    PIP_CMD="pip3"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
    PIP_CMD="pip"
else
    echo "❌ Python олдсонгүй! Python 3.8+ суулгана уу."
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "[1/4] 📦 Virtual environment үүсгэж байна..."
    $PYTHON_CMD -m venv venv
    if [ $? -ne 0 ]; then
        echo "❌ Virtual environment үүсгэж чадсангүй!"
        echo "python3-venv package суулгана уу: sudo apt install python3-venv"
        exit 1
    fi
    echo "✅ Virtual environment амжилттай үүсгэгдлээ!"
    echo ""
fi

# Activate virtual environment
echo "[2/4] 🔧 Virtual environment идэвхжүүлж байна..."
source venv/bin/activate
if [ $? -ne 0 ]; then
    echo "⚠️ Virtual environment идэвхжүүлж чадсангүй, system Python ашиглана."
fi

# Install/Update dependencies
echo "[3/4] 📥 Dependencies шалгаж байна..."
$PIP_CMD install -q -r requirements.txt
if [ $? -ne 0 ]; then
    echo "❌ Dependencies суулгаж чадсангүй!"
    exit 1
fi
echo "✅ Бүх dependencies суугаа!"
echo ""

# Start Flask server
echo "[4/4] 🌐 Flask server эхлүүлж байна..."
echo ""
echo "┌────────────────────────────────────────────────┐"
echo "│                                                │"
echo "│  ✅ Сервер эхэлсэн!                            │"
echo "│                                                │"
echo "│  🌐 Browser дээр нээх:                         │"
echo "│     http://localhost:5000/login                │"
echo "│                                                │"
echo "│  🛑 Зогсоох: Ctrl + C                          │"
echo "│                                                │"
echo "└────────────────────────────────────────────────┘"
echo ""

$PYTHON_CMD app.py

# If server stopped
echo ""
echo "🛑 Сервер зогссон."
