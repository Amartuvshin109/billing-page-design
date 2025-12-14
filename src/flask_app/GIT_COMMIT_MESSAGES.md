# 🚀 Git Commit Messages - v2.1.0

## Main Commit

```bash
git add .
git commit -m "feat: CDR Processing & SIP Auto-Creation v2.1.0

🆕 Шинэ функцүүд:
- POSTPAID хэрэглэгчийн credit_limit автомат хасалт
- PREPAID хэрэглэгчийн balance автомат хасалт
- Asterisk SIP user автомат үүсгэлт
- CDR API endpoints (/api/cdr/call, /api/cdr/sms, /api/check-credit)
- Low balance/credit notifications

📁 Шинэ файлууд:
- cdr_processor.py - CDR processing logic
- asterisk_sip.py - SIP user management
- add_sip_user.sh - Bash script for SIP creation
- CDR_SETUP_GUIDE.md - Setup documentation

🔧 Database:
- users.sip_password талбар нэмэгдсэн

📊 Features:
- Call duration ceiling rounding
- Insufficient balance check
- Bulk CDR processing
- Secure SIP password generation (16 chars)

Breaking Changes: None
Migration Required: Yes (ALTER TABLE users ADD COLUMN sip_password)"
```

---

## Alternative Commit (shorter)

```bash
git add .
git commit -m "feat(v2.1.0): CDR Processing & Asterisk SIP Integration

- POSTPAID: credit_limit автомат хасалт
- PREPAID: balance автомат хасалт
- Auto SIP user creation
- CDR API endpoints
- Low balance notifications

Files: cdr_processor.py, asterisk_sip.py, add_sip_user.sh"
```

---

## Branch Strategy

```bash
# Feature branch үүсгэх
git checkout -b feature/cdr-processing-v2.1.0

# Commit хийх
git add .
git commit -m "feat: CDR Processing System"

# Main branch руу merge
git checkout main
git merge feature/cdr-processing-v2.1.0

# Push
git push origin main
```

---

## Tag үүсгэх

```bash
# Version tag
git tag -a v2.1.0 -m "Release v2.1.0 - CDR Processing & SIP Auto-Creation"

# Push tag
git push origin v2.1.0

# Бүх tags харах
git tag -l
```

---

## Individual Commits (if needed)

### 1. CDR Processor

```bash
git add cdr_processor.py
git commit -m "feat(cdr): Add CDR processing system

- process_call_cdr() - Дуудлагын төлбөр тооцоолох
- process_sms_cdr() - SMS төлбөр тооцоолох
- check_user_credit() - Үлдэгдэл шалгах
- PREPAID/POSTPAID logic
- Low balance notifications"
```

### 2. Asterisk SIP

```bash
git add asterisk_sip.py add_sip_user.sh
git commit -m "feat(asterisk): Auto SIP user creation

- create_sip_user() - SIP extension үүсгэх
- Secure password generation
- PJSIP configuration
- Bash script integration"
```

### 3. API Endpoints

```bash
git add app.py
git commit -m "feat(api): CDR API endpoints

- POST /api/cdr/call - Call CDR бүртгэх
- POST /api/cdr/sms - SMS CDR бүртгэх
- POST /api/check-credit - Үлдэгдэл шалгах"
```

### 4. Database Migration

```bash
git add models.py
git commit -m "feat(db): Add sip_password column to users table

- users.sip_password VARCHAR(100)
- Auto-generated SIP credentials storage"
```

### 5. Documentation

```bash
git add CHANGELOG.md CDR_SETUP_GUIDE.md
git commit -m "docs: Update documentation for v2.1.0

- CHANGELOG.md - Version history
- CDR_SETUP_GUIDE.md - Setup guide"
```

---

## GitHub Release Notes

### Title
```
v2.1.0 - CDR Processing & Asterisk SIP Integration
```

### Description
```markdown
## 🎉 Asterisk Billing System v2.1.0

### 🆕 Шинэ функцүүд

#### CDR Processing System
- ✅ **POSTPAID** хэрэглэгчийн `credit_limit` автомат хасалт
- ✅ **PREPAID** хэрэглэгчийн `balance` автомат хасалт
- ✅ Low balance/credit notifications
- ✅ Call duration ceiling rounding
- ✅ Insufficient balance check

#### Asterisk SIP Auto-Creation
- ✅ Бүртгүүлэх үедээ автоматаар SIP extension үүсгэнэ
- ✅ Secure password generation (16 characters)
- ✅ PJSIP configuration
- ✅ Database-д SIP credentials хадгалагдана

#### API Endpoints
- ✅ `POST /api/cdr/call` - Дуудлагын CDR бүртгэх
- ✅ `POST /api/cdr/sms` - SMS CDR бүртгэх
- ✅ `POST /api/check-credit` - Үлдэгдэл шалгах

### 📁 Шинэ файлууд
- `cdr_processor.py` - CDR processing logic
- `asterisk_sip.py` - SIP user management
- `add_sip_user.sh` - Bash script for SIP creation
- `CDR_SETUP_GUIDE.md` - Setup documentation

### 💾 Database Migration
```sql
ALTER TABLE users ADD COLUMN sip_password VARCHAR(100);
```

### 📊 Төлбөр тооцоолол

**Call:**
```
Duration: 125s → 3 min (ceiling)
Charge: 3 × 60₮ = 180₮
PREPAID: balance -= 180₮
POSTPAID: credit_limit -= 180₮
```

**SMS:**
```
Charge: 20₮
PREPAID: balance -= 20₮
POSTPAID: credit_limit -= 20₮
```

### 📖 Documentation
- [CHANGELOG.md](CHANGELOG.md) - Full changelog
- [CDR_SETUP_GUIDE.md](CDR_SETUP_GUIDE.md) - Setup guide

### ⬆️ Upgrade хийх

1. Database migration:
   ```sql
   ALTER TABLE users ADD COLUMN sip_password VARCHAR(100);
   ```

2. Bash script суулгах:
   ```bash
   sudo cp add_sip_user.sh /usr/local/bin/
   sudo chmod +x /usr/local/bin/add_sip_user.sh
   ```

3. Flask шинэчлэх:
   ```bash
   git pull origin main
   pip install -r requirements.txt
   python3 app.py
   ```

### 🔧 Breaking Changes
Үгүй

### 🐛 Bug Fixes
Үгүй

---

**Full Changelog**: https://github.com/username/asterisk-billing/compare/v2.0.0...v2.1.0
```

---

## .gitignore шалгах

```bash
# .gitignore дотор эдгээр байх ёстой:
*.pyc
__pycache__/
.env
*.db
*.log
venv/
*.bak
*.backup
```

---

## Pre-commit Checklist

```bash
✅ cdr_processor.py тест хийсэн
✅ asterisk_sip.py тест хийсэн
✅ Database migration тест хийсэн
✅ API endpoints тест хийсэн
✅ CHANGELOG.md шинэчилсэн
✅ CDR_SETUP_GUIDE.md үүсгэсэн
✅ .gitignore шалгасан
✅ requirements.txt шалгасан
✅ Code formatting (PEP 8)
✅ Secrets (.env) commit хийгээгүй
```

---

## Push Commands

```bash
# Local commit
git add .
git commit -m "feat: CDR Processing & SIP Auto-Creation v2.1.0"

# Push to main
git push origin main

# Create tag
git tag -a v2.1.0 -m "Release v2.1.0"
git push origin v2.1.0

# Create GitHub Release (web interface эсвэл CLI)
gh release create v2.1.0 --title "v2.1.0 - CDR Processing & SIP Integration" --notes-file RELEASE_NOTES.md
```

---

✅ **Git commit messages бэлэн!**
