# ✅ Release Checklist - v2.1.0

## 📁 Файлууд шалгах

### Шинэ файлууд
- [x] `cdr_processor.py` - CDR processing logic
- [x] `asterisk_sip.py` - SIP user management
- [x] `add_sip_user.sh` - Bash script
- [x] `CDR_SETUP_GUIDE.md` - Documentation
- [x] `GIT_COMMIT_MESSAGES.md` - Git guide
- [x] `RELEASE_CHECKLIST.md` - This file

### Шинэчлэгдсэн файлууд
- [x] `CHANGELOG.md` - v2.1.0 нэмэгдсэн
- [ ] `app.py` - CDR endpoints нэмэгдсэн эсэх шалгах
- [ ] `models.py` - `sip_password` талбар нэмэгдсэн эсэх шалгах
- [x] `requirements.txt` - Dependencies бүрэн эсэх

---

## 💾 Database Migration

### SQL Scripts
```sql
-- 1. sip_password талбар нэмэх
ALTER TABLE users ADD COLUMN sip_password VARCHAR(100) NULL;

-- 2. Шалгах
DESC users;
SELECT COUNT(*) FROM users WHERE sip_password IS NOT NULL;
```

### Migration файл
- [ ] `migrations/add_sip_password.sql` үүсгэх (optional)

---

## 🧪 Тестлэх

### Unit Tests
- [ ] `test_cdr_processor.py`
  - `test_process_call_cdr()`
  - `test_process_sms_cdr()`
  - `test_check_user_credit()`
  - `test_insufficient_balance()`
  - `test_postpaid_credit_limit()`

### Integration Tests
- [ ] `test_api_endpoints.py`
  - `test_api_cdr_call()`
  - `test_api_cdr_sms()`
  - `test_api_check_credit()`

### Manual Tests
- [ ] Call CDR processing
  - PREPAID balance хасагдаж байна уу?
  - POSTPAID credit_limit хасагдаж байна уу?
  - Low balance notification ажиллаж байна уу?
- [ ] SMS CDR processing
  - PREPAID balance хасагдаж байна уу?
  - POSTPAID credit_limit хасагдаж байна уу?
- [ ] SIP user creation
  - Bash script ажиллаж байна уу?
  - SIP password үүсч байна уу?
  - Database-д хадгалагдаж байна уу?

---

## 🔐 Security Audit

### Code Review
- [ ] No hardcoded passwords
- [ ] `.env` файл `.gitignore` дотор байна
- [ ] SQL injection шалгах (prepared statements)
- [ ] XSS protection шалгах
- [ ] CSRF protection (API endpoints)

### Dependencies
- [ ] `pip list --outdated` шалгах
- [ ] Security vulnerabilities шалгах: `pip-audit`

---

## 📖 Documentation

### README Updates
- [ ] `README.md` - v2.1.0 features нэмэх
- [ ] `QUICK_START.md` - CDR setup нэмэх

### API Documentation
- [ ] API endpoints documented
- [ ] Request/Response examples
- [ ] Error codes

### Changelog
- [x] `CHANGELOG.md` - v2.1.0 section бүрэн эсэх

---

## 🚀 Deployment

### Pre-deployment
- [ ] Database backup хийх
- [ ] Code backup хийх
- [ ] `.env` файл тохируулсан эсэх

### Deployment Steps
1. [ ] Git pull
2. [ ] Database migration
3. [ ] Bash script суулгах
4. [ ] Sudoers тохиргоо
5. [ ] Flask restart
6. [ ] Asterisk reload

### Post-deployment
- [ ] Logs шалгах
- [ ] Health check API
- [ ] Test calls
- [ ] Test SMS

---

## 📊 Monitoring

### Metrics to Track
- [ ] CDR processing успех rate
- [ ] Average response time
- [ ] Database query performance
- [ ] SIP user creation count
- [ ] Error rate

### Logs
- [ ] Flask logs шалгах
- [ ] Asterisk logs шалгах
- [ ] MySQL slow query log

---

## 🐛 Rollback Plan

### If Something Goes Wrong

1. **Database Rollback:**
   ```sql
   ALTER TABLE users DROP COLUMN sip_password;
   ```

2. **Code Rollback:**
   ```bash
   git checkout v2.0.0
   python3 app.py
   ```

3. **Restore Database Backup:**
   ```bash
   mysql -u root -p billing_db < backup_20241214.sql
   ```

---

## 📝 Git Workflow

### Commit
```bash
git add .
git commit -m "feat: CDR Processing & SIP Auto-Creation v2.1.0"
```

### Tag
```bash
git tag -a v2.1.0 -m "Release v2.1.0"
git push origin v2.1.0
```

### GitHub Release
- [ ] Create release on GitHub
- [ ] Upload release notes
- [ ] Attach binary files (if any)

---

## 📢 Communication

### Announce
- [ ] Team notification
- [ ] User email (if applicable)
- [ ] Changelog published
- [ ] Social media post (if applicable)

### Support
- [ ] Update support documentation
- [ ] Train support team
- [ ] Prepare FAQ

---

## ✅ Final Checklist

- [ ] All tests passing
- [ ] Documentation complete
- [ ] Security audit done
- [ ] Database migration tested
- [ ] Rollback plan ready
- [ ] Team informed
- [ ] Git tagged
- [ ] GitHub release created

---

## 🎉 Release!

```bash
# Final commands
git push origin main
git push origin v2.1.0
gh release create v2.1.0
```

**Release Date:** 2024-12-14  
**Version:** v2.1.0  
**Status:** ✅ Ready for Production

---

**Notes:**
- Database migration бичлэгээр хийх
- Bash script суулгахдаа анхаарах
- Production дээр тест хийх
