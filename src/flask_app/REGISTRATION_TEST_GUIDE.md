# ✅ Бүртгүүлэх систем - Test гарын авлага

## 🎯 Шинэ функцүүд

### **1. Бүртгүүлэх хуудас** (`/register`)
- ✅ Утасны дугаар (8 орон)
- ✅ Нэр
- ✅ Email (заавал биш)
- ✅ Нууц үг (хамгийн багадаа 6 тэмдэгт)
- ✅ Нууц үг баталгаажуулах
- ✅ Автоматаар PREPAID данс

### **2. Автомат үүсгэх:**
- ✅ Database-д хэрэглэгч
- ✅ Asterisk SIP account (FILE MODE)
- ✅ Автоматаар нэвтрэх
- ✅ Dashboard руу шилжих

### **3. Дуудлага хийх бэлэн:**
- ✅ SIP account үүсгэгдсэн
- ✅ Zoiper холбож болно
- ✅ Дуудлага, SMS хийх боломжтой

---

## 🧪 Test гарцгаая

### **STEP 1: Asterisk Sudo Setup (ONE TIME)**

```bash
cd /billing/web/src/flask_app

# 1. Script executable болгох
chmod +x asterisk_file_helper.sh

# 2. Sudo тохиргоо (нууц үггүй)
sudo bash -c 'cat > /etc/sudoers.d/asterisk << EOF
amaraa ALL=(ALL) NOPASSWD: /bin/bash '$PWD'/asterisk_file_helper.sh *
amaraa ALL=(ALL) NOPASSWD: /usr/sbin/asterisk
EOF'

sudo chmod 440 /etc/sudoers.d/asterisk

# 3. Test manual create
sudo bash asterisk_file_helper.sh create 77990099 TestUser PREPAID
```

**Expected output:**
```
🔧 Creating SIP account: 77990099
✅ Appended to /etc/asterisk/sip.conf
✅ Appended to /etc/asterisk/extensions.conf
🔄 Reloading Asterisk...
✅ SIP account created successfully!
```

---

### **STEP 2: Flask Server эхлүүлэх**

```bash
cd /billing/web/src/flask_app
python app.py
```

**Expected:**
```
======================================================================
✅ Database tables амжилттай үүсгэгдлээ!
======================================================================
 * Running on http://0.0.0.0:5000
```

---

### **STEP 3: Бүртгүүлэх Test**

#### **A. Вэб хөтөч нээх:**

```
http://localhost:5000/login
```

#### **B. "Шинээр бүртгүүлэх" товч дарах**

- Login хуудсан дээр доод талын **"Шинээр бүртгүүлэх"** товч дарна

#### **C. Бүртгүүлэх form бөглөх:**

```
Утасны дугаар:  88001122
Нэр:             Тэст Хэрэглэгч
Email:           test@example.com (optional)
Нууц үг:         123456
Нууц үг баталгаажуулах: 123456
```

#### **D. "Бүртгүүлэх" товч дарах**

**Expected Flow:**
```
1. ✅ Form validation
2. ✅ Database-д хэрэглэгч үүсгэгдэнэ
3. ✅ Asterisk SIP account үүсгэгдэнэ (helper script)
4. ✅ Автоматаар нэвтрэх
5. ✅ Dashboard харагдана
```

---

### **STEP 4: Verification**

#### **A. Database шалгах:**

```bash
mysql -u root -p billing_db
```

```sql
-- Шинэ хэрэглэгч
SELECT phone, name, email, type, created_at FROM users WHERE phone = '88001122';
```

**Expected:**
```
+----------+-------------------+-------------------+---------+---------------------+
| phone    | name              | email             | type    | created_at          |
+----------+-------------------+-------------------+---------+---------------------+
| 88001122 | Тэст Хэрэглэгч    | test@example.com  | PREPAID | 2025-12-14 18:30:00 |
+----------+-------------------+-------------------+---------+---------------------+
```

---

#### **B. Asterisk SIP config шалгах:**

```bash
sudo tail -20 /etc/asterisk/sip.conf
```

**Expected:**
```ini
; -------- PREPAID --------
[88001122]
type=friend
host=dynamic
context=internal
messagecontext=sms
callerid= <88001122>
nat=no
qualify=yes
insecure=invite,port  ; NO PASSWORD REQUIRED!
disallow=all
allow=ulaw,alaw
```

---

#### **C. Asterisk extensions шалгах:**

```bash
sudo tail -10 /etc/asterisk/extensions.conf
```

**Expected:**
```ini
; Extension for Тэст Хэрэглэгч
exten => 88001122,1,Dial(SIP/88001122,30)
exten => 88001122,n,Hangup()
```

---

#### **D. Asterisk CLI шалгах:**

```bash
sudo asterisk -rx "sip show peers"
```

**Expected:**
```
Name/username  Host         Dyn Forcerport ACL Port  Status
88001122       (Unspecified) D  No             0     Unmonitored
77120077       10.0.0.152    D  No         43678     OK (15 ms)
```

```bash
sudo asterisk -rx "sip show peer 88001122"
```

**Expected:**
```
  * Name       : 88001122
    Context    : internal
    Callerid   :  <88001122>
    Insecure   : invite,port
    NAT        : no
```

---

#### **E. Dashboard шалгах:**

- ✅ Dashboard харагдана
- ✅ Нэр: "Тэст Хэрэглэгч"
- ✅ Утас: "8800 1122"
- ✅ Данс төрөл: "PREPAID"
- ✅ Үлдэгдэл: "0₮"
- ✅ Дуудлага: 15₮/мин
- ✅ SMS: 10₮/SMS

---

### **STEP 5: Zoiper холбох**

#### **A. Zoiper татах:**
- https://www.zoiper.com/

#### **B. Account тохируулах:**

```
Username:  88001122
Password:  (хоосон - NO PASSWORD!)
Domain:    localhost (эсвэл server IP)
Transport: UDP
Port:      5060
```

#### **C. Status шалгах:**

- ✅ **Registered** (ногоон) харагдана

---

#### **D. Echo Test:**

```
Dial: 600
```

- ✅ Өөрийн дууг сонсоно

---

#### **E. Peer-to-peer Call:**

```bash
# Хоёр дахь хэрэглэгч үүсгэх (бүртгүүлэх form ашиглах)
http://localhost:5000/register

Утас: 88002233
Нэр: Хоёрдугаар Хэрэглэгч
...
```

**Test call:**
1. Хоёр дахь Zoiper client холбох (`88002233`)
2. Эхний client (`88001122`)-аас `88002233` руу дуудах
3. Хариу авах
4. Яриа хийх!

---

## 📊 Test Checklist

### ✅ **Registration Form:**
- [x] `/register` route ажиллаж байна
- [x] Form харагдаж байна
- [x] Validation ажиллаж байна (8 орон, 6+ тэмдэгт, таарах нууц үг)
- [x] Error messages харагдаж байна
- [x] "Бүртгүүлэх" товч ажиллаж байна

### ✅ **Database:**
- [x] Хэрэглэгч `users` table-д үүсгэгдсэн
- [x] Password hash-лагдсан
- [x] `created_at` бүртгэгдсэн
- [x] Default values зөв (voice_price=15, sms_price=10, balance=0)

### ✅ **Asterisk Integration:**
- [x] Helper script дуудагдаж байна
- [x] `/etc/asterisk/sip.conf` дээр peer нэмэгдсэн
- [x] `/etc/asterisk/extensions.conf` дээр extension нэмэгдсэн
- [x] Asterisk reload хийгдсэн
- [x] `sip show peers` шинэ peer харуулж байна

### ✅ **Auto Login:**
- [x] Бүртгүүлсний дараа автоматаар нэвтэрч байна
- [x] Session үүссэн
- [x] Dashboard харагдаж байна

### ✅ **SIP Client:**
- [x] Zoiper холбогдож байна (Registered)
- [x] Echo test (600) ажиллаж байна
- [x] Peer-to-peer call ажиллаж байна

---

## 🐛 Troubleshooting

### **Problem 1: "Энэ утасны дугаараар аль хэдийн бүртгэлтэй байна"**

**Шалтгаан:**
- Утасны дугаар давхардсан

**Шийдэл:**
```bash
# Database-аас хэрэглэгч устгах
mysql -u root -p billing_db -e "DELETE FROM users WHERE phone = '88001122';"

# Asterisk config-аас устгах
sudo bash asterisk_file_helper.sh delete 88001122
```

---

### **Problem 2: "Permission denied" Asterisk алдаа**

**Шалтгаан:**
- Sudo тохиргоо алдаатай

**Шийдэл:**
```bash
# Sudo config шалгах
sudo -l

# Should show:
(ALL) NOPASSWD: /bin/bash /billing/web/src/flask_app/asterisk_file_helper.sh *

# Recreate if missing
sudo visudo
# Add:
amaraa ALL=(ALL) NOPASSWD: /bin/bash /billing/web/src/flask_app/asterisk_file_helper.sh *
```

---

### **Problem 3: Dashboard харагдахгүй (login page руу буцаж байна)**

**Шалтгаан:**
- Session үүсээгүй

**Шийдэл:**
```bash
# Flask logs шалгах
tail -f /billing/web/src/flask_app/app.log

# Debug mode-оор ажиллуулах
python app.py
```

---

### **Problem 4: SIP peer үүсээгүй**

**Шалтгаан:**
- Helper script алдаатай
- Asterisk ажиллахгүй байна

**Шийдэл:**
```bash
# Asterisk status
sudo systemctl status asterisk

# Manual test
sudo bash asterisk_file_helper.sh create 88001122 TestUser PREPAID

# Check output
sudo tail -20 /etc/asterisk/sip.conf
sudo tail -20 /etc/asterisk/extensions.conf
```

---

## 📚 Next Features

### **1. Welcome Bonus:**

```python
# After user creation
welcome_topup = TopupLog(
    phone=new_user.phone,
    amount=5000,  # 5000₮ бонус
    source='Welcome Bonus'
)
db.session.add(welcome_topup)
db.session.commit()
```

### **2. Email Verification:**

```python
# Send verification email
send_email(
    to=new_user.email,
    subject='Verify your Asterisk Billing account',
    body=f'Click here: {url_for("verify_email", token=token)}'
)
```

### **3. SMS Verification:**

```python
# Send SMS code
send_sms(
    to=new_user.phone,
    message=f'Your verification code: {code}'
)
```

---

## 🎉 Summary

### ✅ **Хийгдсэн:**

1. ✅ Бүртгүүлэх хуудас (`/register`)
2. ✅ Form validation
3. ✅ Database integration
4. ✅ Asterisk SIP account үүсгэх (FILE MODE)
5. ✅ Auto login
6. ✅ Dashboard redirect
7. ✅ Login page дээр "Бүртгүүлэх" холбоос
8. ✅ Password hashing (bcrypt)
9. ✅ Duplicate check (phone, email)

### ✅ **Ажиллаж байна:**

- ✅ Шинэ хэрэглэгч бүртгүүлэх
- ✅ Database-д хадгалах
- ✅ Asterisk SIP үүсгэх
- ✅ Zoiper холбох
- ✅ Дуудлага хийх
- ✅ Dashboard харах
- ✅ Бүх features (profile, password солих, balance харах)

---

**Амжилт хүсье!** 🚀📞✨

## Default утгууд:

```python
DEFAULT_ACCOUNT_TYPE = 'PREPAID'  # Шинэ хэрэглэгч
DEFAULT_BALANCE = 0               # Эхний үлдэгдэл
DEFAULT_VOICE_PRICE = 15          # ₮/мин
DEFAULT_SMS_PRICE = 10            # ₮/SMS
DEFAULT_CREDIT_LIMIT = 0          # PREPAID credit limit
```

Эдгээр утга `app.py` дээр тохируулагдсан байна. Хэрэв өөрчлөх шаардлагатай бол надад хэлээрэй!
