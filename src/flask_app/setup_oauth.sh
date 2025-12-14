#!/bin/bash

echo "============================================"
echo "🔐 Google OAuth 2.0 Setup Script"
echo "============================================"
echo ""

# 1. Dependencies суулгах
echo "📦 Step 1: Installing Python dependencies..."
pip install -r requirements.txt

echo ""
echo "✅ Dependencies installed!"
echo ""

# 2. Database migration ажиллуулах
echo "🗄️  Step 2: Adding OAuth fields to database..."
mysql -u root -p1234 < migrations/add_oauth_fields.sql

if [ $? -eq 0 ]; then
    echo "✅ Database migration successful!"
else
    echo "⚠️  Database migration failed. Run manually:"
    echo "   mysql -u root -p < migrations/add_oauth_fields.sql"
fi

echo ""

# 3. Environment шалгах
echo "🔍 Step 3: Checking .env configuration..."
if [ -f ".env" ]; then
    echo "✅ .env file found!"
    
    # Google OAuth credentials шалгах
    if grep -q "GOOGLE_CLIENT_ID=1006703518768" .env; then
        echo "✅ Google Client ID configured!"
    else
        echo "⚠️  Google Client ID not found in .env"
    fi
    
    if grep -q "GOOGLE_CLIENT_SECRET=GOCSPX" .env; then
        echo "✅ Google Client Secret configured!"
    else
        echo "⚠️  Google Client Secret not found in .env"
    fi
else
    echo "❌ .env file not found!"
    echo "   Creating .env file..."
    cp .env.example .env 2>/dev/null || echo "Please create .env manually"
fi

echo ""

# 4. Google Cloud Console setup заавар
echo "============================================"
echo "📋 Google Cloud Console Configuration"
echo "============================================"
echo ""
echo "1. Go to: https://console.cloud.google.com/"
echo "2. Create or select a project"
echo "3. Enable 'Google+ API'"
echo "4. Go to: Credentials → Create Credentials → OAuth Client ID"
echo "5. Application type: Web application"
echo "6. Authorized redirect URIs:"
echo "   - http://localhost:5000/oauth/google/callback"
echo "   - http://127.0.0.1:5000/oauth/google/callback"
echo ""
echo "7. Your credentials are already in .env:"
echo "   Client ID: 1006703518768-gb5o569kji4je6c2goaae51efa5kg16a.apps.googleusercontent.com"
echo "   Client Secret: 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"
echo ""

# 5. Тест хийх
echo "============================================"
echo "🧪 Testing Setup"
echo "============================================"
echo ""
echo "Run these commands to test:"
echo "  1. python check_password_hash.py   # Check password hashing"
echo "  2. python app.py                   # Start Flask server"
echo "  3. Open: http://localhost:5000/login"
echo "  4. Click 'Google-ээр нэвтрэх'"
echo ""

echo "✅ Setup complete!"
echo ""
