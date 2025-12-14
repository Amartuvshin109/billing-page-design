# 🚀 Asterisk Billing System - Quick Start Guide

> **Монгол хэл дээрх хурдан эхлүүлэх заавар**

---

## 📋 Шаардлагатай зүйлс

✅ Python 3.8+  
✅ MySQL Server (эсвэл XAMPP)  
✅ pip (Python package manager)

---

## ⚡ 5 Алхамд систем ажиллуулах

### **Алхам 1️⃣: flask_app folder руу орох**

```bash
cd flask_app
```

---

### **Алхам 2️⃣: Python packages суулгах**

```bash
pip install -r requirements.txt
```

**Хэрвээ алдаа гарвал Windows дээр:**
```bash
python -m pip install -r requirements.txt
```

**Mac/Linux дээр:**
```bash
pip3 install -r requirements.txt
```

---

### **Алхам 3️⃣: MySQL Database эхлүүлэх**

#### Option A: XAMPP ашиглаж байвал
1. XAMPP Control Panel нээ
2. Apache болон MySQL START дар
3. MySQL-ийн хажуугийн "Admin" дар (phpMyAdmin нээгдэнэ)

#### Option B: Command line ашиглаж байвал
```bash
# MySQL service эхлүүлэх (Windows)
net start mysql

# Mac/Linux
sudo systemctl start mysql
```

---

### **Алхам 4️⃣: Database migration ажиллуулах**

**АНХААРУУЛГА:** Энэ migration нь аль хэдийн ажилласан байвал алдаа гаргахгүй - automatically шалгадаг!

```bash
mysql -u root -p1234 < migrations/add_oauth_fields.sql
```

**Хэрвээ таны MySQL нууц үг өөр бол:**
```bash
mysql -u root -p < migrations/add_oauth_fields.sql
# (Enter дарснаар нууц үг асуух болно)
```

**✅ Амжилттай бол:**
```
✅ OAuth fields migration бэлэн!
```

**⚠️ Хэрвээ алдаа гарвал:**
- `billing_db` database байгаа эсэхийг шалгаарай
- MySQL root нууц үгээ зөв оруулсан эсэхийг шалгаарай

---

### **Алхам 5️⃣: Flask server эхлүүлэх**

```bash
python app.py
```

**✅ Амжилттай бол харагдах хариу:**
```
* Running on http://127.0.0.1:5000
* Running on http://localhost:5000
```

---

## 🌐 Системд нэвтрэх

### 1️⃣ Browser дээр энэ хаягийг нээ:

```
http://localhost:5000/login
```

### 2️⃣ Нэвтрэх сонголтууд:

#### **Option A: Google Sign In** (Санал болгох)
- 🟦 "Sign in with Google" товч дарна
- Google account сонгоно
- Автоматаар нэвтэрч, **5000₮ welcome bonus** авна! 🎁

#### **Option B: Утасны дугаараар**
- Утасны дугаар: `99887766`
- Нууц үг: `password123`

---

## 🔧 Анхны тохиргоо шалгах

### Database байгаа эсэх шалгах:

```bash
mysql -u root -p1234 -e "SHOW DATABASES;"
```

Та дараах database-ийг харах ёстой:
```
billing_db
```

### Users table шалгах:

```bash
mysql -u root -p1234 billing_db -e "DESCRIBE users;"
```

OAuth талбарууд харагдах ёстой:
- `oauth_provider`
- `oauth_id`
- `avatar_url`

---

## 🎯 Google OAuth тохиргоо (Optional)

Google Sign In ажиллуулахын тулд:

### 1️⃣ Google Cloud Console дээр тохируулах:

**Redirect URI нэмэх:**
```
http://localhost:5000/oauth/google/callback
```

**Authorized JavaScript origins:**
```
http://localhost:5000
```

### 2️⃣ Credentials аль хэдийн тохируулагдсан:

**📁 `.env` файлд:**
```
GOOGLE_CLIENT_ID=1006703518768-gb5o569kji4je6c2goaae51efa5kg16a.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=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
```

✅ **Та зүгээр `python app.py` ажиллуулбал Google OAuth автоматаар ажиллана!**

---

## 📱 Dashboard Features

Нэвтэрсний дараа харагдах зүйлс:

### 🏠 Dashboard Page
- 💰 Balance (үлдэгдэл)
- 📞 Call History (дуудлагын түүх)
- 📨 SMS Usage (SMS хэрэглээ)
- 📊 Monthly Bills (сарын тооцоо)

### 👤 Profile Modal
- ⚙️ Account төрөл (PREPAID эсвэл POSTPAID)
- 🔄 Balance нэмэх
- 🌐 Google profile picture (OAuth хэрэглэгчдэд)

---

## ⚠️ Түгээмэл алдаанууд

### 1. `ModuleNotFoundError: No module named 'flask'`

**Шийдэл:**
```bash
pip install -r requirements.txt
```

### 2. `Access denied for user 'root'@'localhost'`

**Шийдэл:**
- MySQL root нууц үгээ шалгаарай
- `config.py` файлд зөв нууц үг бичсэн эсэхийг шалгаарай

### 3. `ERROR 1146: Table 'billing_db.users' doesn't exist`

**Шийдэл:**
```bash
# Database үүсгэх
mysql -u root -p1234 -e "CREATE DATABASE billing_db;"

# Migrations ажиллуулах
mysql -u root -p1234 < migrations/001_alter_users_table.sql
mysql -u root -p1234 < migrations/add_oauth_fields.sql
```

### 4. Google Sign In ажиллахгүй байна

**Шалгах зүйлс:**
1. `.env` файл байгаа эсэх
2. Google Cloud Console дээр redirect URI зөв эсэх
3. Credentials дуусаагүй эсэх

---

## 🎉 Амжилттай!

Одоо та дараах зүйлсийг хийж чадна:

✅ Google эсвэл утасны дугаараар нэвтрэх  
✅ Balance харах/нэмэх  
✅ Call history үзэх  
✅ SMS хэрэглээ хянах  
✅ Monthly bills үзэх  
✅ Profile засварлах  

---

## 📚 Дэлгэрэнгүй заавар

- 📖 [DATABASE_GUIDE.md](DATABASE_GUIDE.md) - Database тохиргоо
- 📖 [GOOGLE_OAUTH_GUIDE.md](GOOGLE_OAUTH_GUIDE.md) - Google OAuth заавар
- 📖 [BALANCE_UPDATE_GUIDE.md](BALANCE_UPDATE_GUIDE.md) - Balance update mechanism

---

## 🆘 Тусламж хэрэгтэй бол

Алдаа гарсан бол:

1. Terminal дээрх алдааны мэссэжийг бүтнээр нь харуулаарай
2. Ямар алхам дээр алдаа гарсаныг тэмдэглээрэй
3. Database байгаа эсэхийг шалгаарай

**Системийн статус шалгах:**
```bash
python check_system.py
```

---

**Сайн ашиглаарай! 🎊**
