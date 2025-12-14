# 🗄️ MySQL Database Суулгах болон Холбох Заавар

Asterisk Billing System-ийг MySQL database-д холбох бүрэн заавар.

---

## 📋 Хэрэгцээт зүйлс

✅ **MySQL Server** суусан байх (XAMPP/WAMP/MAMP эсвэл standalone)  
✅ **phpMyAdmin** эсвэл MySQL Workbench  
✅ **Python 3.7+**  
✅ **billing_db** database үүсгэсэн байх  

---

## 🚀 АЛХАМ 1: Python Dependencies суулгах

```bash
cd flask_app
pip install -r requirements.txt
```

**Суулгагдах packages:**
- Flask 3.0.0
- Flask-SQLAlchemy (Database ORM)
- PyMySQL (MySQL driver)
- Flask-Bcrypt (Password hashing)

---

## 🗄️ АЛХАМ 2: Database бэлтгэх

### Арга 1: phpMyAdmin ашиглах

1. **XAMPP/WAMP эхлүүлэх**
   - Apache ✅
   - MySQL ✅

2. **phpMyAdmin нээх**
   ```
   http://localhost/phpmyadmin
   ```

3. **billing_db үүссэн эсэхийг шалгах**
   - Зүүн талын жагсаалтаас `billing_db` харагдах ёстой
   - Хэрэв байхгүй бол:
     - "New" дарж
     - Database name: `billing_db`
     - Collation: `utf8mb4_unicode_ci`
     - "Create" дарах

4. **Одоо байгаа хүснэгтүүд шалгах**
   ```
   ✅ users
   ✅ call_cdr
   ✅ sms_cdr
   ✅ topup_logs
   ❓ monthly_bills (шинээр үүсэх)
   ```

---

### Арга 2: MySQL Command Line

```bash
mysql -u root -p
```

Password оруулсны дараа:

```sql
-- Database үүсгэх (хэрэв байхгүй бол)
CREATE DATABASE IF NOT EXISTS billing_db 
CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Database сонгох
USE billing_db;

-- Хүснэгтүүд харах
SHOW TABLES;
```

---

## 🔧 АЛХАМ 3: Database Migration ажиллуулах

Migration scripts нь таны одоо байгаа хүснэгтүүдийг засварлаад шинэ хүснэгт үүсгэнэ.

```bash
cd flask_app
python database_setup.py
```

**Энэ script дараах зүйлийг хийнэ:**

1. ✅ MySQL холболт шалгах
2. ✅ `users` хүснэгтэд `name`, `email`, `account_id` багана нэмэх
3. ✅ `monthly_bills` хүснэгт үүсгэх (POSTPAID төлбөр)
4. ✅ Index болон Foreign Key үүсгэх

**Амжилттай дууссан үед:**
```
✅ users хүснэгт амжилттай засварлагдлаа!
✅ monthly_bills хүснэгт амжилттай үүсгэгдлээ!
```

---

## 🌱 АЛХАМ 4: Тест өгөгдөл нэмэх

```bash
python seed_data.py
```

**Энэ script дараах өгөгдлийг нэмнэ:**

✅ **Хэрэглэгчид:**
- 77112233 - Дорж (PREPAID)
- 77110077 - Бат-Эрдэнэ (POSTPAID)

✅ **Дуудлагын түүх** - 12 бичлэг  
✅ **SMS түүх** - 9 бичлэг  
✅ **Цэнэглэлтийн түүх** - 5 бичлэг  
✅ **Сарын төлбөр** - 6 бичлэг (POSTPAID)  

**Хураангуй:**
```
👥 Хэрэглэгчид (2):
   • 77112233     Дорж            PREPAID    100,000₮
   • 77110077     Бат-Эрдэнэ      POSTPAID    98,000₮

📞 Дуудлага: 12 бичлэг
💬 SMS: 9 бичлэг
💰 Цэнэглэлт: 5 бичлэг
```

---

## ▶️ АЛХАМ 5: Flask сервер ажиллуулах

```bash
python app.py
```

**Амжилттай эхэлбэл:**
```
✅ Database tables амжилттай үүсгэгдлээ!
 * Serving Flask app 'app'
 * Running on http://127.0.0.1:5000
```

Browser нээж:
```
http://localhost:5000
```

---

## 🔐 АЛХАМ 6: Нэвтрэх

### PREPAID данс:
```
Утас: 77112233
Нууц үг: 77112233
```

### POSTPAID данс:
```
Утас: 77110077
Нууц үг: 77110077
```

---

## 🛠️ Database Schema

### 1️⃣ **users** хүснэгт

| Багана | Төрөл | Тайлбар |
|--------|-------|---------|
| id | INT | Primary key |
| phone | VARCHAR(20) | Утасны дугаар (UNIQUE) |
| name | VARCHAR(100) | Хэрэглэгчийн нэр |
| email | VARCHAR(100) | Имэйл хаяг |
| account_id | VARCHAR(50) | Данс ID (AST-2024-0001) |
| type | ENUM | PREPAID / POSTPAID |
| password | VARCHAR(100) | Нууц үг (bcrypt hashed) |
| voice_price | INT | Дуудлагын үнэ (секунд) |
| sms_price | INT | SMS үнэ |
| balance | INT | Үлдэгдэл |
| credit_limit | INT | Зөвшөөрөгдсөн хязгаар |
| created_at | TIMESTAMP | Үүсгэсэн огноо |

---

### 2️⃣ **call_cdr** хүснэгт (Дуудлагын бичлэг)

| Багана | Төрөл | Тайлбар |
|--------|-------|---------|
| id | INT | Primary key |
| src_id | VARCHAR(20) | Илгээгч дугаар |
| dst_id | VARCHAR(20) | Хүлээн авагч дугаар |
| status | VARCHAR(20) | ANSWERED/MISSED/FAILED |
| called_sec | INT | Дуудлагын хугацаа (секунд) |
| call_charge | INT | Төлбөр |
| call_date | DATETIME | Дуудсан огноо |

---

### 3️⃣ **sms_cdr** хүснэгт (SMS бичлэг)

| Багана | Төрөл | Тайлбар |
|--------|-------|---------|
| id | INT | Primary key |
| src_id | VARCHAR(20) | Илгээгч дугаар |
| dst_id | VARCHAR(20) | Хүлээн авагч дугаар |
| sms_charge | INT | Төлбөр |
| sms_date | DATETIME | Илгээсэн огноо |

---

### 4️⃣ **topup_logs** хүснэгт (Цэнэглэлт)

| Багана | Төрөл | Тайлбар |
|--------|-------|---------|
| id | INT | Primary key |
| phone | VARCHAR(20) | Утасны дугаар |
| amount | INT | Мөнгөн дүн |
| source | VARCHAR(50) | Card/ADMIN/manual |
| created_at | DATETIME | Цэнэглэсэн огноо |

---

### 5️⃣ **monthly_bills** хүснэгт (Сарын төлбөр - POSTPAID)

| Багана | Төрөл | Тайлбар |
|--------|-------|---------|
| id | INT | Primary key |
| phone | VARCHAR(20) | Утасны дугаар (FK) |
| year | INT | Жил |
| month | INT | Сар (1-12) |
| month_name_mn | VARCHAR(50) | Арванхоёрдугаар сар |
| month_name_en | VARCHAR(50) | December |
| credit_limit | INT | Зөвшөөрөгдсөн хязгаар |
| billed_amount | INT | Нэхэмжилсэн дүн |
| paid_amount | INT | Төлсөн дүн |
| status | ENUM | PAID/UNPAID/OVERDUE |
| due_date | DATE | Төлөх хугацаа |
| paid_date | DATETIME | Төлсөн огноо |

---

## 🔒 Password Hashing

Flask-Bcrypt ашиглаж password-уудыг аюулгүй хадгалдаг:

```python
# Password hash үүсгэх
hashed = bcrypt.generate_password_hash('password123')

# Password шалгах
bcrypt.check_password_hash(hashed, 'password123')  # True
```

**Одоогийн passwords** (plain text - migration хугацаанд):
- 77112233: `77112233`
- 77110077: `77110077`

**Production-д** password-ууд заавал bcrypt hash болгох!

---

## 🔄 Database Config засварлах

`config.py` файл дотор:

```python
MYSQL_HOST = 'localhost'
MYSQL_PORT = 3306
MYSQL_USER = 'root'
MYSQL_PASSWORD = '1234'  # ⬅️ Энийг өөрчил
MYSQL_DB = 'billing_db'
```

Эсвэл **Environment Variables** ашиглах:

```bash
export MYSQL_HOST=localhost
export MYSQL_PORT=3306
export MYSQL_USER=root
export MYSQL_PASSWORD=your_password
export MYSQL_DB=billing_db
```

---

## ⚠️ Түгээмэл асуудлууд

### 1️⃣ "No module named 'pymysql'"

**Шийдэл:**
```bash
pip install PyMySQL
```

---

### 2️⃣ "Can't connect to MySQL server"

**Шалгах:**
- XAMPP/WAMP MySQL эхэлсэн эсэх
- Port 3306 ашиглагдаж байгаа эсэх
- Password зөв эсэх

```bash
# MySQL ажиллаж байгаа эсэхийг шалгах
netstat -an | findstr 3306  # Windows
netstat -an | grep 3306     # Mac/Linux
```

---

### 3️⃣ "Table doesn't exist"

**Шийдэл:**
```bash
python database_setup.py  # Migration дахин ажиллуулах
```

---

### 4️⃣ "Access denied for user"

**Шийдэл:**
- phpMyAdmin дээр "User accounts" шалгах
- `root` хэрэглэгчийн нууц үг зөв эсэхийг баталгаажуулах
- `config.py` дотор password засах

---

## 📊 Database шалгах SQL Commands

```sql
-- Хэрэглэгчид
SELECT phone, name, type, balance FROM users;

-- Дуудлагын нийт төлбөр
SELECT SUM(call_charge) as total FROM call_cdr WHERE src_id = '77112233';

-- SMS нийт төлбөр
SELECT SUM(sms_charge) as total FROM sms_cdr WHERE src_id = '77112233';

-- Цэнэглэсэн нийт дүн
SELECT SUM(amount) as total FROM topup_logs WHERE phone = '77112233';

-- Сарын төлбөр
SELECT * FROM monthly_bills WHERE phone = '77110077' ORDER BY year DESC, month DESC;
```

---

## 🎯 Дараагийн алхмууд

1. ✅ **Password bcrypt hash болгох**
2. ✅ **PREPAID monthly summary үүсгэх**
3. ✅ **Real-time balance update**
4. ✅ **Admin panel (хэрэв шаардлагатай)**
5. ✅ **Production deployment**

---

## 📞 Тусламж

Асуудал гарвал:
1. `python database_setup.py` дахин ажиллуулах
2. phpMyAdmin дээр tables шалгах
3. Terminal дээрх error message уншиж шийдэх

---

**Амжилт хүсье! 🚀 Database бэлэн боллоо!**
