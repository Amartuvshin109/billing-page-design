# 🎉 MySQL Database Setup - Хураангуй

Asterisk Billing System-ийг MySQL database-д амжилттай холболоо!

---

## ✅ Хийгдсэн зүйлс

### 1️⃣ **SQL Migration Scripts**
```
✅ migrations/001_alter_users_table.sql
   - users хүснэгтэд name, email, account_id багана нэмэх
   - Unique index үүсгэх
   - Default утга оноох

✅ migrations/002_create_monthly_bills.sql
   - monthly_bills хүснэгт үүсгэх
   - Foreign key холбоос
   - Demo POSTPAID төлбөрийн түүх
```

---

### 2️⃣ **Database Configuration**
```
✅ config.py
   - MySQL холболтын тохиргоо
   - Development / Production config
   - Environment variables дэмжлэг
```

**Тохиргоо:**
- Host: `localhost`
- Port: `3306`
- User: `root`
- Password: `1234`
- Database: `billing_db`

---

### 3️⃣ **SQLAlchemy ORM Models**
```
✅ models.py
   - User model (users хүснэгт)
   - CallCDR model (call_cdr хүснэгт)
   - SmsCDR model (sms_cdr хүснэгт)
   - TopupLog model (topup_logs хүснэгт)
   - MonthlyBill model (monthly_bills хүснэгт)
```

**Боломжууд:**
- Relationships (Foreign Keys)
- Helper methods (to_dict)
- Automatic timestamps

---

### 4️⃣ **Flask App шинэчилсэн**
```
✅ app.py
   - MySQL database холболт
   - SQLAlchemy queries
   - bcrypt password hashing
   - Helper functions:
     * get_user_data()
     * get_call_history()
     * get_sms_history()
     * get_topup_history()
     * get_monthly_payments()
     * calculate_call_cost()
     * calculate_sms_cost()
```

**Mock data устгагдсан, бодит database queries ашиглаж байна!**

---

### 5️⃣ **Setup Scripts**
```
✅ database_setup.py
   - Migration автомат ажиллуулах
   - Database холболт шалгах
   - Хүснэгтүүд үүсгэх

✅ seed_data.py
   - Тест хэрэглэгчид нэмэх
   - Demo дуудлага, SMS, цэнэглэлт нэмэх
   - Үлдэгдэл тооцоолох

✅ check_system.py
   - Системийн бүрэн шалгалт
   - Python, packages, files шалгах
   - MySQL холболт шалгах
   - Migration хийгдсэн эсэхийг шалгах
```

---

### 6️⃣ **Documentation**
```
✅ DATABASE_GUIDE.md
   - MySQL холбох дэлгэрэнгүй заавар
   - Database schema тайлбар
   - SQL commands
   - Troubleshooting

✅ QUICK_START.md шинэчилсэн
   - 10 минутын заавар
   - MySQL интеграци
   - Шинэ нэвтрэх мэдээлэл

✅ README.md шинэчилсэн
   - Технологи stack
   - Database schema
   - Roadmap

✅ INSTALLATION_GUIDE_MN.md
   - Алхам алхмаар заавар
   - Түгээмэл асуудлууд

✅ TEST_CHECKLIST.md
   - Бүрэн шалгалтын checklist
```

---

### 7️⃣ **Requirements шинэчилсэн**
```
✅ requirements.txt
   - Flask 3.0.0
   - Flask-SQLAlchemy 3.1.1
   - PyMySQL 1.1.0
   - Flask-Bcrypt 1.0.1
   - python-dotenv
   - cryptography
```

---

## 📊 Database Schema

### 5 хүснэгт холбогдсон:

```
┌─────────────────┐
│     users       │
│─────────────────│
│ id (PK)         │───┐
│ phone (UNIQUE)  │   │
│ name            │   │ Foreign Keys
│ email           │   │
│ account_id      │   │
│ type            │   │
│ password        │   │
│ balance         │   │
│ credit_limit    │   │
│ voice_price     │   │
│ sms_price       │   │
│ created_at      │   │
└─────────────────┘   │
                      │
        ┌─────────────┴─────────────┬─────────────────┬─────────────────┐
        │                           │                 │                 │
        ▼                           ▼                 ▼                 ▼
┌──────────────┐         ┌──────────────┐   ┌──────────────┐  ┌──────────────┐
│   call_cdr   │         │   sms_cdr    │   │ topup_logs   │  │monthly_bills │
│──────────────│         │──────────────│   │──────────────│  │──────────────│
│ id           │         │ id           │   │ id           │  │ id           │
│ src_id (FK)  │         │ src_id (FK)  │   │ phone (FK)   │  │ phone (FK)   │
│ dst_id       │         │ dst_id       │   │ amount       │  │ year         │
│ status       │         │ sms_charge   │   │ source       │  │ month        │
│ called_sec   │         │ sms_date     │   │ created_at   │  │ billed       │
│ call_charge  │         └──────────────┘   └──────────────┘  │ status       │
│ call_date    │                                              │ credit_limit │
└──────────────┘                                              └──────────────┘
```

---

## 🚀 Хэрхэн ажиллуулах

### **Алхам 1: Систем шалгах**
```bash
cd flask_app
python check_system.py
```

Бүх зүйл ✅ байвал дараагийн алхам руу орно.

---

### **Алхам 2: Migration ажиллуулах** (Анх удаа)
```bash
python database_setup.py
```

Энэ нь:
- users хүснэгт засварлана
- monthly_bills үүсгэнэ

---

### **Алхам 3: Тест өгөгдөл нэмэх** (Сонголттой)
```bash
python seed_data.py
```

Энэ нь:
- 2 хэрэглэгч нэмнэ
- Demo дуудлага, SMS, цэнэглэлт нэмнэ

---

### **Алхам 4: Flask сервер эхлүүлэх**
```bash
python app.py
```

Амжилттай эхэлбэл:
```
✅ Database tables амжилттай үүсгэгдлээ!
 * Running on http://127.0.0.1:5000
```

---

### **Алхам 5: Browser нээх**
```
http://localhost:5000
```

---

### **Алхам 6: Нэвтрэх**

**PREPAID:**
```
Утас: 77112233
Password: 77112233
```

**POSTPAID:**
```
Утас: 77110077
Password: 77110077
```

---

## 🎯 Одоо ямар боломжтой вэ?

### ✅ Бодит database өгөгдөл:
- Хэрэглэгчид `users` хүснэгтээс
- Дуудлагын түүх `call_cdr` хүснэгтээс
- SMS түүх `sms_cdr` хүснэгтээс
- Цэнэглэлт `topup_logs` хүснэгтээс
- Сарын төлбөр `monthly_bills` хүснэгтээс

### ✅ Password аюулгүй байдал:
- bcrypt hashing дэмжлэг
- Plain text fallback (migration хугацаанд)

### ✅ Dynamic тооцоолол:
- Үлдэгдэл автомат тооцоологдоно
- 30 хоногийн дуудлага/SMS төлбөр
- PREPAID vs POSTPAID auto-detect

### ✅ Scalable:
- SQLAlchemy ORM ашиглаж байгаа тул илүү олон хүснэгт нэмэх амархан
- Migration system байгаа
- Config-ээр database солих боломжтой

---

## 📋 Дараагийн алхмууд

### 🔒 **Security:**
- [ ] Бүх password-уудыг bcrypt hash болгох
- [ ] HTTPS тохируулах
- [ ] SQL injection防御 шалгах (SQLAlchemy автоматаар хамгаалдаг)
- [ ] Rate limiting нэмэх

### 📊 **Функц нэмэх:**
- [ ] PREPAID monthly summary
- [ ] Real-time balance update (AJAX)
- [ ] Export түүх (CSV/PDF)
- [ ] Pagination (Call/SMS түүх олон бол)
- [ ] Search/Filter функц

### 🛠️ **Admin:**
- [ ] Admin panel үүсгэх
- [ ] User management
- [ ] Report generation
- [ ] System monitoring

### 🚀 **Production:**
- [ ] Gunicorn эсвэл uWSGI ашиглах
- [ ] Nginx reverse proxy
- [ ] Docker container үүсгэх
- [ ] Environment variables зөв удирдах
- [ ] Logging system
- [ ] Error tracking (Sentry)

---

## 📝 Санамж

### ⚠️ **Migration хийхдээ:**
1. Эхлээд database backup хийх
2. Development дээр тест хийх
3. Migration амжилттай болсны дараа production руу хийх

### ⚠️ **Password засахдаа:**
1. bcrypt hash үүсгэх:
```python
from flask_bcrypt import Bcrypt
bcrypt = Bcrypt()
hashed = bcrypt.generate_password_hash('new_password').decode('utf-8')
print(hashed)
```

2. Database-д шинэчлэх:
```sql
UPDATE users SET password = 'hashed_password_here' WHERE phone = '77112233';
```

### ⚠️ **Production руу явахаас өмнө:**
- [ ] `DEBUG = False` болгох
- [ ] Secret key өөрчлөх
- [ ] Database password хамгаалах
- [ ] HTTPS ашиглах
- [ ] Error handling сайжруулах

---

## ✅ Эцсийн шалгалт

```bash
# Бүх зүйл ажиллаж байгаа эсэхийг шалгах:
python check_system.py
```

Хэрэв бүгд ✅ бол:

```
🎉 БҮХ ЗҮЙЛ БЭЛЭН БАЙНА!

▶️  Сервер эхлүүлэх:
   python app.py

🌐 Browser нээх:
   http://localhost:5000

🔐 Нэвтрэх:
   PREPAID:  77112233 / 77112233
   POSTPAID: 77110077 / 77110077
```

---

## 🎊 Баяр хүргэе!

Flask + MySQL интеграци амжилттай дууслаа! 

Таны Asterisk Billing System одоо:
- ✅ Бодит database ашиглаж байна
- ✅ Password хамгаалалттай
- ✅ Scalable болсон
- ✅ Production-ready болж байна

**Амжилт хүсье!** 🚀🎉

---

**Асуудал гарвал:**
- `DATABASE_GUIDE.md` унших
- `python check_system.py` ажиллуулах
- Terminal error logs шалгах
