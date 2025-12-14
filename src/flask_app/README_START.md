# 🚀 Asterisk Billing System - ЭХЛҮҮЛЭХ

> **3 алхамд систем ажиллуулах хурдан заавар**

---

## ⚡ ЯАРАЛТАЙ ЭХЛҮҮЛЭХ

### Windows дээр:

```bash
# 1. Migration ажиллуулах (нэг удаа)
RUN_MIGRATION.bat

# 2. Server эхлүүлэх
START_SERVER.bat
```

### Mac / Linux дээр:

```bash
# 0. Permissions өгөх (нэг удаа)
chmod +x *.sh

# 1. Migration ажиллуулах (нэг удаа)
./RUN_MIGRATION.sh

# 2. Server эхлүүлэх
./START_SERVER.sh
```

### Дараа нь:

```
http://localhost:5000/login
```

---

## 📋 Юу хийдэг вэ?

### 1️⃣ **RUN_MIGRATION** (нэг удаа л ажиллуулна)
- ✅ MySQL холболт шалгана
- ✅ OAuth талбарууд (`oauth_provider`, `oauth_id`, `avatar_url`) нэмнэ
- ✅ Аль хэдийн байвал алгасна (дахин ажиллуулж болно)

### 2️⃣ **START_SERVER** (сервер бүр ажиллуулахад)
- ✅ Virtual environment үүсгэнэ (хэрэгтэй бол)
- ✅ Dependencies автоматаар суулгана
- ✅ Flask server эхлүүлнэ
- ✅ Browser холбоос харуулна

---

## 🎯 Системийн мэдээлэл

### Database:
- **Host:** localhost
- **User:** root
- **Password:** 1234
- **Database:** billing_db

### Google OAuth:
- **Client ID:** 1006703518768-gb5o569kji4je6c2goaae51efa5kg16a.apps.googleusercontent.com
- **Client Secret:** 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
- **Redirect URI:** http://localhost:5000/oauth/google/callback

### Demo хэрэглэгч:
- **Утасны дугаар:** 99887766
- **Нууц үг:** password123

---

## 🔧 Manual setup

Хэрвээ script ажилахгүй бол гараар ажиллуулах:

### 1. Dependencies суулгах:
```bash
cd flask_app
pip install -r requirements.txt
```

### 2. Database migration:
```bash
mysql -u root -p1234 < migrations/add_oauth_fields.sql
```

### 3. Server эхлүүлэх:
```bash
python app.py
```

---

## ⚠️ Түгээмэл алдаанууд

### ❌ "Duplicate column name 'oauth_provider'"

**Тайлбар:** Талбарууд аль хэдийн нэмэгдсэн байна.

**Шийдэл:** Энэ нь хэвийн! Migration файл safe байхаар бичигдсэн - дахин ажиллуулж болно.

---

### ❌ "Access denied for user 'root'@'localhost'"

**Шийдэл:**

1. MySQL нууц үгээ шалгаарай
2. Эсвэл password-ыг асууж суулгах:
```bash
mysql -u root -p < migrations/add_oauth_fields.sql
```

---

### ❌ "Table 'billing_db.users' doesn't exist"

**Шийдэл:**

1. Database үүсгэх:
```bash
mysql -u root -p1234 -e "CREATE DATABASE billing_db;"
```

2. Бүх migrations ажиллуулах:
```bash
mysql -u root -p1234 < migrations/001_alter_users_table.sql
mysql -u root -p1234 < migrations/add_oauth_fields.sql
```

---

### ❌ Flask суугаагүй

**Шийдэл:**
```bash
pip install Flask
# эсвэл
pip install -r requirements.txt
```

---

## 📚 Бусад заавар

| Файл | Агуулга |
|------|---------|
| **START_GUIDE.md** | Дэлгэрэнгүй 5 алхамт заавар |
| **GOOGLE_OAUTH_GUIDE.md** | Google OAuth тохиргоо |
| **DATABASE_GUIDE.md** | Database setup |
| **BALANCE_UPDATE_GUIDE.md** | Balance update mechanism |

---

## 🆘 Тусламж

Системийн статус шалгах:
```bash
python check_system.py
```

Нууц үг hash шалгах:
```bash
python check_password_hash.py
```

---

## ✅ Checklist

Систем бэлэн эсэхийг шалгах:

- [ ] Python 3.8+ суусан
- [ ] MySQL server ажиллаж байна
- [ ] `billing_db` database үүсгэсэн
- [ ] OAuth талбарууд нэмэгдсэн
- [ ] Flask dependencies суусан
- [ ] `.env` файл OAuth credentials агуулна
- [ ] Server эхэлж, `http://localhost:5000` нээгдэнэ

---

## 🎉 Амжилттай ажиллуулаарай!

**Хамгийн хурдан:**

Windows:
```bash
RUN_MIGRATION.bat
START_SERVER.bat
```

Mac/Linux:
```bash
chmod +x *.sh && ./RUN_MIGRATION.sh && ./START_SERVER.sh
```

**Дараа нь:** http://localhost:5000/login 🎊
