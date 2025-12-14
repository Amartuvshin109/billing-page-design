# 📞 CDR Processing Setup Guide

**Asterisk Billing System v2.1.0**

Дуудлага болон SMS-ийн төлбөр автоматаар тооцоолж, данснаас хасах систем.

---

## 📋 Агуулга

1. [Систем тоймлол](#систем-тоймлол)
2. [Database Migration](#database-migration)
3. [Asterisk Integration](#asterisk-integration)
4. [API Endpoints](#api-endpoints)
5. [Тестлэх](#тестлэх)
6. [Troubleshooting](#troubleshooting)

---

## 🎯 Систем тоймлол

### Төлбөр тооцооллын логик

| **Account Type** | **Field** | **Дуудлага** | **SMS** |
|---|---|---|---|
| **PREPAID** | `balance` | `balance -= charge` | `balance -= 20₮` |
| **POSTPAID** | `credit_limit` | `credit_limit -= charge` | `credit_limit -= 20₮` |

### Дуудлагын төлбөр

```python
Duration: 125 seconds
↓
Minutes: (125 + 59) // 60 = 3 minutes (ceiling)
↓
Charge: 3 × 60₮ = 180₮
```

### SMS төлбөр

```python
SMS price: 20₮ (default)
```

---

## 💾 Database Migration

### 1. `sip_password` талбар нэмэх

**MySQL:**
```sql
ALTER TABLE users ADD COLUMN sip_password VARCHAR(100) NULL;
```

**Flask Shell:**
```python
python3
>>> from app import app, db
>>> with app.app_context():
...     db.session.execute('ALTER TABLE users ADD COLUMN sip_password VARCHAR(100)')
...     db.session.commit()
...     print("✅ sip_password талбар нэмэгдлээ")
```

### 2. Шалгах

```sql
DESC users;

-- Output:
-- | sip_password | varchar(100) | YES  |     | NULL    |       |
```

---

## 🔧 Asterisk Integration

### 1. Bash Script суулгах

```bash
# Script-ийг /usr/local/bin руу хуулах
sudo cp /path/to/flask_app/add_sip_user.sh /usr/local/bin/

# Executable болгох
sudo chmod +x /usr/local/bin/add_sip_user.sh

# Owner засах
sudo chown root:root /usr/local/bin/add_sip_user.sh
```

### 2. Sudoers тохиргоо

Flask app-аас script ажиллуулахад:

```bash
# Sudoers засварлах
sudo visudo

# Энэ мөрийг нэмэх:
www-data ALL=(ALL) NOPASSWD: /usr/local/bin/add_sip_user.sh
```

*www-data - Flask app-ийн user (Apache/Nginx)*

### 3. Asterisk Dialplan

`/etc/asterisk/extensions.conf`:

```ini
[from-internal]
; Дуудлага эхлэхийн өмнө үлдэгдэл шалгах
exten => _X.,1,NoOp(Call from ${CALLERID(num)} to ${EXTEN})
  same => n,Set(CHECK_URL=http://localhost:5000/api/check-credit)
  same => n,Set(CHECK_DATA={"phone":"${CALLERID(num)}","amount":60})
  same => n,System(curl -X POST -H "Content-Type: application/json" -d '${CHECK_DATA}' ${CHECK_URL})
  same => n,Dial(PJSIP/${EXTEN},30)
  same => n,Hangup()

; Дуудлага дууссаны дараа CDR бүртгэх
exten => h,1,NoOp(Call ended - logging CDR)
  same => n,Set(CDR_URL=http://localhost:5000/api/cdr/call)
  same => n,Set(CDR_DATA={"src":"${CALLERID(num)}","dst":"${EXTEN}","duration":${CDR(billsec)},"status":"${DIALSTATUS}"})
  same => n,System(curl -X POST -H "Content-Type: application/json" -d '${CDR_DATA}' ${CDR_URL})
```

### 4. Asterisk Reload

```bash
asterisk -rx "dialplan reload"
asterisk -rx "pjsip reload"
```

---

## 🌐 API Endpoints

### 1. `/api/cdr/call` - Дуудлагын CDR

**Request:**
```bash
curl -X POST http://localhost:5000/api/cdr/call \
  -H "Content-Type: application/json" \
  -d '{
    "src": "88001122",
    "dst": "99887766",
    "duration": 125,
    "status": "ANSWERED"
  }'
```

**Response:**
```json
{
  "success": true,
  "charge": 180,
  "duration_seconds": 125,
  "remaining_balance": 9820,
  "account_type": "PREPAID",
  "cdr_id": 42
}
```

### 2. `/api/cdr/sms` - SMS CDR

**Request:**
```bash
curl -X POST http://localhost:5000/api/cdr/sms \
  -H "Content-Type: application/json" \
  -d '{
    "src": "88001122",
    "dst": "99887766"
  }'
```

**Response:**
```json
{
  "success": true,
  "charge": 20,
  "remaining_balance": 9800,
  "account_type": "PREPAID",
  "sms_id": 15
}
```

### 3. `/api/check-credit` - Үлдэгдэл шалгах

**Request:**
```bash
curl -X POST http://localhost:5000/api/check-credit \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "88001122",
    "amount": 60
  }'
```

**Response:**
```json
{
  "allowed": true,
  "balance": 10000,
  "account_type": "PREPAID"
}
```

---

## 🧪 Тестлэх

### 1. Python Shell тест

```python
cd /path/to/flask_app
python3

>>> from app import app, db
>>> from cdr_processor import process_call_cdr, process_sms_cdr

>>> with app.app_context():
...     # Call CDR тест
...     result = process_call_cdr('88001122', '99887766', 125, 'ANSWERED')
...     print(result)

# Output:
# {
#   'success': True,
#   'charge': 180,
#   'remaining_balance': 9820,
#   'account_type': 'PREPAID'
# }
```

### 2. SIP User тест

```bash
# Bash script тест
sudo /usr/local/bin/add_sip_user.sh 88001122

# Python module тест
cd /path/to/flask_app
python3 asterisk_sip.py
```

### 3. Asterisk PJSIP шалгах

```bash
asterisk -rx "pjsip show endpoints"

# Output:
# Endpoint: 88001122/88001122       Not in use    0 of inf
```

---

## 🔍 Troubleshooting

### ❌ Problem: "User not found"

**Solution:**
```sql
SELECT * FROM users WHERE phone = '88001122';
```

Хэрэглэгч байхгүй бол:
```sql
INSERT INTO users (phone, name, type, password, balance, voice_price, sms_price)
VALUES ('88001122', 'Test User', 'PREPAID', 'hashed_password', 10000, 60, 20);
```

### ❌ Problem: "Insufficient balance"

**Solution:**
```sql
UPDATE users SET balance = 10000 WHERE phone = '88001122';
```

### ❌ Problem: "Credit limit exceeded"

**Solution:**
```sql
UPDATE users SET credit_limit = 50000 WHERE phone = '88001122' AND type = 'POSTPAID';
```

### ❌ Problem: SIP user үүсэхгүй байна

**Check:**
```bash
# Script байгаа эсэх
ls -la /usr/local/bin/add_sip_user.sh

# Executable эсэх
chmod +x /usr/local/bin/add_sip_user.sh

# Sudoers тохиргоо
sudo visudo
```

### ❌ Problem: Asterisk PJSIP reload хийхгүй

**Solution:**
```bash
# Manual reload
asterisk -rx "pjsip reload"

# Asterisk running эсэх шалгах
asterisk -rx "core show version"
```

---

## 📊 Notification Thresholds

| **Account Type** | **Threshold** | **Action** |
|---|---|---|
| **PREPAID** | Balance < 5,000₮ | Low balance notification |
| **POSTPAID** | Credit limit < 10,000₮ | Low credit notification |

---

## 🚀 Features

✅ **PREPAID:** Balance автомат хасалт  
✅ **POSTPAID:** Credit limit автомат хасалт  
✅ **Call duration rounding:** Ceiling (дээш)  
✅ **Insufficient balance check:** Reject call/SMS  
✅ **Low balance notification:** Автомат мэдэгдэл  
✅ **CDR database log:** Call/SMS бүртгэл  
✅ **REST API:** Asterisk integration  
✅ **Bulk processing:** Олон CDR нэг зэрэг  
✅ **SIP auto-creation:** Бүртгүүлэхэд автоматаар  

---

## 📖 Documentation

- [CHANGELOG.md](CHANGELOG.md) - Version history
- [README.md](README.md) - Main documentation
- [ASTERISK_INTEGRATION_GUIDE.md](ASTERISK_INTEGRATION_GUIDE.md) - Asterisk setup

---

**Асуудал гарвал:**
- GitHub Issues
- Email: support@asterisk.mn

✅ **CDR Processing System v2.1.0 бэлэн!**
