# 📦 Database Migration Guide

> **Asterisk Billing System v2.0 - Google OAuth 2.0 Migration**

---

## 🎯 Зорилго

Энэ заавар нь **Google OAuth 2.0** функцүүдийг идэвхжүүлэхийн тулд `users` хүснэгтэд шинэ баганууд нэмэх migration суулгах талаар тайлбарласан.

---

## 📋 Шинэ баганууд

Migration дараах баганыг `users` хүснэгтэд нэмнэ:

| Баганын нэр | Төрөл | Утга | Тайлбар |
|------------|-------|------|---------|
| `oauth_provider` | VARCHAR(20) | NULL | OAuth provider: 'google', 'facebook', 'apple' |
| `oauth_id` | VARCHAR(255) | NULL | OAuth user ID from provider |
| `avatar_url` | VARCHAR(500) | NULL | User profile picture URL |

**Indexes:**
- `idx_oauth_provider` - oauth_provider дээр index
- `idx_oauth_id` - oauth_id дээр index

---

## ⚙️ Migration файлын онцлог

✅ **Safe Migration** - Дахин ажиллуулж болно  
✅ **Idempotent** - Багана аль хэдийн байвал алгасна  
✅ **INFORMATION_SCHEMA** ашиглан шалгана  

---

## 🚀 ХУВИЛБАР 1: Автомат Migration (Санал болгох)

### Алхам 1: Эхлүүлэх

```bash
cd flask_app
python database_setup.py
```

### Алхам 2: Үргэлжлүүлэх

```
🚀 ASTERISK BILLING - DATABASE SETUP
============================================================

📌 Одоогийн тохиргоо:
   Host: localhost:3306
   User: root
   Database: billing_db

▶️  Үргэлжлүүлэх үү? (y/n): y
```

### Алхам 3: Хүлээх

```
==================================================
🗄️  DATABASE MIGRATION
==================================================

✅ 'billing_db' database-д холбогдлоо!

📄 migrations/001_alter_users_table.sql ажиллуулж байна...
  ✅ Амжилттай
✅ migrations/001_alter_users_table.sql дууслаа!

📄 migrations/002_create_monthly_bills.sql ажиллуулж байна...
  ✅ Амжилттай
✅ migrations/002_create_monthly_bills.sql дууслаа!

📄 migrations/add_oauth_fields.sql ажиллуулж байна...
  ✅ Амжилттай
  ✅ Амжилттай
  ✅ Амжилттай
✅ migrations/add_oauth_fields.sql дууслаа!

==================================================
✅ БҮГД АМЖИЛТТАЙ!
==================================================
```

### Алхам 4: Шалгах

```
==================================================
АЛХАМ 3: Эцсийн шалгалт
==================================================

🔍 Database холболт шалгаж байна...
   Host: localhost:3306
   User: root
   Database: billing_db

✅ Амжилттай холбогдлоо!

📋 Хүснэгтүүд (5):
   • users               (2 бичлэг)
   • call_cdr            (3 бичлэг)
   • sms_cdr             (2 бичлэг)
   • topup_logs          (1 бичлэг)
   • monthly_bills       (1 бичлэг)

==================================================
🎉 БҮГД БЭЛЭН БОЛЛОО!
==================================================

📌 Дараагийн алхам:
   1. python seed_data.py  (Тест өгөгдөл оруулах)
   2. python app.py         (Flask сервер эхлүүлэх)
   3. http://localhost:5000 (Browser нээх)
```

---

## 🛠️ ХУВИЛБАР 2: Гараар Migration

### Алхам 1: phpMyAdmin нээх

```
http://localhost/phpmyadmin
```

### Алхам 2: Database сонгох

1. Зүүн талын жагсаалтаас `billing_db` дарах
2. Дээд талын "SQL" tab дарах

### Алхам 3: SQL Script хуулах

`migrations/add_oauth_fields.sql` файлын бүх агуулгыг хуулаад SQL талбарт байрлуулах:

```sql
-- OAuth 2.0 Fields нэмэх (Safe Migration - аль хэдийн байвал алгасна)
USE billing_db;

-- Step 1: oauth_provider column шалгаад нэмэх
SET @column_exists = (
    SELECT COUNT(*)
    FROM INFORMATION_SCHEMA.COLUMNS
    WHERE TABLE_SCHEMA = 'billing_db'
      AND TABLE_NAME = 'users'
      AND COLUMN_NAME = 'oauth_provider'
);

SET @sql = IF(@column_exists = 0,
    'ALTER TABLE users ADD COLUMN oauth_provider VARCHAR(20) NULL COMMENT ''OAuth provider: google, facebook, apple'' AFTER created_at',
    'SELECT ''oauth_provider аль хэдийн байна'' AS status'
);
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- ... (бүх код)
```

### Алхам 4: Ажиллуулах

1. "Go" буюу "Ажиллуулах" дарах
2. Хүлээх (2-5 секунд)
3. Ногоон "✓" эсвэл "Query OK" гарч ирнэ

### Алхам 5: Шалгах

**Хүснэгтийн бүтцийг шалгах:**

1. Зүүн талаас `billing_db` → `users` сонгох
2. "Structure" tab дарах
3. Дараах баганууд харагдах ёстой:
   - `oauth_provider` (varchar(20), NULL)
   - `oauth_id` (varchar(255), NULL)
   - `avatar_url` (varchar(500), NULL)

**SQL query-ээр шалгах:**

```sql
SELECT 
    COLUMN_NAME,
    COLUMN_TYPE,
    IS_NULLABLE,
    COLUMN_KEY,
    COLUMN_COMMENT
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_SCHEMA = 'billing_db'
  AND TABLE_NAME = 'users'
  AND COLUMN_NAME IN ('oauth_provider', 'oauth_id', 'avatar_url')
ORDER BY ORDINAL_POSITION;
```

**Амжилттай бол:**

```
+------------------+--------------+-------------+------------+-------------------------------------+
| COLUMN_NAME      | COLUMN_TYPE  | IS_NULLABLE | COLUMN_KEY | COLUMN_COMMENT                      |
+------------------+--------------+-------------+------------+-------------------------------------+
| oauth_provider   | varchar(20)  | YES         | MUL        | OAuth provider: google, facebook... |
| oauth_id         | varchar(255) | YES         | MUL        | OAuth user ID from provider         |
| avatar_url       | varchar(500) | YES         |            | User profile picture URL            |
+------------------+--------------+-------------+------------+-------------------------------------+
```

---

## ✅ Migration амжилттай эсэхийг шалгах

### Шалгалт 1: Python script ашиглах

```bash
python -c "
import pymysql

conn = pymysql.connect(
    host='localhost',
    user='root',
    password='1234',
    database='billing_db'
)

cursor = conn.cursor()
cursor.execute('''
    SELECT COLUMN_NAME 
    FROM INFORMATION_SCHEMA.COLUMNS 
    WHERE TABLE_SCHEMA = 'billing_db' 
      AND TABLE_NAME = 'users' 
      AND COLUMN_NAME IN ('oauth_provider', 'oauth_id', 'avatar_url')
''')

columns = cursor.fetchall()
print(f'✅ Олдсон баганууд: {len(columns)}/3')
for col in columns:
    print(f'   • {col[0]}')

conn.close()
"
```

**Амжилттай бол:**
```
✅ Олдсон баганууд: 3/3
   • oauth_provider
   • oauth_id
   • avatar_url
```

### Шалгалт 2: MySQL CLI

```bash
mysql -u root -p1234 billing_db
```

```sql
DESCRIBE users;
```

**Эсвэл:**

```sql
SHOW COLUMNS FROM users LIKE '%oauth%';
SHOW COLUMNS FROM users LIKE 'avatar%';
```

---

## ⚠️ Асуудал гарвал

### 1️⃣ "Access denied for user 'root'@'localhost'"

**Шийдэл:**
- `database_setup.py` дотор `DB_PASSWORD` засах
- Эсвэл MySQL root password reset хийх

```python
# database_setup.py
DB_PASSWORD = 'your_actual_mysql_password'  # ⬅️ Энд засах
```

### 2️⃣ "Database 'billing_db' doesn't exist"

**Шийдэл:**

1. phpMyAdmin нээх: `http://localhost/phpmyadmin`
2. "New" дарах
3. Database name: `billing_db`
4. Collation: `utf8mb4_general_ci`
5. "Create" дарах

### 3️⃣ "Can't connect to MySQL server"

**Шийдэл:**

1. XAMPP/WAMP Control Panel нээх
2. MySQL "Start" дарах
3. MySQL service ажиллаж байгаа эсэхийг шалгах

**Windows:**
```cmd
netstat -an | findstr 3306
```

**Mac/Linux:**
```bash
netstat -an | grep 3306
```

### 4️⃣ "Table 'users' doesn't exist"

**Шийдэл:**

Эхлээд анхны migration ажиллуулах:

```bash
python database_setup.py
```

**Эсвэл:** phpMyAdmin дээр гараар `users` хүснэгт үүсгэх

### 5️⃣ Migration дахин ажиллуулах

**Асуудал байхгүй!** Safe migration бөгөөд дахин ажиллуулж болно.

```bash
python database_setup.py
```

Багана аль хэдийн байвал дараах мессеж гарна:
```
oauth_provider аль хэдийн байна
oauth_id аль хэдийн байна
avatar_url аль хэдийн байна
```

---

## 🔄 Rollback (Буцаах)

Хэрэв OAuth баганыг устгах шаардлага гарвал:

```sql
USE billing_db;

-- Indexes устгах
ALTER TABLE users DROP INDEX IF EXISTS idx_oauth_provider;
ALTER TABLE users DROP INDEX IF EXISTS idx_oauth_id;

-- Баганууд устгах
ALTER TABLE users DROP COLUMN IF EXISTS oauth_provider;
ALTER TABLE users DROP COLUMN IF EXISTS oauth_id;
ALTER TABLE users DROP COLUMN IF EXISTS avatar_url;

SELECT '✅ OAuth fields устгагдлаа!' AS status;
```

---

## 📊 Migration дарааллын дарааллын жагсаалт

Migration дараах дарааллаар ажилладаг:

1. **001_alter_users_table.sql**
   - `users` хүснэгтийн анхны schema
   - PREPAID/POSTPAID талбарууд

2. **002_create_monthly_bills.sql**
   - `monthly_bills` хүснэгт үүсгэх
   - POSTPAID сарын төлбөр хянах

3. **add_oauth_fields.sql** ⭐ ШИНЭ!
   - Google OAuth 2.0 талбарууд
   - Avatar URL талбар

---

## 🎯 Дараагийн алхмууд

Migration амжилттай суулгасны дараа:

### 1️⃣ .env файл үүсгэх

```bash
cd flask_app
cp .env.example .env
```

`.env` файл засах:

```bash
SECRET_KEY=your_random_secret_key_minimum_32_chars
GOOGLE_CLIENT_ID=your_google_client_id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your_google_client_secret
```

### 2️⃣ Google Cloud Console тохируулах

1. https://console.cloud.google.com руу орох
2. Шинэ project үүсгэх
3. "APIs & Services" → "Credentials"
4. "OAuth 2.0 Client ID" үүсгэх
5. Redirect URIs нэмэх:
   ```
   http://localhost:5000/oauth/callback
   http://127.0.0.1:5000/oauth/callback
   ```

### 3️⃣ Dependencies суулгах

```bash
pip install -r requirements.txt
```

Шинэ packages:
- `google-auth`
- `google-auth-oauthlib`
- `google-auth-httplib2`
- `python-dotenv`

### 4️⃣ Flask сервер эхлүүлэх

```bash
python app.py
```

### 5️⃣ Туршаж үзэх

1. Browser: `http://localhost:5000`
2. Login page дээр "Continue with Google 🚀" дарах
3. Google account сонгох
4. OAuth Setup page-д утас/багц сонгох
5. Dashboard-руу шууд ордог

---

## 📚 Холбогдох заавар

- **QUICK_START.md** - Хурдан эхлүүлэх заавар
- **DATABASE_GUIDE.md** - MySQL дэлгэрэнгүй заавар
- **CHANGELOG.md** - v2.0 өөрчлөлтүүд
- **TEST_CHECKLIST.md** - Тест хийх заавар

---

## ✨ Нэмэлт мэдээлэл

### Migration файлын байршил

```
flask_app/
└── migrations/
    ├── 001_alter_users_table.sql      ← v1.0
    ├── 002_create_monthly_bills.sql   ← v1.0
    └── add_oauth_fields.sql           ← v2.0 ⭐ ШИНЭ!
```

### Database Schema (OAuth дараа)

```sql
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    phone VARCHAR(20) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    name VARCHAR(100),
    email VARCHAR(100),
    type ENUM('PREPAID', 'POSTPAID') DEFAULT 'PREPAID',
    balance DECIMAL(10, 2) DEFAULT 0.00,
    credit_limit DECIMAL(10, 2) DEFAULT 0.00,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- OAuth 2.0 Fields (v2.0)
    oauth_provider VARCHAR(20) NULL COMMENT 'OAuth provider: google, facebook, apple',
    oauth_id VARCHAR(255) NULL COMMENT 'OAuth user ID from provider',
    avatar_url VARCHAR(500) NULL COMMENT 'User profile picture URL',
    
    -- Indexes
    INDEX idx_oauth_provider (oauth_provider),
    INDEX idx_oauth_id (oauth_id)
);
```

---

**Бэлэн! Google OAuth 2.0 migration амжилттай суусан! 🎉**

**Дараагийн алхам:** `.env` файл тохируулах → Flask эхлүүлэх → Google-ээр нэвтрэх туршаж үзэх
