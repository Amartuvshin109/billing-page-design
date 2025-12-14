# 🚀 Asterisk Integration Guide

Asterisk Billing System-д шинэ хэрэглэгч үүсгэхэд Asterisk PBX дээр автоматаар SIP account үүсгэх гарын авлага.

---

## 📋 Агуулга

1. [Ерөнхий тойм](#ерөнхий-тойм)
2. [Integration аргууд](#integration-аргууд)
3. [Database суулгалт](#database-суулгалт)
4. [Asterisk тохиргоо](#asterisk-тохиргоо)
5. [Python интеграци](#python-интеграци)
6. [Хэрэглэгч үүсгэх](#хэрэглэгч-үүсгэх)
7. [Тест хийх](#тест-хийх)
8. [Troubleshooting](#troubleshooting)

---

## 🎯 Ерөнхий тойм

### Яагаад Asterisk Integration шаардлагатай вэ?

Billing System нь зөвхөн дуудлага, SMS-ийн **төлбөр тооцох** систем биш, харин **Asterisk PBX**-той холбогдож дуудлага хийх боломжтой.

Шинэ хэрэглэгч бүртгүүлэхэд:
1. ✅ **Database**-д хэрэглэгч үүснэ (billing_db.users)
2. ✅ **Asterisk PBX**-д SIP account үүснэ (дуудлага хийх эрх)
3. ✅ SIP username, password автоматаар үүснэ
4. ✅ Хэрэглэгч SIP client-ээр нэвтрэж дуудлага хийнэ

---

## 🔧 Integration аргууд

### 1️⃣ **Realtime Architecture (ARA)** — ⭐ RECOMMENDED

**Давуу тал:**
- ✅ Database-based (MySQL)
- ✅ Динамик тохиргоо (файл засах шаардлагагүй)
- ✅ Scale хийхэд хялбар
- ✅ Real-time шинэчлэгдэнэ
- ✅ Web interface-тэй ажиллахад тохиромжтой

**Сул тал:**
- ❌ Asterisk Realtime module суулгах шаардлагатай
- ❌ MySQL эрх шаардлагатай

**Ашиглах үед:**
```python
asterisk = AsteriskIntegration(mode='realtime', db=db)
```

---

### 2️⃣ **Asterisk Manager Interface (AMI)**

**Давуу тал:**
- ✅ Real-time command execution
- ✅ Asterisk events авах боломжтой

**Сул тал:**
- ❌ AMI library (pyst2) суулгах шаардлагатай
- ❌ Configuration файл засах шаардлагатай

**Ашиглах үед:**
```python
asterisk = AsteriskIntegration(mode='ami', db=db)
```

---

### 3️⃣ **Configuration File Management**

**Давуу тал:**
- ✅ Энгийн, шууд

**Сул тал:**
- ❌ File write permission шаардлагатай
- ❌ Asterisk reload хийх шаардлагатай
- ❌ Олон хэрэглэгчийн үед удаан

**Ашиглах үед:**
```python
asterisk = AsteriskIntegration(mode='file', db=db)
```

---

## 🗄️ Database суулгалт

### 1. SQL Schema үүсгэх

```bash
# MySQL-д нэвтрэх
mysql -u root -p

# Database сонгох
USE billing_db;

# Schema суулгах
source setup_asterisk_database.sql
```

Эсвэл:

```bash
mysql -u billing_user -p billing_db < setup_asterisk_database.sql
```

### 2. Үүсгэгдсэн хүснэгтүүд

| Хүснэгт | Зориулалт |
|---------|-----------|
| `ps_endpoints` | PJSIP endpoint тохиргоо |
| `ps_auths` | Authentication credentials |
| `ps_aors` | Address of Record (registration) |
| `ps_contacts` | Бүртгэгдсэн SIP contacts |
| `extensions` | Dialplan extensions |
| `voicemail_users` | Voicemail хэрэглэгчид |
| `sip_users` | Legacy SIP (optional) |

### 3. Verification

```sql
-- Хүснэгтүүд үүссэн эсэхийг шалгах
SHOW TABLES LIKE 'ps_%';

-- Extensions хүснэгт
SELECT * FROM extensions;

-- Endpoints (одоогоор хоосон байх)
SELECT * FROM ps_endpoints;
```

---

## ⚙️ Asterisk тохиргоо

### 1. MySQL Module тохиргоо

**Файл:** `/etc/asterisk/res_config_mysql.conf`

```ini
[general]
dbhost = localhost
dbname = billing_db
dbuser = billing_user
dbpass = YOUR_PASSWORD
dbport = 3306
dbcharset = utf8mb4
```

---

### 2. Realtime Configuration

**Файл:** `/etc/asterisk/extconfig.conf`

```ini
[settings]
ps_endpoints => mysql,general,ps_endpoints
ps_auths => mysql,general,ps_auths
ps_aors => mysql,general,ps_aors
ps_contacts => mysql,general,ps_contacts
extensions => mysql,general,extensions
voicemail => mysql,general,voicemail_users
sippeers => mysql,general,sip_users
sipusers => mysql,general,sip_users
```

---

### 3. Modules тохиргоо

**Файл:** `/etc/asterisk/modules.conf`

```ini
[modules]
autoload=yes

; MySQL Realtime
load => res_config_mysql.so

; PJSIP
load => res_pjsip.so
load => res_pjsip_endpoint_identifier_user.so
load => res_pjsip_authenticator_digest.so
load => res_pjsip_registrar.so
load => chan_pjsip.so

; Dialplan
load => pbx_config.so
load => pbx_realtime.so
```

---

### 4. PJSIP Transport тохиргоо

**Файл:** `/etc/asterisk/pjsip.conf`

```ini
[global]
type=global
debug=yes

[transport-udp]
type=transport
protocol=udp
bind=0.0.0.0:5060
external_media_address=YOUR_PUBLIC_IP
external_signaling_address=YOUR_PUBLIC_IP
local_net=192.168.0.0/16
```

> **⚠️ Анхаар:**
> - `YOUR_PUBLIC_IP`-г өөрийн IP хаягаар солих
> - NAT-ын ард байвал `external_*` шаардлагатай

---

### 5. Asterisk Reload

```bash
# Modules reload
asterisk -rx "module reload res_config_mysql.so"
asterisk -rx "module reload res_pjsip.so"

# PJSIP reload
asterisk -rx "pjsip reload"

# Dialplan reload
asterisk -rx "dialplan reload"

# Эсвэл бүгдийг:
asterisk -rx "core reload"
```

---

## 🐍 Python интеграци

### 1. Dependencies суулгах

```bash
cd flask_app
pip install pymysql sqlalchemy
```

AMI mode хэрэглэх бол:
```bash
pip install pyst2
```

---

### 2. Integration Import

```python
from asterisk_integration import AsteriskIntegration
from models import db

# Initialize
asterisk = AsteriskIntegration(mode='realtime', db=db)
```

---

### 3. API Ашиглах

#### a) SIP Account үүсгэх

```python
result = asterisk.create_sip_account(
    phone_number='99001234',
    display_name='Батжаргал',
    account_type='PREPAID',
    sip_password='MySecurePass123'  # Optional, auto-generated if None
)

if result['success']:
    print(f"✅ SIP Username: {result['sip_username']}")
    print(f"✅ SIP Password: {result['sip_password']}")
    print(f"✅ Extension: {result['extension']}")
else:
    print(f"❌ Error: {result['message']}")
```

#### b) SIP Account устгах

```python
result = asterisk.delete_sip_account(username='99001234')
```

#### c) SIP Account мэдээлэл авах

```python
info = asterisk.get_sip_account_info(username='99001234')
if info:
    print(f"Callerid: {info['callerid']}")
    print(f"Context: {info['context']}")
```

---

## 👤 Хэрэглэгч үүсгэх

### Арга 1: Interactive CLI

```bash
cd flask_app
python create_user_with_asterisk.py
```

**Жишээ:**
```
Утасны дугаар: 99001234
Нэр: Батжаргал
Нууц үг: test123
Email: bat@test.mn
Данс төрөл: 1 (PREPAID)
```

**Үр дүн:**
```
✅ ХЭРЭГЛЭГЧ АМЖИЛТТАЙ ҮҮСГЭГДЛЭЭ!
==================================================
📱 Billing System:
   Утас:         99001234
   Нэр:          Батжаргал
   Данс төрөл:   PREPAID
   Балансын үлдэгдэл: 0₮

☎️  Asterisk SIP:
   SIP Username: 99001234
   SIP Password: aB3dF9kL2mN5pQ8r
   SIP Domain:   localhost
   Extension:    99001234
==================================================
```

---

### Арга 2: Bulk Create

```bash
python create_user_with_asterisk.py --bulk
```

Олон хэрэглэгч нэгэн зэрэг үүсгэнэ.

---

### Арга 3: Python Script

```python
from create_user_with_asterisk import create_user_with_asterisk

result = create_user_with_asterisk(
    phone='99001234',
    name='Батжаргал',
    password='test123',
    account_type='PREPAID',
    email='bat@test.mn'
)

if result['success']:
    print(f"✅ SIP Username: {result['sip']['sip_username']}")
    print(f"✅ SIP Password: {result['sip']['sip_password']}")
```

---

## 🧪 Тест хийх

### 1. Database-д SIP account үүссэн эсэхийг шалгах

```sql
-- Endpoints
SELECT * FROM ps_endpoints WHERE id = '99001234';

-- Authentication
SELECT * FROM ps_auths WHERE id = '99001234';

-- AOR
SELECT * FROM ps_aors WHERE id = '99001234';

-- Extensions
SELECT * FROM extensions WHERE exten = '99001234';
```

---

### 2. Asterisk CLI Commands

```bash
# PJSIP endpoints харах
asterisk -rx "pjsip show endpoints"

# Authentication харах
asterisk -rx "pjsip show auths"

# AORs харах
asterisk -rx "pjsip show aors"

# Dialplan харах
asterisk -rx "dialplan show prepaid-context"
```

**Амжилттай үүссэн бол:**
```
Endpoint:  99001234/99001234                                  Not in use    0 of inf
    OutAuth:  99001234/99001234
    Aor:  99001234                                            0
    Contact:  99001234/sip:99001234@192.168.1.100:5060        Unknown
```

---

### 3. SIP Client-ээр нэвтрэх

**Recommended SIP Clients:**
- **Desktop:** Zoiper, Linphone, MicroSIP
- **Mobile:** Zoiper, Linphone, Grandstream Wave

**SIP Settings:**
```
SIP Server:   [YOUR_ASTERISK_IP]
Username:     99001234
Password:     [auto-generated password]
Port:         5060
Transport:    UDP
```

**Android - Zoiper жишээ:**
1. Zoiper нээх
2. Settings → Accounts → Add Account
3. Manual Configuration
4. Username: `99001234`
5. Password: `aB3dF9kL2mN5pQ8r`
6. Domain: `192.168.1.100`
7. Save

**Бүртгэл амжилттай бол:**
```
✅ Registered (зөвхөн)
✅ Available (дуудлага хийх боломжтой)
```

---

### 4. Test Call

**Дуудлага хийх:**
```
Extension: 99002222
Dial: 99002222

# Asterisk CLI:
asterisk -rx "core show channels"
```

---

## 🔍 Troubleshooting

### Problem 1: "Database connection failed"

**Шалтгаан:**
- MySQL user permissions
- `res_config_mysql.conf` буруу тохиргоо

**Шийдэл:**
```bash
# MySQL эрх шалгах
mysql -u billing_user -p billing_db -e "SHOW TABLES;"

# Asterisk module шалгах
asterisk -rx "module show like mysql"

# Reload
asterisk -rx "module reload res_config_mysql.so"
```

---

### Problem 2: "Endpoint not found"

**Шалтгаан:**
- `ps_endpoints` хүснэгт дээр endpoint үүсээгүй
- Asterisk realtime config алдаатай

**Шийдэл:**
```bash
# Database шалгах
mysql -u billing_user -p billing_db -e "SELECT * FROM ps_endpoints;"

# Asterisk realtime шалгах
asterisk -rx "realtime load ps_endpoints id 99001234"
```

---

### Problem 3: "Registration failed (403 Forbidden)"

**Шалтгаан:**
- Password буруу
- `ps_auths` хүснэгт дээр password үүсээгүй

**Шийдэл:**
```sql
-- Password шалгах
SELECT id, username, password FROM ps_auths WHERE id = '99001234';

-- Password шинэчлэх
UPDATE ps_auths SET password = 'NewPassword123' WHERE id = '99001234';
```

```bash
# Asterisk reload
asterisk -rx "pjsip reload"
```

---

### Problem 4: "No route to destination"

**Шалтгаан:**
- Dialplan extensions үүсээгүй
- Context буруу тохируулсан

**Шийдэл:**
```bash
# Dialplan шалгах
asterisk -rx "dialplan show prepaid-context"

# Realtime extensions шалгах
asterisk -rx "realtime load extensions context prepaid-context exten 99001234"
```

---

### Problem 5: "Permission denied" (File mode)

**Шалтгаан:**
- `/etc/asterisk/` write permission байхгүй

**Шийдэл:**
```bash
# Python script-ийг asterisk user эсвэл root-оор ажиллуулах
sudo python create_user_with_asterisk.py

# Эсвэл:
sudo chown asterisk:asterisk /etc/asterisk/pjsip.conf
sudo chmod 664 /etc/asterisk/pjsip.conf
```

---

## 📊 Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     ASTERISK BILLING SYSTEM                 │
└─────────────────────────────────────────────────────────────┘
                              │
                    ┌─────────┴─────────┐
                    │                   │
         ┌──────────▼──────────┐   ┌────▼────────────┐
         │   Flask Web App     │   │  Asterisk PBX   │
         │  (billing_system)   │   │   (SIP/PJSIP)   │
         └──────────┬──────────┘   └────┬────────────┘
                    │                   │
         ┌──────────▼──���───────┐        │
         │   MySQL Database    │◄───────┘
         │    (billing_db)     │
         └─────────────────────┘
                    │
      ┌─────────────┼─────────────┐
      │             │             │
┌─────▼──────┐ ┌───▼────────┐ ┌──▼──────────┐
│   users    │ │ ps_endpoints│ │ extensions │
│ (billing)  │ │  (Asterisk) │ │ (dialplan) │
└────────────┘ └─────────────┘ └────────────┘

USER CREATES ACCOUNT
        ↓
1. Insert into `users` table (billing info)
2. Insert into `ps_endpoints` (SIP endpoint)
3. Insert into `ps_auths` (SIP password)
4. Insert into `ps_aors` (registration)
5. Insert into `extensions` (dialplan)
        ↓
USER CAN NOW:
  - Login to Web Dashboard
  - Register SIP Client
  - Make/Receive Calls
  - View Call History
  - Check Balance
```

---

## 📚 Resources

### Official Documentation
- [Asterisk Realtime](https://wiki.asterisk.org/wiki/display/AST/Realtime+Database+Configuration)
- [PJSIP Configuration](https://wiki.asterisk.org/wiki/display/AST/Configuring+res_pjsip)
- [Asterisk Database](https://wiki.asterisk.org/wiki/display/AST/Asterisk+RealTime+Architecture)

### Useful Commands
```bash
# Asterisk console
asterisk -rvvv

# Show PJSIP endpoints
pjsip show endpoints

# Show channels
core show channels

# Show dialplan
dialplan show

# Enable debug
pjsip set logger on

# Reload
pjsip reload
dialplan reload
```

---

## 🎉 Дүгнэлт

**Asterisk Integration-ийг амжилттай хэрэгжүүлбэл:**

✅ Шинэ хэрэглэгч автоматаар SIP account авна
✅ Web dashboard + SIP client хослон ашиглана
✅ Call history бодит цагт бичигдэнэ
✅ Balance автоматаар хасагдана
✅ PREPAID/POSTPAID logic ажиллана

**Дараагийн алхам:**
1. CDR (Call Detail Records) integration
2. Real-time balance checking during calls
3. Call restrictions based on balance
4. IVR (Interactive Voice Response)
5. Call recording

---

**🔥 Амжилт хүсье!**
