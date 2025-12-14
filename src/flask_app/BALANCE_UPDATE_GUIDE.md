# 💰 Balance Auto-Update Заавар

Дуудлага/SMS хийхэд дансны үлдэгдэл автоматаар өөрчлөгдөх хоёр арга.

---

## 🎯 Хоёр арга:

### **Арга 1: MySQL Triggers** (Санал болгож байна! ⚡)
- ✅ **Давуу тал:** Хурдан, автомат, бодит database update
- ✅ **Ашиглах:** Production системд
- ⚠️ **Сул тал:** Database-д trigger үүсгэх хэрэгтэй

### **Арга 2: Real-time Calculation** (Одоо идэвхтэй! 📊)
- ✅ **Давуу тал:** Trigger хэрэггүй, SQL query-ээр тооцоолно
- ✅ **Ашиглах:** Development, тест хугацаанд
- ⚠️ **Сул тал:** Dashboard refresh бүрт query ажиллана (удаан)

---

## ✅ Одоогийн байдал

**Арга 2** идэвхтэй байна:
- Dashboard нээх бүрд `calculate_real_time_balance()` ажиллана
- Users хүснэгт дотор balance шинэчлэгдэхгүй
- SQL query-ээр бодит үлдэгдэл тооцоологдоно

---

## 🚀 Арга 1: MySQL Triggers суулгах (САНАЛ БОЛГОЖ БАЙНА!)

### Алхам 1: Migration ажиллуулах

```bash
cd flask_app

# MySQL-д холбогдож triggers үүсгэх
mysql -u root -p billing_db < migrations/003_create_balance_triggers.sql
```

Эсвэл **manual**:

```bash
mysql -u root -p
```

```sql
USE billing_db;
SOURCE migrations/003_create_balance_triggers.sql;
```

---

### Алхам 2: Triggers шалгах

```sql
SHOW TRIGGERS WHERE `Trigger` LIKE 'after_%';
```

**3 triggers үүссэн байх ёстой:**
- ✅ `after_call_insert` - Дуудлага дууссан үед
- ✅ `after_sms_insert` - SMS илгээсэн үед
- ✅ `after_topup_insert` - Цэнэглэлт хийсэн үед

---

### Алхам 3: Тест хийх

```bash
python test_balance_update.py
```

**Энэ script:**
1. ✅ Одоогийн balance харуулна
2. ✅ Тест дуудлага/SMS нэмнэ
3. ✅ Balance өөрчлөгдсөн эсэхийг харуулна
4. ✅ Trigger ажиллаж байгаа эсэхийг шалгана

---

## 📊 Triggers хэрхэн ажилладаг?

### 1️⃣ **Call CDR Insert Trigger**

**PREPAID:**
```sql
UPDATE users 
SET balance = balance - NEW.call_charge
WHERE phone = NEW.src_id;
```

**POSTPAID:**
```sql
UPDATE users 
SET balance = credit_limit - (одоогийн сарын нийт зарцуулалт)
WHERE phone = NEW.src_id;
```

---

### 2️⃣ **SMS CDR Insert Trigger**

Дуудлагатай адилхан, зөвхөн `sms_charge` ашиглана.

---

### 3️⃣ **Topup Insert Trigger**

**PREPAID хэрэглэгчдэд:**
```sql
UPDATE users 
SET balance = balance + NEW.amount
WHERE phone = NEW.phone AND type = 'PREPAID';
```

---

## 🧪 Manual тест (phpMyAdmin эсвэл MySQL Workbench)

### Тест 1: Дуудлага нэмэх (PREPAID)

```sql
-- Эхлэх balance харах
SELECT phone, balance FROM users WHERE phone = '77112233';

-- Тест дуудлага нэмэх
INSERT INTO call_cdr (src_id, dst_id, status, called_sec, call_charge, call_date)
VALUES ('77112233', '99887766', 'ANSWERED', 60, 60, NOW());

-- Balance шинэчлэгдсэн эсэхийг шалгах
SELECT phone, balance FROM users WHERE phone = '77112233';
```

**Хүлээгдэж буй үр дүн:** Balance 60₮-ээр буурна.

---

### Тест 2: Цэнэглэлт нэмэх (PREPAID)

```sql
-- Эхлэх balance харах
SELECT phone, balance FROM users WHERE phone = '77112233';

-- Цэнэглэлт нэмэх
INSERT INTO topup_logs (phone, amount, source, created_at)
VALUES ('77112233', 10000, 'TEST', NOW());

-- Balance шинэчлэгдсэн эсэхийг шалгах
SELECT phone, balance FROM users WHERE phone = '77112233';
```

**Хүлээгдэж буй үр дүн:** Balance 10,000₮-ээр нэмэгдэн��.

---

### Тест 3: SMS нэмэх (POSTPAID)

```sql
-- Эхлэх balance харах (Credit limit - Одоогийн сарын зарцуулалт)
SELECT phone, type, credit_limit, balance FROM users WHERE phone = '77110077';

-- Тест SMS нэмэх
INSERT INTO sms_cdr (src_id, dst_id, sms_charge, sms_date)
VALUES ('77110077', '99887766', 20, NOW());

-- Balance шинэчлэгдсэн эсэхийг шалгах
SELECT phone, type, credit_limit, balance FROM users WHERE phone = '77110077';
```

**Хүлээгдэж буй үр дүн:** Balance 20₮-ээр буурна.

---

## 🔄 Арга 2: Real-time Calculation (Одоо идэвхтэй)

Flask `app.py` дотор:

```python
def calculate_real_time_balance(user):
    """
    PREPAID: Цэнэглэсэн - Зарцуулсан
    POSTPAID: Credit Limit - Одоогийн сарын зарцуулалт
    """
    if user.type == 'PREPAID':
        total_topup = db.session.query(func.sum(TopupLog.amount)).filter(
            TopupLog.phone == user.phone
        ).scalar() or 0
        
        total_calls = db.session.query(func.sum(CallCDR.call_charge)).filter(
            CallCDR.src_id == user.phone
        ).scalar() or 0
        
        total_sms = db.session.query(func.sum(SmsCDR.sms_charge)).filter(
            SmsCDR.src_id == user.phone
        ).scalar() or 0
        
        return total_topup - total_calls - total_sms
    
    else:  # POSTPAID
        # Одоогийн сарын зарцуулалт
        ...
```

**Давуу тал:**
- ✅ Trigger хэрэггүй
- ✅ Бодит өгөгдөл (users.balance дээр үл хамаарах)

**Сул тал:**
- ⚠️ Dashboard refresh бүрт 3-5 SQL query ажиллана
- ⚠️ Олон хэрэглэгчтэй бол удаашралт үүсч болно

---

## 🎯 Аль аргыг сонгох вэ?

| Үзүүлэлт | Triggers | Real-time Calc |
|----------|----------|----------------|
| **Хурд** | ⚡ Маш хурдан | 🐢 Удаан (query олон) |
| **Database update** | ✅ Бодитоор шинэчлэгдэнэ | ❌ Шинэчлэгдэхгүй |
| **Суулгалт** | ⚠️ Trigger үүсгэх | ✅ Шууд ажиллана |
| **Production** | ✅✅✅ Санал болгож байна | ⚠️ Удаашралт |
| **Development** | ✅ Тохиромжтой | ✅✅ Тохиромжтой |

**Санал:** Production руу явахад **Triggers** заавал суулга!

---

## ⚙️ Хоёр аргыг хослуулж ашиглах

### Option 1: Triggers + Real-time check

1. Triggers суулгаад `users.balance` автоматаар шинэчлүүлнэ
2. Flask дотор `calculate_real_time_balance()` хасаад, `user.balance` шууд ашиглана

```python
def get_user_data(phone):
    user = User.query.filter_by(phone=phone).first()
    if not user:
        return None
    
    return {
        'balance': user.balance,  # Triggers шинэчилсэн утга
        # ...
    }
```

### Option 2: Real-time only (Triggers хэрэггүй)

Одоо ингэж ажиллаж байна - Triggers суулгахгүйгээр SQL-ээр тооцоолно.

---

## 🛠️ Triggers устгах (буцаах гэвэл)

```sql
DROP TRIGGER IF EXISTS after_call_insert;
DROP TRIGGER IF EXISTS after_sms_insert;
DROP TRIGGER IF EXISTS after_topup_insert;
```

---

## ✅ Хураангуй

1. **Одоо:** Real-time calculation идэвхтэй (Triggers хэрэггүй)
2. **Дуудлага нэмэхэд:** Dashboard refresh хийвэл balance шинэчлэгдэнэ
3. **Production-д:** Triggers суулгаж автомат update хийлгэ

**Triggers суулгах:**
```bash
mysql -u root -p billing_db < migrations/003_create_balance_triggers.sql
python test_balance_update.py
```

**Тест хийх:**
1. Dashboard нээх (http://localhost:5000)
2. Нэвтрэх: 77112233 / 77112233
3. Balance харах
4. `python test_balance_update.py` ажиллуулж дуудлага нэмэх
5. Dashboard refresh хийж balance шалгах

---

**Амжилт хүсье! 🚀 Balance автоматаар өөрчлөгдөх болно!**
