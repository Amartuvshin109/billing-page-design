# Asterisk Integration - Шинэ Хэрэглэгч Үүсгэх

## 🎯 Товч танилцуулга

Asterisk Billing System нь **автоматаар** шинэ хэрэглэгч үүсгэх үед Asterisk PBX дээр SIP account үүсгэнэ.

**ЧУХАЛ:** Asterisk SIP account үүсгэхэд **нууц үг огт ашиглахгүй**. SIP password нь автоматаар 16 тэмдэгтийн санамсаргүй string болж generate хийгдэнэ.

---

## ⚙️ Asterisk Integration Modes

### 1. **Realtime Mode** (САНАЛ БОЛГОЖ БАЙНА) ✅

Database-руу шууд SIP тохиргоо бичдэг. Хамгийн хурдан бөгөөд найдвартай.

**Ашигладаг Database Tables:**
- `ps_endpoints` - PJSIP endpoint тохиргоо
- `ps_auths` - Нэвтрэх мэдээлэл (SIP password)
- `ps_aors` - Address of Record (бүртгэл)
- `extensions` - Dialplan extensions

### 2. **AMI Mode** (Asterisk Manager Interface)

Asterisk Manager Interface ашиглан SIP account үүсгэнэ.

### 3. **File Mode** (Configuration файл засах)

`/etc/asterisk/pjsip.conf` файл руу шууд бичдэг.

---

## 🚀 Хэрхэн ажилладаг вэ?

### **Google OAuth нэвтрэх үед:**

```python
# /flask_app/app.py - oauth_complete_setup() function

# 1. Хэрэглэгч үүсгэнэ
user = User(
    phone=phone,
    name=name,
    type=account_type,  # PREPAID or POSTPAID
    ...
)
db.session.add(user)
db.session.commit()

# 2. Asterisk SIP account автоматаар үүсгэнэ
sip_result = create_asterisk_sip_account(user)

if sip_result['success']:
    # ✅ SIP мэдээлэл:
    # {
    #     'sip_username': '99001234',       # Утасны дугаар
    #     'sip_password': 'aB3dF9kL2mN5pQ8r',  # Автомат generated
    #     'sip_domain': 'localhost',
    #     'extension': '99001234'
    # }
    pass
```

---

## 📋 create_asterisk_sip_account() Function

```python
def create_asterisk_sip_account(user):
    """
    Asterisk PBX дээр SIP account үүсгэх
    
    Args:
        user: User model instance
        
    Returns:
        {
            'success': True/False,
            'sip_data': {
                'sip_username': str,
                'sip_password': str,  # 16 char auto-generated
                'sip_domain': str,
                'extension': str
            },
            'message': str
        }
    """
    # Realtime mode ашиглан
    asterisk = AsteriskIntegration(mode='realtime', db=db)
    
    # SIP account үүсгэх (нууц үг ОГТХОН ашиглахгүй)
    sip_result = asterisk.create_sip_account(
        phone_number=user.phone,          # SIP username
        display_name=user.name,           # Caller ID
        account_type=user.type            # PREPAID/POSTPAID
        # sip_password=None  ← Автоматаар generate хийгдэнэ!
    )
    
    return sip_result
```

---

## 🔐 SIP Password Generation

### Яагаад нууц үг ашиглахгүй вэ?

**Аюулгүй байдал:** Хэрэглэгчийн login password болон SIP password нь **ялгаатай** байх ёстой.

**Автомат үүсгэлт:**
```python
def generate_sip_password(length=16):
    """16 тэмдэгтийн санамсаргүй password үүсгэх"""
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))
```

**Жишээ:**
```
SIP Password: aB3dF9kL2mN5pQ8r
```

---

## 📊 Database Schema (Asterisk Realtime)

### ps_endpoints (PJSIP Endpoints)
```sql
CREATE TABLE ps_endpoints (
    id VARCHAR(40) PRIMARY KEY,           -- Утасны дугаар
    transport VARCHAR(40),                -- transport-udp
    aors VARCHAR(200),                    -- AOR reference
    auth VARCHAR(40),                     -- Auth reference
    context VARCHAR(40),                  -- prepaid-context / postpaid-context
    disallow VARCHAR(200),                -- all
    allow VARCHAR(200),                   -- ulaw,alaw,g729
    direct_media VARCHAR(10),             -- no
    callerid VARCHAR(100)                 -- "Нэр" <99001234>
);
```

### ps_auths (Authentication)
```sql
CREATE TABLE ps_auths (
    id VARCHAR(40) PRIMARY KEY,           -- Утасны дугаар
    auth_type VARCHAR(20),                -- userpass
    password VARCHAR(80),                 -- Auto-generated SIP password
    username VARCHAR(40)                  -- Утасны дугаар
);
```

### ps_aors (Address of Record)
```sql
CREATE TABLE ps_aors (
    id VARCHAR(40) PRIMARY KEY,           -- Утасны дугаар
    max_contacts INT DEFAULT 1,           -- 1 device only
    remove_existing VARCHAR(10)           -- yes
);
```

### extensions (Dialplan)
```sql
CREATE TABLE extensions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    context VARCHAR(40),                  -- prepaid-context
    exten VARCHAR(40),                    -- Утасны дугаар
    priority TINYINT,                     -- 1
    app VARCHAR(40),                      -- Dial
    appdata VARCHAR(256)                  -- PJSIP/99001234
);
```

---

## 🔧 Manual хэрэглэгч үүсгэх (CLI)

### create_user_with_asterisk.py script ашиглах:

```bash
cd flask_app
python create_user_with_asterisk.py
```

**Interactive mode:**
```
📱 ASTERISK BILLING — ШИНЭ ХЭРЭГЛЭГЧ ҮҮСГЭХ
===============================================

Утасны дугаар (жишээ: 99001234): 99001234
Нэр (жишээ: Бат): Батжаргал
Нууц үг (default: password123): mypass123
Email (optional, Enter-ээр алгасах): bat@test.mn

Дансны төрөл:
  1. PREPAID (Урьдчилсан төлбөрт)
  2. POSTPAID (Дараа төлбөрт)
Сонголт (1/2, default: 1): 1

Дуудлагын үнэ (₮/мин, default: 15): 
SMS үнэ (₮/SMS, default: 10): 

Баталгаажуулалт:
  Утас:       99001234
  Нэр:        Батжаргал
  Email:      bat@test.mn
  Данс:       PREPAID
  Нууц үг:    mypass123
  Дуудлага:   15₮/мин
  SMS:        10₮/SMS

Үүсгэх үү? (y/n): y

🔧 Asterisk дээр SIP account үүсгэж байна...

======================================================================
✅ ХЭРЭГЛЭГЧ АМЖИЛТТАЙ ҮҮСГЭГДЛЭЭ!
======================================================================

📱 Billing System:
   Утас:         99001234
   Нэр:          Батжаргал
   Email:        bat@test.mn
   Данс төрөл:   PREPAID
   Нууц үг:      mypass123
   Балансын үлдэг��эл: 0₮

💰 Үнийн мэдээлэл:
   Дуудлага:     15₮/минут
   SMS:          10₮/мессеж

☎️  Asterisk SIP:
   SIP Username: 99001234
   SIP Password: aB3dF9kL2mN5pQ8r
   SIP Domain:   localhost
   Extension:    99001234

🌐 Login URL:
   http://localhost:5000/login
======================================================================
```

### Bulk үүсгэх:

```bash
python create_user_with_asterisk.py --bulk
```

---

## 🎯 PREPAID vs POSTPAID Context

### PREPAID Context:
```ini
[prepaid-context]
; Дуудлага хийхийн өмнө балансын шалгалт
exten => _X.,1,NoOp(PREPAID User: ${CALLERID(num)})
exten => _X.,n,Set(BALANCE=${DB(balance/${CALLERID(num)})})
exten => _X.,n,GotoIf($[${BALANCE} < 100]?insufficient)
exten => _X.,n,Dial(PJSIP/${EXTEN})
exten => _X.,n(insufficient),Playback(vm-goodbye)
exten => _X.,n,Hangup()
```

### POSTPAID Context:
```ini
[postpaid-context]
; Credit limit шалгалт
exten => _X.,1,NoOp(POSTPAID User: ${CALLERID(num)})
exten => _X.,n,Set(USAGE=${DB(usage/${CALLERID(num)})})
exten => _X.,n,GotoIf($[${USAGE} > 50000]?overlimit)
exten => _X.,n,Dial(PJSIP/${EXTEN})
exten => _X.,n(overlimit),Playback(vm-goodbye)
exten => _X.,n,Hangup()
```

---

## 📝 Asterisk Database Setup

### 1. Asterisk Realtime Tables үүсгэх:

```bash
cd flask_app
mysql -u root -p billing_db < setup_asterisk_database.sql
```

### 2. Asterisk Realtime тохиргоо:

#### `/etc/asterisk/extconfig.conf`
```ini
[settings]
ps_endpoints => mysql,asterisk,ps_endpoints
ps_auths => mysql,asterisk,ps_auths
ps_aors => mysql,asterisk,ps_aors
extensions => mysql,asterisk,extensions
```

#### `/etc/asterisk/res_config_mysql.conf`
```ini
[general]
dbhost = localhost
dbname = billing_db
dbuser = root
dbpass = your_mysql_password
dbport = 3306
dbcharset = utf8mb4
```

#### `/etc/asterisk/sorcery.conf`
```ini
[res_pjsip]
endpoint=realtime,ps_endpoints
auth=realtime,ps_auths
aor=realtime,ps_aors
```

### 3. Asterisk reload:

```bash
asterisk -rx "pjsip reload"
asterisk -rx "dialplan reload"
asterisk -rx "module reload res_pjsip.so"
```

---

## 🧪 Тестлэх

### 1. SIP Account үүсгэгдсэн эсэхийг шалгах:

```bash
# Asterisk CLI руу нэвтрэх
asterisk -r

# PJSIP endpoints харах
pjsip show endpoints

# Output:
#  Endpoint:  <Endpoint/CID.....................................>  <State.....>  <Channels.>
#  99001234   99001234                                            Not in use    0 of inf

# Auth шалгах
pjsip show auths

# AOR шалгах
pjsip show aors
```

### 2. Database шалгах:

```bash
mysql -u root -p billing_db
```

```sql
-- Endpoints
SELECT id, callerid, context FROM ps_endpoints;

-- Auth
SELECT id, username FROM ps_auths;

-- AOR
SELECT id, max_contacts FROM ps_aors;

-- Extensions
SELECT context, exten, app, appdata FROM extensions;
```

---

## 🔍 Алдаа засах (Troubleshooting)

### Problem: SIP үүсгэгдэхгүй байна

**Check 1:** Asterisk Realtime тохиргоо
```bash
asterisk -rx "module show like res_config_mysql"
# Гарах ёстой: res_config_mysql.so
```

**Check 2:** Database холболт
```bash
asterisk -rx "realtime load ps_endpoints 99001234"
```

**Check 3:** Logs шалгах
```bash
tail -f /var/log/asterisk/full
```

---

## ✨ Features

### ✅ Автомат SIP account үүсгэлт
- Google OAuth нэвтрэх үед
- Manual хэрэглэгч үүсгэх үед
- Bulk import хийх үед

### ✅ Нууц үг автомат generation
- 16 тэмдэгтийн secure password
- `secrets` module ашиглан
- Login password-тэй ялгаатай

### ✅ PREPAID/POSTPAID Support
- Ялгаатай dialplan context
- Балансын шалгалт
- Credit limit шалгалт

### ✅ Realtime Integration
- Database-driven тохиргоо
- Asterisk дахин ачааллахгүй
- Хурдан шинэчлэлт

---

## 📚 Холбоотой файлууд

| Файл | Тайлбар |
|------|---------|
| `app.py` | Flask app (OAuth callback + Asterisk integration) |
| `asterisk_integration.py` | Asterisk PBX integration module |
| `create_user_with_asterisk.py` | CLI tool шинэ хэрэглэгч үүсгэх |
| `setup_asterisk_database.sql` | Asterisk Realtime tables |
| `ASTERISK_INTEGRATION_GUIDE.md` | Дэлгэрэнгүй гарын авлага |
| `ASTERISK_QUICK_START.md` | Хурдан эхлэл |

---

## 🎓 Жишээ (Complete Flow)

### 1. Шинэ хэрэглэгч Google OAuth-оор нэвтэрнэ

```
https://accounts.google.com/o/oauth2/v2/auth
   ↓
Google callback
   ↓
OAuth Setup Page (утас, нууц үг, төрөл сонгох)
   ↓
Billing System дээр хэрэглэгч үүсгэгдэнэ
   ↓
🔧 Asterisk Integration автоматаар дуудагдана
   ↓
SIP account үүсгэгдэнэ (ps_endpoints, ps_auths, ps_aors, extensions)
   ↓
✅ Амжилттай! Dashboard руу орно
```

### 2. SIP Client ашиглан холбогдох

**SIP Credentials:**
- **Server:** sip.yourdomain.com (эсвэл localhost)
- **Username:** 99001234
- **Password:** aB3dF9kL2mN5pQ8r
- **Domain:** localhost

**SIP Client жишээ:**
- Zoiper
- Linphone
- MicroSIP
- X-Lite

---

## 🚀 Production Deployment

### 1. SIP Domain тохируулах

```python
# /flask_app/asterisk_integration.py

# Line 128:
'sip_domain': 'sip.yourcompany.com',  # Production domain
```

### 2. Asterisk External IP

```ini
# /etc/asterisk/pjsip.conf
[transport-udp]
type=transport
protocol=udp
bind=0.0.0.0:5060
external_media_address=YOUR_PUBLIC_IP
external_signaling_address=YOUR_PUBLIC_IP
```

### 3. Firewall Rules

```bash
# SIP (5060)
ufw allow 5060/udp

# RTP Media (10000-20000)
ufw allow 10000:20000/udp
```

---

## 📞 Дэмжлэг

Асуулт, саналтай бол холбогдох:
- 📧 Email: support@asterisk-billing.mn
- 📖 Documentation: `/flask_app/DOCS_INDEX.md`
- 🐛 Issues: GitHub Issues

---

**Амжилт хүсье!** 🎉
