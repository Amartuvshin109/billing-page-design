# 📚 Asterisk Billing System - Баримт бичгийн жагсаалт

> **Бүх заавар, гарын авлагын хурдан хайлт**

---

## 🚀 Эхлүүлэх

### ⚡ [QUICK_START.md](QUICK_START.md)
**Хурдан эхлүүлэх заавар (10 минут)**

- ✅ Шаардлага
- 📦 Dependencies суулгах
- 🗄️ Database бэлтгэх
- 🔐 Нэвтрэх (Утас + Google OAuth)
- 🎯 Шинэ функцүүд (v2.0)

**Хэнд зориулсан:** Шинэ хэрэглэгч, анхны удаа суулгах  
**Үргэлжлэх хугацаа:** 10 минут

---

### 🌟 [README.md](README.md)
**Системийн танилцуулга**

- ✨ Онцлог шинж чанарууд
- 🏗️ Архитектур
- 📁 Файлын бүтэц
- 🔧 API Endpoints
- 🎯 v2.0 Шинэчлэлтүүд

**Хэнд зориулсан:** Бүх хэрэглэгч  
**Үргэлжлэх хугацаа:** 5 минут

---

## 🗄️ Database

### 📦 [MIGRATION_GUIDE.md](MIGRATION_GUIDE.md) ⭐ ШИНЭ!
**Google OAuth 2.0 Migration дэлгэрэнгүй заавар**

**Агуулга:**
- 🎯 Зорилго (OAuth 2.0 талбарууд нэмэх)
- 📋 Шинэ баганууд (oauth_provider, oauth_id, avatar_url)
- ⚙️ Migration файлын онцлог
- 🚀 ХУВИЛБАР 1: Автомат migration (`python database_setup.py`)
- 🛠️ ХУВИЛБАР 2: Гараар migration (phpMyAdmin)
- ✅ Амжилттай эсэхийг шалгах
- ⚠️ Асуудал гарвал (5 нийтлэг асуудал + шийдэл)
- 🔄 Rollback заавар
- 📊 Migration дарааллын жагсаалт

**Хэнд зориулсан:** v1.0 → v2.0 upgrade хийх хэрэглэгч  
**Үргэлжлэх хугацаа:** 15 минут

---

### 🗄️ [DATABASE_GUIDE.md](DATABASE_GUIDE.md)
**MySQL холбох, тохируулах заавар**

**Агуулга:**
- Database schema
- Tables дэлгэрэнгүй тайлбар
- Triggers механизм
- Balance тооцоолох logic
- SQL query жишээнүүд

**Хэнд зориулсан:** Database администратор, backend developer  
**Үргэлжлэх хугацаа:** 30 минут

---

### 💰 [BALANCE_UPDATE_GUIDE.md](BALANCE_UPDATE_GUIDE.md)
**Үлдэгдэл тооцоолох механизм**

**Агуулга:**
- PREPAID vs POSTPAID үлдэгдэл логик
- Trigger автоматжуулалт
- Balance шинэчлэх flow
- SQL тест жишээ

**Хэнд зориулсан:** Backend developer, системийн логик ойлгох  
**Үргэлжлэх хугацаа:** 20 минут

---

## 🛠️ Суулгах

### 🛠️ [INSTALLATION_GUIDE_MN.md](INSTALLATION_GUIDE_MN.md)
**Бүрэн суулгах заавар (монгол хэл)**

**Агуулга:**
- Шаардлагатай программууд
- Алхам алхмаар суулгах
- Тохиргоо засах
- Production deployment

**Хэнд зориулсан:** Системийг анх удаа суулгах  
**Үргэлжлэх хугацаа:** 45 минут

---

## ✅ Тест

### ✅ [TEST_CHECKLIST.md](TEST_CHECKLIST.md)
**Бүх функц шалгах checklist**

**Агуулга:**
- Нэвтрэх систем тест
- Dashboard функцүүд тест
- Profile засварлах тест
- Багц солих тест
- Google OAuth тест
- Database integrity шалгах

**Хэнд зориулсан:** QA тест хийх, bug хайх  
**Үргэлжлэх хугацаа:** 30 минут

---

## 📝 Өөрчлөлт

### 📝 [CHANGELOG.md](CHANGELOG.md)
**v2.0 өөрчлөлтүүдийн түүх**

**Агуулга:**
- 🆕 Шинэ функцүүд
  - Google OAuth 2.0
  - Profile засварлах
  - Багц солих
  - Dashboard header шинэчлэлт
- 🔧 Өөрчлөлтүүд
  - Database schema
  - Login page
  - Dashboard.js
- 📦 Dependencies
- 📁 Шинэ файлууд
- 🔒 Аюулгүй байдал

**Хэнд зориулсан:** v1.0 хэрэглэгч, v2.0 шинэчлэлт ойлгох  
**Үргэлжлэх хугацаа:** 10 минут

---

## 🔧 Тохиргоо файлууд

### `.env.example`
**Environment variables загвар**

```bash
SECRET_KEY=your_secret_key
GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret
```

**Ашиглалт:**
```bash
cp .env.example .env
# Дараа нь .env файл засаад credentials оруулах
```

---

### `.gitignore`
**Git ignore файл**

- `.env` файл (аюулгүй байдал)
- `__pycache__/` (Python)
- IDE файлууд (`.vscode/`, `.idea/`)
- OS файлууд (`.DS_Store`, `Thumbs.db`)

---

## 📊 Баримт бичгийн ангилал

### 🟢 Эхлэгч түвшин
1. **README.md** - Системийн танилцуулга
2. **QUICK_START.md** - Хурдан эхлүүлэх
3. **INSTALLATION_GUIDE_MN.md** - Суулгах заавар
4. **TROUBLESHOOTING.md** - Асуудал шийдэх заавар ⭐ ШИНЭ!

### 🟡 Дунд түвшин
4. **MIGRATION_GUIDE.md** - Database migration ⭐
5. **TEST_CHECKLIST.md** - Тест хийх
6. **CHANGELOG.md** - Өөрчлөлт

### 🔴 Ахисан түвшин
7. **DATABASE_GUIDE.md** - Database дэлгэрэнгүй
8. **BALANCE_UPDATE_GUIDE.md** - Үлдэгдэл механизм

---

## 🎯 Хэрхэн ашиглах

### Сценари 1: Анх удаа суулгах

```
1. README.md уншаад танилцах
2. QUICK_START.md дагаад суулгах
3. TEST_CHECKLIST.md ашиглаад туршаж үзэх
```

### Сценари 2: v1.0 → v2.0 Upgrade

```
1. CHANGELOG.md уншаад өөрчлөлт ойлгох
2. MIGRATION_GUIDE.md дагаад migration хийх
3. TEST_CHECKLIST.md ашиглаад шинэ функцүүд туршаж үзэх
```

### Сценари 3: Production deployment

```
1. INSTALLATION_GUIDE_MN.md production хэсэг уншаах
2. DATABASE_GUIDE.md security хэсэг үзэх
3. .env.example дагаад production credentials тохируулах
```

### Сценари 4: Асуудал гарсан

```
1. QUICK_START.md "Асуудал гарвал" хэсэг шалгах
2. MIGRATION_GUIDE.md "Асуудал гарвал" хэсэг шалгах
3. TEST_CHECKLIST.md ашиглаад бүх функц шалгах
```

---

## 📖 Уншихын дараалал (санал болгох)

### Шинэ хэрэглэгчдэд:

```
1️⃣ README.md (5 мин) - Системийн танилцуулга
2️⃣ QUICK_START.md (10 мин) - Хурдан эхлүүлэх
3️⃣ TEST_CHECKLIST.md (30 мин) - Туршаж үзэх
4️⃣ DATABASE_GUIDE.md (30 мин) - Database ойлгох
```

### v1.0 хэрэглэгчдэд (upgrade):

```
1️⃣ CHANGELOG.md (10 мин) - Өөрчлөлт танилцах
2️⃣ MIGRATION_GUIDE.md (15 мин) - Migration хийх
3️⃣ QUICK_START.md (5 мин) - Шинэ функцүүд танилцах
4️⃣ TEST_CHECKLIST.md (30 мин) - Туршаж үзэх
```

### Хөгжүүлэгчдэд:

```
1️⃣ README.md (5 мин) - Архитектур ойлгох
2️⃣ DATABASE_GUIDE.md (30 мин) - Schema судлах
3️⃣ BALANCE_UPDATE_GUIDE.md (20 мин) - Business logic ойлгох
4️⃣ MIGRATION_GUIDE.md (15 мин) - Migration механизм судлах
```

---

## 🔍 Хайлт

### Түгээмэл асуулт → Баримт бичиг

| Асуулт | Баримт бичиг | Хэсэг |
|--------|--------------|-------|
| "Хэрхэн суулгах вэ?" | QUICK_START.md | АЛХАМ 1-6 |
| "Google OAuth хэрхэн тохируулах вэ?" | QUICK_START.md | Google OAuth 2.0 тохиргоо |
| "Migration хэрхэн хийх вэ?" | MIGRATION_GUIDE.md | ХУВИЛБАР 1/2 |
| "Database байхгүй гэж гарч байна" | MIGRATION_GUIDE.md | Асуудал #2 |
| "OAuth ажиллахгүй байна" | QUICK_START.md | Асуудал #5 |
| "Balance хэрхэн тооцогддог вэ?" | BALANCE_UPDATE_GUIDE.md | Бүх хэсэг |
| "v2.0-д юу шинэчлэгдсэн бэ?" | CHANGELOG.md | Шинэ функцүүд |
| "Profile зураг хэрхэн солих вэ?" | TEST_CHECKLIST.md | Profile засварлах |
| "Багц хэрхэн солих вэ?" | TEST_CHECKLIST.md | Багц солих |

---

## 📞 Тусламж

Баримт бичигт олоогүй асуулт байвал:

1. **Хайлт хийх:** Ctrl+F / Cmd+F ашиглаад түлхүүр үг хайх
2. **Холбогдох заавар үзэх:** Дээрх хүснэгт ашиглаад холбогдох баримт хайх
3. **GitHub Issues:** Асуудал үүсгэх
4. **Email:** [your-email@example.com]

---

## 🆕 Сүүлд нэмэгдсэн

**v2.0 (2024-12-14):**
- ⭐ **MIGRATION_GUIDE.md** - Google OAuth 2.0 migration заавар
- ⭐ **CHANGELOG.md** - v2.0 өөрчлөлтүүд
- ⭐ **.env.example** - Environment variables загвар
- ⭐ **.gitignore** - Git ignore файл
- ⭐ **DOCS_INDEX.md** (энэ файл) - Баримт бичгийн жагсаалт

---

<div align="center">

**Asterisk Billing System v2.0** 📚

Бүрэн баримт бичигтэй, ойлгомжтой, амархан ашиглах систем

[README](README.md) • [Quick Start](QUICK_START.md) • [Migration Guide](MIGRATION_GUIDE.md)

</div>