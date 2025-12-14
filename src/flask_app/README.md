# 🌟 Asterisk Billing System v2.0

> **Premium веб dashboard** телеком төлбөр тооцоо, дуудлагын түүх, SMS хэрэглээ удирдлагад зориулсан Flask + MySQL систем

<div align="center">

![Version](https://img.shields.io/badge/version-2.0.0-blue)
![Python](https://img.shields.io/badge/python-3.7+-green)
![Flask](https://img.shields.io/badge/flask-3.0.0-red)
![MySQL](https://img.shields.io/badge/mysql-8.0+-orange)
![License](https://img.shields.io/badge/license-MIT-purple)

</div>

---

## ✨ Онцлог шинж чанарууд

### 🔐 Нэвтрэх систем
- ✅ **Утас + Нууц үг** нэвтрэх (bcrypt hashing)
- ✅ **Google OAuth 2.0** нэвтрэх ⭐ ШИНЭ!
- ✅ OAuth Setup flow (анхны нэвтрэлт)
- ✅ Password харах/нуух toggle
- ✅ Session management

### 💳 Данс төрөл
- 💰 **PREPAID** (Урьдчилсан төлбөрт)
  - Үлдэгдэл хянах
  - Цэнэглэх түүх
  - Үлдэгдэл сөрөг болох боломжгүй
  
- 📅 **POSTPAID** (Дараа төлбөрт)
  - Credit limit (зээлийн хязгаар)
  - Сарын зарцуулалт
  - Сарын төлбөр хянах

### 📊 Dashboard функцүүд
- 📞 **Дуудлагын түүх** (CDR)
- 💬 **SMS түүх**
- 💰 **Цэнэглэлтийн түүх**
- 📅 **Сарын төлбөр** (POSTPAID)
- 👤 **Profile засварлах** ⭐ ШИНЭ!
- 🔄 **Багц солих** (PREPAID ↔ POSTPAID) ⭐ ШИНЭ!

### 🎨 UI дизайн
- 🌙 Харанхуй сэдэв (glassmorphism)
- 💎 Premium харагдах дизайн
- 🎭 Зөөлөн гэрэлтэх товчлуур
- 📱 Responsive (desktop + mobile)
- 🌐 Монгол/Англи хэл
- 🎄 Цасны дүрс эффект

---

## 🚀 Хурдан эхлүүлэх

### Шаардлага
- Python 3.7+
- MySQL Server (XAMPP/WAMP/MAMP)
- phpMyAdmin

### Суулгах

```bash
# 1. Folder руу орох
cd flask_app

# 2. Dependencies суулгах
pip install -r requirements.txt

# 3. Database бэлтгэх
python database_setup.py

# 4. Тест өгөгдөл нэмэх (optional)
python seed_data.py

# 5. .env файл үүсгэх
cp .env.example .env
# Дараа нь .env файл засаад Google OAuth credentials оруулах

# 6. Flask сервер эхлүүлэх
python app.py
```

### Нэвтрэх

**Тест данс:**
```
PREPAID:  77112233 / 77112233
POSTPAID: 77110077 / 77110077
```

**Google OAuth:**
- Login page дээр "Continue with Google 🚀" дарах
- 5,000₮ welcome bonus автоматаар олгогдоно!

---

## 📚 Баримт бичгүүд

| Файл | Тайлбар |
|------|---------|
| **QUICK_START.md** | ⚡ Хурдан эхлүүлэх заавар (10 минут) |
| **MIGRATION_GUIDE.md** | 📦 Database migration дэлгэрэнгүй заавар ⭐ ШИНЭ! |
| **DATABASE_GUIDE.md** | 🗄️ MySQL холбох, тохируулах заавар |
| **INSTALLATION_GUIDE_MN.md** | 🛠️ Бүрэн суулгах заавар |
| **TEST_CHECKLIST.md** | ✅ Бүх функц шалгах checklist |
| **BALANCE_UPDATE_GUIDE.md** | 💰 Үлдэгдэл тооцоолох механизм |
| **CHANGELOG.md** | 📝 v2.0 өөрчлөлтүүдийн түүх |

---

## 🏗️ Архитектур

```
Asterisk Billing System v2.0
│
├── Frontend
│   ├── Jinja2 Templates (Flask)
│   ├── Vanilla JavaScript
│   └── Tailwind-like CSS (Custom)
│
├── Backend
│   ├── Flask 3.0.0
│   ├── SQLAlchemy ORM
│   ├── Bcrypt (Password hashing)
│   └── Google OAuth 2.0
│
├── Database
│   ├── MySQL 8.0+
│   ├── 5 tables
│   └── Triggers (Auto balance update)
│
└── Features
    ├── Session management
    ├── Profile edit + Avatar upload
    ├── Plan switching
    └── Real-time balance calculation
```

---

## 📁 Файлын бүтэц

```
flask_app/
├── app.py                      # Flask backend
├── config.py                   # Database config
├── models.py                   # SQLAlchemy models
├── requirements.txt            # Dependencies
├── database_setup.py           # Migration script
├── seed_data.py                # Test data
├── .env.example                # Environment variables template
├── .gitignore                  # Git ignore
│
├── migrations/                 # SQL migration files
│   ├── 001_alter_users_table.sql
│   ├── 002_create_monthly_bills.sql
│   ├── 003_create_balance_triggers.sql
│   └── add_oauth_fields.sql   # OAuth 2.0 migration ⭐
│
├── templates/                  # Jinja2 templates
│   ├── base.html              # Base layout
│   ├── landing.html           # Landing page
│   ├── login.html             # Login page
│   ├── oauth_setup.html       # OAuth setup ⭐
│   └── dashboard.html         # Main dashboard
│
├── static/
│   ├── js/
│   │   ├── translations.js    # i18n (MN/EN)
│   │   ├── snowfall.js        # Snow effect
│   │   └── dashboard.js       # Modals, API calls
│   └── ...
│
└── docs/                       # Documentation
    ├── QUICK_START.md
    ├── MIGRATION_GUIDE.md     ⭐ ШИНЭ!
    ├── DATABASE_GUIDE.md
    ├── INSTALLATION_GUIDE_MN.md
    ├── TEST_CHECKLIST.md
    ├── BALANCE_UPDATE_GUIDE.md
    └── CHANGELOG.md
```

---

## 🗄️ Database Schema

### `users` хүснэгт

| Баганын нэр | Төрөл | Тайлбар |
|-------------|-------|---------|
| id | INT | Primary key |
| phone | VARCHAR(20) | Утасны дугаар (unique) |
| password | VARCHAR(255) | bcrypt hash |
| name | VARCHAR(100) | Хэрэглэгчийн нэр |
| email | VARCHAR(100) | И-мэйл |
| type | ENUM | 'PREPAID' / 'POSTPAID' |
| balance | DECIMAL(10,2) | Үлдэгдэл |
| credit_limit | DECIMAL(10,2) | Зээлийн хязгаар (POSTPAID) |
| created_at | TIMESTAMP | Үүсгэсэн огноо |
| **oauth_provider** ⭐ | VARCHAR(20) | 'google', 'facebook', etc. |
| **oauth_id** ⭐ | VARCHAR(255) | OAuth user ID |
| **avatar_url** ⭐ | VARCHAR(500) | Profile зурагийн URL |

### Бусад хүснэгтүүд
- `call_cdr` - Дуудлагын бичлэг
- `sms_cdr` - SMS бичлэг
- `topup_logs` - Цэнэглэлтийн түүх
- `monthly_bills` - Сарын төлбөр (POSTPAID)

---

## 🔧 API Endpoints

### Authentication
- `POST /login` - Утас + нууц үг нэвтрэх
- `GET /oauth/login` - Google OAuth redirect
- `GET /oauth/callback` - OAuth callback
- `POST /oauth/complete-setup` - OAuth setup дуусгах
- `GET /logout` - Гарах

### User Management ⭐ ШИНЭ!
- `POST /api/update-profile` - Profile засварлах
- `POST /api/switch-plan` - Багц солих

### Dashboard
- `GET /dashboard` - Dashboard харуулах
- `POST /topup` - Цэнэглэх (PREPAID)

---

## 🎯 v2.0 Шинэчлэлтүүд

### Нэмэгдсэн
- ✅ Google OAuth 2.0 нэвтрэх
- ✅ OAuth Setup page
- ✅ Profile засварлах modal
- ✅ Avatar upload (5MB max)
- ✅ Багц солих (PREPAID ↔ POSTPAID)
- ✅ Dashboard header profile зураг
- ✅ Password харах/нуух toggle
- ✅ 3 шинэ database талбар
- ✅ 2 шинэ API endpoint
- ✅ Welcome bonus (5,000₮)

### Өөрчлөгдсөн
- ♻️ Dashboard header дизайн
- ♻️ User menu (5 цонх)
- ♻️ Database schema

### Устгасан
- ❌ Demo account цонх (login page)

---

## 🔒 Аюулгүй байдал

- ✅ Password hashing (bcrypt)
- ✅ Session management
- ✅ Google OAuth 2.0
- ✅ `.env` файлд credentials хадгалах
- ✅ SQL injection prevention (SQLAlchemy ORM)
- ✅ XSS protection (Jinja2 auto-escape)

**Production-д заавал:**
- HTTPS ашиглах
- Environment variables нууцлах
- Database нууц үг солих
- CORS зөв тохируулах

---

## ⚠️ Асуудал гарвал

### Нийтлэг асуудлууд

**"Can't connect to MySQL"**
```bash
# XAMPP/WAMP Control Panel дээр MySQL Start дарах
```

**"Table doesn't exist"**
```bash
python database_setup.py  # Migration дахин ажиллуулах
```

**"No module named 'google.oauth2'"**
```bash
pip install google-auth google-auth-oauthlib
```

**Migration асуудал**
- `MIGRATION_GUIDE.md` уншаарай
- Дахин ажиллуулж болно (safe migration)

---

## 📞 Тусламж

- 📖 **Заавар:** `QUICK_START.md` уншаарай
- 🐛 **Асуудал:** GitHub Issues үүсгэх
- 📧 **Холбоо барих:** [your-email@example.com]

---

## 📝 License

MIT License - Чөлөөтэй ашиглаж болно

---

## 🙏 Талархал

- **Flask** - Web framework
- **SQLAlchemy** - ORM
- **Google OAuth 2.0** - Authentication
- **MySQL** - Database
- **Tailwind CSS** - Inspiration for design

---

<div align="center">

**Asterisk Billing System v2.0** 🌟

Монгол хэл дээрх анхны premium телеком billing dashboard

Made with ❤️ in Mongolia 🇲🇳

[Quick Start](QUICK_START.md) • [Migration Guide](MIGRATION_GUIDE.md) • [Changelog](CHANGELOG.md)

</div>
