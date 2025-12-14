# 🔐 Google OAuth 2.0 - Ажиллуулах Заавар

Google OAuth 2.0 нэвтрэх систем бүрэн суулгагдлаа!

---

## ✅ Одоогийн байдал

### Таны Google OAuth Credentials:

```
Client ID: 1006703518768-gb5o569kji4je6c2goaae51efa5kg16a.apps.googleusercontent.com
Client Secret: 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
```

✅ Энэ credentials `.env` файлд хадгалагдсан байна.

---

## 🚀 Ажиллуулах алхамууд

### Алхам 1: Dependencies суулгах

```bash
cd flask_app
pip install -r requirements.txt
```

**Суулгагдах packages:**
- Flask 3.0.0
- Flask-SQLAlchemy
- Flask-Bcrypt  
- PyMySQL
- **requests** (OAuth-д шаардлагатай)
- python-dotenv

---

### Алхам 2: Database Migration

OAuth fields (oauth_provider, oauth_id, avatar_url) нэмэх:

```bash
mysql -u root -p1234 < migrations/add_oauth_fields.sql
```

**Эсвэл MySQL дотор шууд:**

```sql
USE billing_db;

ALTER TABLE users
ADD COLUMN oauth_provider VARCHAR(20) NULL COMMENT 'OAuth provider: google',
ADD COLUMN oauth_id VARCHAR(255) NULL COMMENT 'Google User ID',
ADD COLUMN avatar_url VARCHAR(500) NULL COMMENT 'Profile picture URL',
ADD INDEX idx_oauth_provider (oauth_provider),
ADD INDEX idx_oauth_id (oauth_id);
```

**Шалгах:**

```sql
SHOW COLUMNS FROM users LIKE 'oauth%';
```

Хүлээгдэж буй үр дүн:
```
oauth_provider | varchar(20)  | YES
oauth_id       | varchar(255) | YES  
avatar_url     | varchar(500) | YES
```

---

### Алхам 3: Google Cloud Console тохируулах

✅ **Таны credentials аль хэдийн бэлэн!** Гэхдээ Redirect URI нэмэх хэрэгтэй:

#### 1. Google Cloud Console нээх:
```
https://console.cloud.google.com/
```

#### 2. Project сонгох:
- Та Client ID үүсгэсэн project-оо сонгох

#### 3. APIs & Services → Credentials нээх

#### 4. OAuth 2.0 Client ID сонгох:
- Таны Client ID: `1006703518768-gb5o569kji4je6c2goaae51efa5kg16a`

#### 5. "Authorized redirect URIs" нэмэх:

**Заавал нэмэх redirect URIs:**

```
http://localhost:5000/oauth/google/callback
http://127.0.0.1:5000/oauth/google/callback
```

**Production-д (domain-тэй бол):**
```
https://yourdomain.com/oauth/google/callback
```

#### 6. "OAuth consent screen" тохируулах:

- **User Type:** External
- **App name:** Asterisk Billing System
- **User support email:** Таны email
- **Developer contact:** Таны email
- **Scopes:** 
  - `openid`
  - `email`
  - `profile`

#### 7. "Test users" нэмэх (Development байхад):

Testing mode-д байхад та test user нэмэх хэрэгтэй:
- "OAuth consent screen" → "Test users" → "Add users"
- Таны Gmail address нэмэх

---

### Алхам 4: Flask Application ажиллуулах

```bash
cd flask_app
python app.py
```

**Хүлээгдэж буй үр дүн:**

```
✅ Database tables амжилттай үүсгэгдлээ!
 * Running on http://0.0.0.0:5000
 * Debug mode: on
```

---

### Алхам 5: Google OAuth туршиж үзэх

#### 1. Browser нээх:
```
http://localhost:5000/login
```

#### 2. Login хуудас дээр:

Та 3 сонголттой:

**Сонголт 1: Phone + Password** (хуучин арга)
```
Phone: 77112233
Password: 77112233
```

**Сонголт 2: Google OAuth** (шинэ!)
- "Google-ээр нэвтрэх" товч дарах
- Google account сонгох
- Зөвшөөрөх
- Автоматаар dashboard руу орно

---

## 🔄 Google OAuth Flow

### Яаж ажилладаг:

```
1. Хэрэглэгч "Google-ээр нэвтрэх" дарна
   ↓
2. Google нэвтрэх хуудас руу шилжинэ
   ↓
3. Google account сонгоно
   ↓
4. "Зөвшөөрөх" дарна (email, profile)
   ↓
5. Буцаж localhost:5000/oauth/google/callback руу ирнэ
   ↓
6. Flask authorization code-ыг access token болгоно
   ↓
7. Google API-аас user info авна (email, name, picture)
   ↓
8. Database шалгана:
   - Google ID байвал → нэвтрүүлнэ
   - Email байвал → Google холбоно
   - Шинэ бол → шинэ user үүсгэнэ (5000₮ welcome bonus!)
   ↓
9. Session үүсгээд dashboard руу оруулна
```

---

## 🗄️ Database Structure

### Шинээр нэмэгдсэн хэрэглэгч:

```sql
SELECT 
    phone, 
    name, 
    email, 
    oauth_provider, 
    oauth_id, 
    avatar_url,
    balance
FROM users
WHERE oauth_provider = 'google';
```

**Жишээ үр дүн:**

| phone     | name         | email              | oauth_provider | oauth_id      | balance |
|-----------|--------------|-------------------|---------------|---------------|---------|
| G1234567  | John Doe     | john@gmail.com    | google        | 123456789012  | 5000    |

**Welcome Bonus:**
```sql
SELECT * FROM topup_logs WHERE source LIKE '%Google%';
```

---

## 🧪 Testing Scenarios

### Сценари 1: Анхны нэвтрэлт (шинэ хэрэглэгч)

1. "Google-ээр нэвтрэх" дарах
2. Gmail account сонгох (тест user байх ёстой)
3. Зөвшөөрөх
4. ✅ Шинэ user үүсгэгдэнэ
5. ✅ 5000₮ welcome bonus авна
6. ✅ Dashboard нээгдэнэ

### Сценари 2: Дахин нэвтрэх (өмнө нь бүртгүүлсэн)

1. Адилхан Google account ашиглах
2. ✅ Шууд нэвтэрнэ (шинэ user үүсгэхгүй)
3. ✅ Dashboard нээгдэнэ

### Сценари 3: Email давхцах (phone + Google)

1. Phone-ээр бүртгүүлсэн (john@gmail.com)
2. Google-ээр нэвтрэх (john@gmail.com)
3. ✅ Хуучин дансыг Google OAuth-тай холбоно
4. ✅ Дараа нь хоёуланг нь ашиглаж болно

---

## 🎯 OAuth vs Password Login

| Онцлог | Password Login | Google OAuth |
|--------|---------------|--------------|
| Хурд | Удаан (password оруулах) | Хурдан (1-click) |
| Аюулгүй байдал | Bcrypt hash | Google 2FA дэмжинэ |
| User Experience | Энгийн | Шилдэг |
| Бүртгэл | Phone + Password | Зөвхөн Google |

---

## 🔍 Debugging

### Алдаа гарвал:

**1. "Invalid OAuth state" алдаа:**
```python
# Session-д state хадгалагдаагүй
# Шалтгаан: Cookie disabled эсвэл session timeout
# Шийдэл: Browser cookie enable хий
```

**2. "Token error" алдаа:**
```python
# Client Secret буруу эсвэл Redirect URI таарахгүй
# Шалтгаан: Google Console дотор redirect URI нэмээгүй
# Шийдэл: http://localhost:5000/oauth/google/callback нэм
```

**3. "Google нэвтрэх алдаа":**
```python
# Network эсвэл Database алдаа
# Шалтгаан: MySQL унасан эсвэл OAuth fields үүсээгүй
# Шийдэл: Migration дахин ажиллуулах
```

### Debug mode:

`app.py` дотор:

```python
# OAuth Error харах
try:
    ...
except Exception as e:
    print(f"OAuth Error: {e}")  # Console дээр харагдана
```

---

## 📊 Success Indicators

### Амжилттай суулгагдсан эсэхийг яаж мэдэх:

✅ **1. Dependencies суулгагдсан:**
```bash
pip list | grep requests
# requests 2.31.0 гэж харагдвал OK
```

✅ **2. Database migration амжилттай:**
```sql
SHOW COLUMNS FROM users LIKE 'oauth%';
# 3 багана харагдвал OK
```

✅ **3. .env файл зөв:**
```bash
cat .env | grep GOOGLE
# Client ID болон Secret харагдвал OK
```

✅ **4. Google login товчлуур ажиллаж байна:**
```
http://localhost:5000/login
→ "Google-ээр нэвтрэх" товчлуур харагдана
→ Дарахад Google нэвтрэх хуудас нээгдэнэ
```

✅ **5. Callback route ажиллаж байна:**
```
Google-ээс ирсний дараа:
→ Dashboard нээгдэнэ
→ Хэрэглэгчийн нэр харагдана
→ Balance 5000₮ (шинэ user бол)
```

---

## 🎉 Final Check

### Туршиж үзээрэй!

```bash
# Terminal 1: Flask server
cd flask_app
python app.py

# Terminal 2: Database шалгах
mysql -u root -p1234
USE billing_db;
SELECT * FROM users WHERE oauth_provider = 'google';

# Browser:
http://localhost:5000/login
# → "Google-ээр нэвтрэх" дарах
# → Google account сонгох
# → Зөвшөөрөх
# → Dashboard харагдана! 🎉
```

---

## 📞 Support

### Асуудал гарвал:

1. **Console лог шалгах:**
   ```bash
   python app.py
   # Алдааны мессеж харагдана
   ```

2. **Database шалгах:**
   ```sql
   SELECT * FROM users ORDER BY id DESC LIMIT 5;
   ```

3. **Google Cloud Console шалгах:**
   - Redirect URI зөв эсэхийг шалгах
   - Test user нэмэгдсэн эсэхийг шалгах

---

**Амжилт хүсье!** 🚀

Google OAuth 2.0 бүрэн ажиллахад бэлэн байна! ✅
