# 🚀 Asterisk Billing - Flask + MySQL Quick Start

## Хурдан эхлүүлэх (10 минут!)

---

## ✅ Шаардлага

- ✅ Python 3.7+
- ✅ MySQL Server (XAMPP/WAMP/MAMP)
- ✅ phpMyAdmin
- ✅ `billing_db` database

---

## 📋 АЛХАМ 1: Folder руу орох

```bash
cd flask_app
```

---

## 📦 АЛХАМ 2: Dependencies суулгах

```bash
pip install -r requirements.txt
```

**Суулгагдах packages:**
- Flask
- Flask-SQLAlchemy
- PyMySQL
- Flask-Bcrypt

---

## 🗄️ АЛХАМ 3: Database бэлтгэх

### 3.1: MySQL эхлүүлэх

XAMPP/WAMP Control Panel:
- ✅ Apache Start
- ✅ MySQL Start

### 3.2: Database шалгах

phpMyAdmin нээх: `http://localhost/phpmyadmin`

`billing_db` database байгаа эсэхийг шалгах.

### 3.3: Migration ажиллуулах

```bash
python database_setup.py
```

Энэ нь:
- ✅ `users` хүснэгтэд багана нэмнэ
- ✅ `monthly_bills` хүснэгт үүсгэнэ
- ✅ **Google OAuth 2.0** талбарууд нэмэгдэнэ ⭐ ШИНЭ!

> 💡 **Дэлгэрэнгүй:** Migration талаар дэлгэрэнгүй мэдээлэл `MIGRATION_GUIDE.md` файлд байна

### 3.4: Тест өгөгдөл нэмэх

```bash
python seed_data.py
```

Энэ нь:
- ✅ 2 хэрэглэгч
- ✅ Дуудлагын түүх
- ✅ SMS түүх
- ✅ Цэнэглэлтийн түүх

---

## ▶️ АЛХАМ 4: Flask сервер ажиллуулах

```bash
python app.py
```

**Амжилттай эхэлбэл:**
```
✅ Database tables амжилттай үүсгэгдлээ!
 * Running on http://127.0.0.1:5000
```

---

## 🌐 АЛХАМ 5: Browser нээх

```
http://localhost:5000
```

---

## 🔐 АЛХАМ 6: Нэвтрэх

### Хувилбар 1: Тест данс (Утас + Нууц үг)

#### PREPAID данс:
```
Утас: 77112233
Password: 77112233
```

#### POSTPAID данс:
```
Утас: 77110077
Password: 77110077
```

### Хувилбар 2: Google OAuth 2.0 ⭐ ШИНЭ!

**Эхний удаа Google-ээр нэвтрэх:**

1. Login хуудас дээр "Continue with Google 🚀" дарна
2. Google account сонгоно
3. **OAuth Setup хуудас** нээгдэнэ:
   - 📱 **Утасны дугаар сонгох:**
     - 5 санал болгосон дугаараас сонгох
     - ЭСВЭЛ өөрөө 8 оронтой дугаар оруулах
   - 🔐 **Нууц үг зохиох:**
     - Хамгийн багадаа 6 тэмдэгт
     - Харах/нуух toggle байна 👁️
   - 💳 **Багц сонгох:**
     - 💰 PREPAID (Урьдчилсан төлбөрт)
     - 📅 POSTPAID (Дараа төлбөрт)
4. "Бүртгэл дуусгах" дарна
5. ✅ **5,000₮ Welcome Bonus** автоматаар олгогдоно!
6. Dashboard-руу шууд ордог

**Дахин нэвтрэх:**
- Google OAuth эсвэл утасны дугаар + нууц үг ашиглана

---

## ✨ Боломжууд

### 🔐 Нэвтрэх систем
✅ **Утас + Нууц үг** нэвтрэх (традицион)  
✅ **Google OAuth 2.0** нэвтрэх ⭐ ШИНЭ!  
✅ **Password hashing** (bcrypt)  
✅ **Session management** (Flask)  
✅ **OAuth Setup flow** - Анхны нэвтрэлтэд утас/багц сонгох  

### 📊 Database (MySQL)
✅ **5 хүснэгт:**
  - users (Google OAuth талбартай)
  - call_cdr
  - sms_cdr
  - topup_logs
  - monthly_bills

### 🎨 Dashboard Features
✅ **Header:**
  - Profile зураг (Google avatar эсвэл initials)
  - Хэрэглэгчийн нэр
  - Утасны дугаар

✅ **Stats карт:**
  - Үлдэгдэл/Зарцуулалт
  - PREPAID/POSTPAID төрлөөс хамаарна

✅ **History Tabs:**
  - 📞 Дуудлагын түүх
  - 💬 SMS түүх
  - 💰 Цэнэглэлтийн түүх
  - 📅 Сарын төлбөр (POSTPAID)

✅ **User Menu:**
  - 👤 Хэрэглэгчийн мэдээлэл (Profile Modal)
  - ✏️ Мэдээлэл засах ⭐ ШИНЭ!
  - 🔄 Багц солих (PREPAID ↔ POSTPAID) ⭐ ШИНЭ!
  - 💳 Төлбөрийн мэдээлэл
  - 🚪 Гарах

### 🌐 UI Features
✅ Харанхуй/Гэрэл сэдэв  
✅ Монгол/Англи хэл  
✅ Glassmorphism дизайн  
✅ Зөөлөн гэрэлтэх товчлуур  
✅ 16-20px дугуй булан  
✅ Responsive design  
✅ Premium харагдах UI

---

## 🛠️ Database Configuration

`config.py` файл дотор:

```python
MYSQL_HOST = 'localhost'
MYSQL_PORT = 3306
MYSQL_USER = 'root'
MYSQL_PASSWORD = '1234'    # ⬅️ Энийг өөрчил
MYSQL_DB = 'billing_db'
```

### Google OAuth 2.0 тохиргоо:

**`.env` файл үүсгэх** (flask_app folder дотор):

```bash
GOOGLE_CLIENT_ID=your_google_client_id_here
GOOGLE_CLIENT_SECRET=your_google_client_secret_here
SECRET_KEY=your_random_secret_key_here
```

**Google Cloud Console тохиргоо:**
1. https://console.cloud.google.com руу орох
2. Шинэ project үүсгэх эсвэл сонгох
3. "APIs & Services" → "Credentials"
4. "Create Credentials" → "OAuth 2.0 Client ID"
5. Application type: "Web application"
6. Authorized redirect URIs:
   ```
   http://localhost:5000/oauth/callback
   http://127.0.0.1:5000/oauth/callback
   ```
7. Client ID болон Client Secret хуулж `.env` файлд хийх

---

## 📁 Файлын бүтэц

```
flask_app/
├── app.py                      ← Flask backend (MySQL + OAuth)
├── config.py                   ← Database configuration
├── models.py                   ← SQLAlchemy ORM models
├── requirements.txt            ← Python dependencies
├── database_setup.py           ← Migration script
├── seed_data.py                ← Test data script
├── .env                        ← Environment variables (Git ignore!) ⭐ ШИНЭ!
│
├── migrations/                 ← SQL migration files
│   ├── 001_alter_users_table.sql
│   └── 002_create_monthly_bills.sql
│
├── templates/                  ← HTML templates
│   ├── base.html
│   ├── landing.html
│   ├── login.html
│   ├── oauth_setup.html       ← OAuth setup page ⭐ ШИНЭ!
│   └── dashboard.html
│
└── static/js/                  ← JavaScript
    ├── translations.js
    ├── snowfall.js
    └── dashboard.js            ← Modal functions, API calls
```

---

## 🎯 Шинэ функцүүд (v2.0)

### ✏️ Profile засварлах:
- ✅ Нэр өөрчлөх
- ✅ Email засах
- ✅ Profile зураг upload (5MB max)
- ✅ API: `POST /api/update-profile`

### 🔄 Багц солих:
- ✅ PREPAID → POSTPAID (50,000₮ credit limit)
- ✅ POSTPAID → PREPAID (үлдэгдэл хянах)
- ✅ API: `POST /api/switch-plan`

### 📱 Dashboard Header:
- ✅ Google profile зураг эсвэл initials
- ✅ Хэрэглэгчийн нэр
- ✅ Утасны дугаар
- ✅ User menu (Profile засах, Багц солих, Төлбөр, Гарах)

---

## ⚠️ Асуудал гарвал

### 1️⃣ "No module named 'pymysql'"
```bash
pip install PyMySQL
```

### 2️⃣ "Can't connect to MySQL"
- XAMPP/WAMP MySQL эхэлсэн эсэхийг шалгах
- Password зөв эсэхийг `config.py` дотор шалгах

### 3️⃣ "Table doesn't exist"
```bash
python database_setup.py  # Migration дахин ажиллуулах
```

### 4️⃣ Port 5000 эзэлсэн бол
`app.py` сүүлийн мөр:
```python
app.run(debug=True, port=8000)
```

### 5️⃣ Google OAuth ажиллахгүй бол ⭐ ШИНЭ!
- `.env` файл байгаа эсэхийг шалгах
- `GOOGLE_CLIENT_ID` болон `GOOGLE_CLIENT_SECRET` зөв эсэхийг шалгах
- Google Cloud Console redirect URIs зөв тохируулсан эсэхийг шалгах

### 6️⃣ "No module named 'google.oauth2'"
```bash
pip install google-auth google-auth-oauthlib google-auth-httplib2
```

---

## 📚 Дэлгэрэнгүй заавар

- **MIGRATION_GUIDE.md** - Google OAuth 2.0 migration заавар ⭐ ШИНЭ!
- **DATABASE_GUIDE.md** - MySQL холбох дэлгэрэнгүй заавар
- **INSTALLATION_GUIDE_MN.md** - Бүрэн суулгах заавар
- **TEST_CHECKLIST.md** - Бүх функц шалгах checklist
- **BALANCE_UPDATE_GUIDE.md** - Үлдэгдэл тооцоолох механизм
- **CHANGELOG.md** - v2.0 өөрчлөлтүүд

---

## 🎯 Дараагийн алхмууд

1. ✅ **Google OAuth тохируулах:**
   - `.env` файл үүсгэх
   - Google Cloud Console дээр credentials авах
   - Redirect URIs тохируулах

2. ✅ **Өөрийн өгөгдлөө нэмэх:**
   ```bash
   python seed_data.py  # Засварлаад дахин ажиллуулах
   ```

3. ✅ **Profile features туршах:**
   - Profile зураг upload хийх
   - Нэр/email өөрчлөх
   - Багц солих (PREPAID ↔ POSTPAID)

4. ✅ **Production deployment:**
   - Gunicorn ашиглах
   - Docker container үүсгэх
   - HTTPS тохируулах
   - Environment variables аюулгүй хадгалах

---

## 🔒 Аюулгүй байдал

⚠️ **Production-д заавал хийх:**
- ✅ `.env` файлыг `.gitignore` дотор нэмэх
- ✅ `SECRET_KEY` санамсаргүй утга үүсгэх (32+ тэмдэгт)
- ✅ HTTPS ашиглах
- ✅ Database нууц үгийг environment variable-д байлгах
- ✅ OAuth credentials хамгаалах
- ✅ CORS тохиргоо зөв хийх

---

## 🆕 v2.0 Шинэчлэлтүүд

### Нэмэгдсэн:
- ✅ Google OAuth 2.0 нэвтрэх систем
- ✅ OAuth Setup page (утас/багц сонгох)
- ✅ Profile засварлах modal
- ✅ Багц солих feature
- ✅ Avatar upload функц
- ✅ Dashboard header-д profile зураг
- ✅ Password харах/нуух toggle (login page)
- ✅ 3 шинэ API endpoint

### Устгасан:
- ❌ Demo account цонх (login page)

### Өөрчлөгдсөн:
- ♻️ Dashboard header дизайн (profile зураг + нэр)
- ♻️ User menu items (5 цонх болсон)
- ♻️ Database schema (Google OAuth талбарууд)

---

**Бэлэн! Asterisk Billing System v2.0 амжилттай ажиллаж байна! 🎉**

**Нэвтрэх:**
- 📞 Утас + Нууц үг: 77112233 / 77112233 эсвэл 77110077 / 77110077
- 🚀 Google OAuth: "Continue with Google" дарах