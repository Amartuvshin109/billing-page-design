# ⚠️ Асуудал шийдэх заавар

> **Flask сервер асахгүй, алдаа гарч байвал энэ заавар уншаарай**

---

## 🔥 Асуудал 1: Flask сервер асаад шууд унтрах

### Шалтгаан:
- Python import алдаа
- Database холболт амжилтгүй
- .env файл байхгүй
- Port эзэлсэн

### Шийдэл:

#### 1️⃣ Terminal дээр алдааг харах

```bash
cd flask_app
python app.py
```

Алдааг бүтнээр харах!

#### 2️⃣ MySQL Server ажиллуулах

XAMPP/WAMP Control Panel:
- ✅ **MySQL Start** дарах
- ✅ "Running" гэсэн төлөв харагдах ёстой

#### 3️⃣ .env файл шалгах

```bash
# flask_app folder дотор байгаа эсэхийг шалгах
ls -la .env     # Mac/Linux
dir .env        # Windows
```

Байхгүй бол:
```bash
cp .env.example .env
```

#### 4️⃣ Dependencies суулгах

```bash
pip install -r requirements.txt
```

#### 5️⃣ Database шалгах

```bash
python -c "import pymysql; conn = pymysql.connect(host='localhost', user='root', password='1234', database='billing_db'); print('✅ Холболт амжилттай!')"
```

Алдаа гарвал:
- MySQL password `.env` файлд зөв эсэхийг шалгах
- `billing_db` database үүсгэсэн эсэхийг шалгах (phpMyAdmin)

---

## 🔥 Асуудал 2: Google OAuth "Error 401: invalid_client"

### Шалтгаан:
- GOOGLE_CLIENT_ID буруу эсвэл байхгүй
- GOOGLE_CLIENT_SECRET буруу эсвэл байхгүй
- Authorized redirect URIs зөв тохируулаагүй

### Шийдэл:

#### 1️⃣ .env файл засах

`.env` файл нээгээд дараах мөрүүдийг засах:

```bash
GOOGLE_CLIENT_ID=123456789-abcdefghijklmnop.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=GOCSPX-AbCdEfGhIjKlMnOpQrStUvWxYz
```

⚠️ **"your-google-client-id" гэх мэт dummy утга байвал Google OAuth ажиллахгүй!**

#### 2️⃣ Google Cloud Console тохируулах

1. https://console.cloud.google.com руу орох
2. Project сонгох эсвэл шинэ үүсгэх
3. **APIs & Services** → **Credentials**
4. **Create Credentials** → **OAuth 2.0 Client ID**
5. Application type: **Web application**
6. Name: `Asterisk Billing OAuth Client`
7. **Authorized redirect URIs** хэсэгт дараах 2 URI нэмэх:
   ```
   http://localhost:5000/oauth/google/callback
   http://127.0.0.1:5000/oauth/google/callback
   ```
8. **Create** дарах
9. Client ID болон Client Secret хуулж `.env` файлд оруулах

#### 3️⃣ Flask сервер дахин эхлүүлэх

```bash
# Ctrl+C дарж сервер зогсоох
# Дахин эхлүүлэх
python app.py
```

#### 4️⃣ Browser cache цэвэрлэх

- Chrome: Ctrl+Shift+Delete → Cookies and cached images
- Incognito/Private window ашиглах

---

## 🔥 Асуудал 3: "Access denied for user 'root'@'localhost'"

### Шалтгаан:
MySQL root password буруу

### Шийдэл:

#### .env файл засах:

```bash
DB_PASSWORD=your_actual_mysql_password
```

#### MySQL password олох (Windows XAMPP):

1. XAMPP → MySQL → Config → my.ini
2. Хайлт хийх: `password`
3. Password харах

Эсвэл phpMyAdmin дээр password солих:
```sql
ALTER USER 'root'@'localhost' IDENTIFIED BY '1234';
FLUSH PRIVILEGES;
```

---

## 🔥 Асуудал 4: "Database 'billing_db' doesn't exist"

### Шийдэл:

#### 1️⃣ phpMyAdmin дээр database үүсгэх

1. http://localhost/phpmyadmin нээх
2. "New" дарах
3. Database name: `billing_db`
4. Collation: `utf8mb4_general_ci`
5. "Create" дарах

#### 2️⃣ Migration ажиллуулах

```bash
python database_setup.py
```

---

## 🔥 Асуудал 5: "No module named 'dotenv'"

### Шалтгаан:
python-dotenv суулгаагүй

### Шийдэл:

```bash
pip install python-dotenv
```

Эсвэл:
```bash
pip install -r requirements.txt
```

---

## 🔥 Асуудал 6: "No module named 'google.oauth2'"

### Шалтгаан:
Google OAuth packages суулгаагүй

### Шийдэл:

```bash
pip install google-auth google-auth-oauthlib google-auth-httplib2
```

---

## 🔥 Асуудал 7: Port 5000 эзэлсэн

### Шалтгаан:
Өөр програм 5000 port ашиглаж байна

### Шийдэл:

#### Хувилбар 1: Өөр port ашиглах

`app.py` сүүлийн мөр засах:
```python
app.run(debug=True, host='0.0.0.0', port=8000)
```

Browser: `http://localhost:8000`

#### Хувилбар 2: Process устгах

**Windows:**
```cmd
netstat -ano | findstr :5000
taskkill /PID <process_id> /F
```

**Mac/Linux:**
```bash
lsof -i :5000
kill -9 <PID>
```

---

## 🔥 Асуудал 8: "Can't connect to MySQL server"

### Шалтгаан:
MySQL Server ажиллахгүй байна

### Шийдэл:

#### 1️⃣ XAMPP/WAMP эхлүүлэх

Control Panel:
- MySQL **Start** дарах
- "Running" төлөв харагдах хүртэл хүлээх

#### 2️⃣ Port шалгах

**Windows:**
```cmd
netstat -an | findstr 3306
```

**Mac/Linux:**
```bash
netstat -an | grep 3306
```

Харагдахгүй бол MySQL ажиллахгүй байна!

---

## 🔥 Асуудал 9: Login дарсан ч dashboard орохгүй

### Шалтгаан:
- Утасны дугаар эсвэл password буруу
- Database дотор хэрэглэгч байхгүй

### Шийдэл:

#### 1️⃣ Тест өгөгдөл үүсгэх

```bash
python seed_data.py
```

#### 2️⃣ Тест account-ууд:

```
PREPAID:  77112233 / 77112233
POSTPAID: 77110077 / 77110077
```

#### 3️⃣ Database шалгах

phpMyAdmin:
```sql
SELECT phone, password, type FROM users;
```

---

## 🔥 Асуудал 10: Migration ажиллахгүй

### Шалтгаан:
- SQL syntax алдаа
- Database privileges дутуу

### Шийдэл:

#### Дэлгэрэнгүй заавар:
```
MIGRATION_GUIDE.md уншаарай
```

#### Хурдан:
```bash
python run_migration.py
```

---

## 🆘 Бусад асуудал

### Бүгдийг шалгах checklist:

```bash
# 1. MySQL Server ажиллаж байгаа эсэх
# XAMPP/WAMP Control Panel → MySQL → Running

# 2. billing_db database байгаа эсэх
# http://localhost/phpmyadmin → billing_db

# 3. .env файл байгаа эсэх
ls .env     # flask_app folder дотор

# 4. Dependencies суулгасан эсэх
pip list | grep Flask
pip list | grep PyMySQL

# 5. Python version шалгах
python --version    # 3.7+ байх ёстой

# 6. Terminal дээр бүтэн алдааг уншаарай!
python app.py
```

---

## 📞 Туслах command-ууд

### Environment шалгах:
```bash
python -c "import sys; print(f'Python: {sys.version}'); import flask; print(f'Flask: {flask.__version__}')"
```

### Database холболт шалгах:
```bash
python -c "from config import config; c = config['development']; print(f'DB: mysql://{c.MYSQL_USER}@{c.MYSQL_HOST}:{c.MYSQL_PORT}/{c.MYSQL_DB}')"
```

### .env файл уншигдаж байгаа эсэх:
```bash
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print(f'CLIENT_ID: {os.environ.get(\"GOOGLE_CLIENT_ID\", \"NOT SET\")}')"
```

---

## 📚 Холбогдох заавар

- **QUICK_START.md** - Хурдан эхлүүлэх
- **MIGRATION_GUIDE.md** - Database migration
- **README.md** - Системийн танилцуулга
- **DOCS_INDEX.md** - Бүх баримт бичиг

---

**Асуудал шийдэгдсэнгүй бол:**

1. Terminal дээр гарсан алдааг бүтнээр хуулаарай
2. `.env` файлыг шалгаарай
3. MySQL Server ажиллаж байгаа эсэхийг шалгаарай
4. GitHub Issues үүсгээрэй

---

**Амжилт хүсье! 🎉**
