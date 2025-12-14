# 📝 Asterisk Billing System - Changelog

## [2.1.0] - 2024-12-14

### 🆕 Шинэ функцүүд

#### CDR Processing System
- ✅ **POSTPAID хэрэглэгчийн credit_limit автомат хасалт**
  - Дуудлага хийх бүрт credit_limit-ээс төлбөр хасагдана
  - SMS илгээх бүрт credit_limit-ээс төлбөр хасагдана
  - Low credit notification (10,000₮ threshold)
- ✅ **PREPAID хэрэглэгчийн balance автомат хасалт**
  - Дуудлага: balance -= charge
  - SMS: balance -= charge
  - Low balance notification (5,000₮ threshold)
- ✅ **CDR API Endpoints** (`cdr_processor.py`)
  - `/api/cdr/call` - Дуудлагын CDR бүртгэх
  - `/api/cdr/sms` - SMS CDR бүртгэх
  - `/api/check-credit` - Үлдэгдэл шалгах (before call/SMS)
  - `process_cdr_batch()` - Bulk CDR processing

#### Asterisk SIP Auto-Creation
- ✅ **Automatic SIP user creation** (`asterisk_sip.py`)
  - Бүртгүүлэх үедээ автоматаар SIP extension үүсгэгдэнэ
  - Secure password generation (16 characters)
  - PJSIP configuration
  - Database-д SIP credentials хадгалагдана
- ✅ **Bash script integration** (`add_sip_user.sh`)
  - `/etc/asterisk/pjsip.conf` засварлалт
  - Asterisk автомат reload
  - Subprocess ашиглан Flask-аас дуудагдана
- ✅ **SIP Management Functions**
  - `create_sip_user()` - SIP user үүсгэх
  - `remove_sip_user()` - SIP user устгах
  - `sip_user_exists()` - Байгаа эсэхийг шалгах
  - `get_sip_user_info()` - SIP user мэдээлэл
  - `list_all_sip_users()` - Бүх SIP users

### 🔧 Өөрчлөлтүүд

#### Database Schema
- ✅ `users` хүснэгтэд `sip_password` талбар нэмэгдсэн (VARCHAR 100)
  - SIP extension password хадгална
  - Auto-generated бөгөөд хэрэглэгч харахгүй

#### App.py
- ✅ `create_asterisk_sip_account()` функц шинэчлэгдсэн
  - Subprocess ашиглан bash script дуудна
  - SIP password database-д хадгална
- ✅ CDR processor import нэмэгдсэн
  - `process_call_cdr, process_sms_cdr, check_user_credit`

### 📊 Төлбөр тооцооллын логик

#### Call Charging
```
Duration: 125 seconds → 3 minutes (ceiling)
Voice price: 60₮/мин
Charge: 3 × 60 = 180₮

PREPAID: balance -= 180₮
POSTPAID: credit_limit -= 180₮
```

#### SMS Charging
```
SMS price: 20₮

PREPAID: balance -= 20₮
POSTPAID: credit_limit -= 20₮
```

### 🔐 Security
- ✅ SIP password: 16-character random alphanumeric
- ✅ OpenSSL random generation
- ✅ Insufficient balance check (reject call/SMS)
- ✅ Credit limit exceeded check

### 📁 Шинэ файлууд
- `cdr_processor.py` - CDR processing logic
- `asterisk_sip.py` - SIP user management
- `add_sip_user.sh` - Bash script for SIP creation

---

## [2.0.0] - 2024-12-14

### 🆕 Шинэ функцүүд

#### Google OAuth 2.0 нэвтрэх систем
- ✅ "Continue with Google" button (login page)
- ✅ OAuth callback handler
- ✅ Шинэ хэрэглэгчдэд зориулсан Setup page (`/oauth/setup`)
- ✅ Утасны дугаар сонгох (5 санал болгох + custom оруулах)
- ✅ Нууц үг өөрөө зохиох
- ✅ Account төрөл сонгох (PREPAID/POSTPAID)
- ✅ 5,000₮ Welcome bonus автоматаар олгогдоно

#### Profile засварлах систем
- ✅ Profile Edit Modal
- ✅ Нэр өөрчлөх
- ✅ Email өөрчлөх
- ✅ Avatar зураг upload (5MB max, client-side preview)
- ✅ API endpoint: `POST /api/update-profile`

#### Багц солих (Plan Switch)
- ✅ PREPAID ↔ POSTPAID солих modal
- ✅ 2 төрлийн багцын тодорхой тайлбар
- ✅ Credit limit автомат тохируулалт (POSTPAID = 50,000₮)
- ✅ Баталгаажуулалт (confirmation)
- ✅ API endpoint: `POST /api/switch-plan`

#### Dashboard Header шинэчлэлт
- ✅ "Asterisk Billing" logo оронд хэрэглэгчийн мэдээлэл
- ✅ Profile зураг (Google avatar эсвэл initials)
- ✅ Хэрэглэгчийн нэр
- ✅ Утасны дугаар (format_phone filter)

#### User Menu өргөтгөл
- ✅ "Хэрэглэгчийн мэдээлэл" (Profile Modal - existing)
- ✅ "Мэдээлэл засах" (Profile Edit Modal - NEW)
- ✅ "Багц солих" (Plan Switch Modal - NEW)
- ✅ "Төлбөрийн мэдээлэл" (Payment Modal - existing)
- ✅ "Гарах" (Logout)

### 🔧 Өөрчлөлтүүд

#### Database Schema
- ✅ `users` хүснэгтэд Google OAuth талбарууд нэмэгдсэн:
  - `google_id` (VARCHAR 255, UNIQUE)
  - `google_email` (VARCHAR 255)
  - `avatar_url` (TEXT)
- ✅ Migration: Шинэ баганууд автоматаар нэмэгдэнэ

#### Login Page
- ✅ Password харах/нуух toggle нэмэгдсэн (eye icon 👁️)
- ✅ "Continue with Google" товч дизайн
- ❌ Demo account цонх устгагдсан

#### Dashboard.js
- ✅ Profile Edit Modal функцүүд:
  - `openProfileEditModal()`
  - `closeProfileEditModal()`
  - `handleAvatarUpload(event)`
  - `saveProfileEdit()`
- ✅ Plan Switch Modal функцүүд:
  - `openPlanSwitchModal()`
  - `closePlanSwitchModal()`
  - `selectPlan(plan)`
  - `confirmPlanSwitch()`
- ✅ ESC key дарахад бүх modal хаагдана

#### API Routes
- ✅ `GET /oauth/login` - Google OAuth redirect
- ✅ `GET /oauth/callback` - OAuth callback handler
- ✅ `GET /oauth/setup` - Setup page (шинэ хэрэглэгч)
- ✅ `POST /oauth/complete-setup` - Setup дуусгах
- ✅ `POST /api/update-profile` - Profile шинэчлэх
- ✅ `POST /api/switch-plan` - Account төрөл солих

### 📦 Dependencies

#### Нэмэгдсэн packages:
```
google-auth==2.25.2
google-auth-oauthlib==1.2.0
google-auth-httplib2==0.2.0
python-dotenv==1.0.0
```

### 📁 Шинэ файлууд

- ✅ `/templates/oauth_setup.html` - OAuth setup page
- ✅ `/.env.example` - Environment variables загвар
- ✅ `/.gitignore` - Git ignore файл
- ✅ `/CHANGELOG.md` - Өөрчлөлтийн түүх

### 🔒 Аюулгүй байдал

- ✅ `.env` файлд OAuth credentials хадгална
- ✅ `.gitignore` дотор `.env` файл ignore хийгдсэн
- ✅ Password hashing (bcrypt)
- ✅ Session management (Flask)
- ✅ Google OAuth 2.0 flow

### 📚 Баримт бичиг

- ✅ `QUICK_START.md` шинэчлэгдсэн
- ✅ Google OAuth setup заавар нэмэгдсэн
- ✅ v2.0 функцүүдын тайлбар нэмэгдсэн

---

## [1.0.0] - 2024-12-01

### Анхны хувилбар

#### Үндсэн функцүүд
- ✅ Flask + MySQL backend
- ✅ Утас + Нууц үг нэвтрэх
- ✅ PREPAID / POSTPAID данс
- ✅ Dashboard (үлдэгдэл, түүх)
- ✅ Дуудлага, SMS, Цэнэглэлт түүх
- ✅ Сарын төлбөр (POSTPAID)
- ✅ Харанхуй/Гэрэл сэдэв
- ✅ Монгол/Англи хэл
- ✅ Glassmorphism дизайн

#### Database
- ✅ 5 хүснэгт:
  - `users`
  - `call_cdr`
  - `sms_cdr`
  - `topup_logs`
  - `monthly_bills`

---

**Дараагийн төлөвлөгөө:**
- 📅 SMS илгээх функц
- 📅 Цэнэглэх функц (QPay/SocialPay)
- 📅 Төлбөрийн түүх export (PDF/Excel)
- 📅 Email мэдэгдэл систем