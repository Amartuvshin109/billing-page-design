# Asterisk Realtime Setup - Legacy SIP (NO PASSWORD)

## 🎯 Товч танилцуулга

**Database-driven Asterisk integration** ашиглан шинэ хэрэглэгч үүсгэх үед:
- ✅ **Permission асуудалгүй** (config файлд бичихгүй)
- ✅ **Нууц үг огт ашиглахгүй** (IP-based auth)
- ✅ **Realtime** - Asterisk дахин ачааллахгүй
- ✅ **Хурдан** - Database руу шууд бичнэ

---

## 📦 1. Database Tables үүсгэх

### **Method 1: SQL Script ашиглах (САНАЛ БОЛГОЖ БАЙНА)**

```bash
cd flask_app
mysql -u root -p billing_db < setup_legacy_sip_realtime.sql
```

### **Method 2: phpMyAdmin ашиглах**

1. http://localhost/phpmyadmin/ руу орох
2. `billing_db` сонгох
3. "SQL" tab дарах
4. Дараах code copy-paste хийх:

```sql
-- Legacy SIP Peers (chan_sip)
CREATE TABLE IF NOT EXISTS sippeers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(40) NOT NULL UNIQUE,
    ipaddr VARCHAR(45),
    port INT,
    regseconds INT,
    host VARCHAR(40) DEFAULT 'dynamic',
    type VARCHAR(10) DEFAULT 'friend',
    context VARCHAR(40) DEFAULT 'internal',
    callerid VARCHAR(100),
    secret VARCHAR(40),              -- CAN BE NULL (no password!)
    disallow VARCHAR(200) DEFAULT 'all',
    allow VARCHAR(200) DEFAULT 'ulaw,alaw',
    insecure VARCHAR(40),            -- 'invite,port' for no auth
    qualify VARCHAR(10) DEFAULT 'yes',
    nat VARCHAR(29),
    
    INDEX idx_name (name),
    INDEX idx_host (host),
    INDEX idx_ipaddr (ipaddr)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Extensions (if not exists)
CREATE TABLE IF NOT EXISTS extensions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    context VARCHAR(40) NOT NULL,
    exten VARCHAR(40) NOT NULL,
    priority TINYINT NOT NULL,
    app VARCHAR(40) NOT NULL,
    appdata VARCHAR(256),
    UNIQUE KEY context_exten_priority (context, exten, priority),
    INDEX idx_context (context),
    INDEX idx_exten (exten)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

5. "Go" дарах

---

## 📝 2. Asterisk Realtime Тохиргоо

### **A. `/etc/asterisk/extconfig.conf`**

```bash
sudo nano /etc/asterisk/extconfig.conf
```

Дараах мөрүүдийг нэмэх:

```ini
[settings]
sippeers => mysql,asterisk,sippeers
sipusers => mysql,asterisk,sippeers
extensions => mysql,asterisk,extensions
```

### **B. `/etc/asterisk/res_config_mysql.conf`**

```bash
sudo nano /etc/asterisk/res_config_mysql.conf
```

```ini
[general]
dbhost = localhost
dbname = billing_db
dbuser = root
dbpass = YOUR_MYSQL_PASSWORD
dbport = 3306
dbcharset = utf8mb4
```

**⚠️ АНХААР:** `dbpass` дээр MySQL root нууц үгээ бичнэ үү!

### **C. `/etc/asterisk/sip.conf`**

```bash
sudo nano /etc/asterisk/sip.conf
```

[general] хэсэгт дараах мөрүүдийг нэмэх:

```ini
[general]
context=internal
allowguest=no
rtcachefriends=yes        ; Cache SIP peers from database
rtsavesysname=yes          ; Save systemname in realtime
rtupdate=yes               ; Update database on reload
rtautoclear=yes            ; Auto-clear cached entries

; Realtime configuration
rtcachefriends=yes
rtsavesysname=yes
```

---

## ⚡ 3. Asterisk Reload

```bash
sudo asterisk -rx "module load res_config_mysql.so"
sudo asterisk -rx "sip reload"
sudo asterisk -rx "dialplan reload"
```

---

## 🧪 4. Тест хийх

### **A. Шинэ хэрэглэгч үүсгэх:**

```bash
cd flask_app
python create_user_with_asterisk.py
```

**Input:**
```
Утасны дугаар: 77120077
Нэр: amaraa
Нууц үг: 123456
...
```

**Output:**
```
🔧 Asterisk дээр SIP account үүсгэж байна...
INFO:asterisk_integration:Asterisk Integration initialized: mode='realtime', sip_type='legacy'
INFO:asterisk_integration:✅ Legacy SIP peer created in database: 77120077

======================================================================
✅ ХЭРЭГЛЭГЧ АМЖИЛТТАЙ ҮҮСГЭГДЛЭЭ!
======================================================================

📱 Billing System:
   Утас:         77120077
   Нэр:          amaraa
   Данс төрөл:   PREPAID
   Нууц үг:      123456
   Балансын үлдэгдэл: 0₮

💰 Үнийн мэдээлэл:
   Дуудлага:     60₮/минут
   SMS:          20₮/мессеж

☎️  Asterisk SIP:
   SIP Username: 77120077
   SIP Password: NO PASSWORD (IP-based auth)
   SIP Domain:   localhost
   Extension:    77120077

🌐 Login URL:
   http://localhost:5000/login
======================================================================
```

### **B. Database шалгах:**

```bash
mysql -u root -p billing_db
```

```sql
-- SIP Peers шалгах
SELECT name, host, type, context, callerid, insecure FROM sippeers;

-- Extensions шалгах
SELECT context, exten, app, appdata FROM extensions;
```

**Expected output:**
```
+----------+---------+--------+----------+------------------+-------------+
| name     | host    | type   | context  | callerid         | insecure    |
+----------+---------+--------+----------+------------------+-------------+
| 77120077 | dynamic | friend | internal |  <77120077>      | invite,port |
+----------+---------+--------+----------+------------------+-------------+

+----------+----------+------+------------------+
| context  | exten    | app  | appdata          |
+----------+----------+------+------------------+
| internal | 77120077 | Dial | SIP/77120077,30  |
+----------+----------+------+------------------+
```

### **C. Asterisk CLI шалгах:**

```bash
sudo asterisk -rx "sip show peers"
```

**Expected output:**
```
Name/username  Host         Dyn Forcerport ACL Port  Status
77120077       (Unspecified) D  No             0     Unmonitored
```

```bash
sudo asterisk -rx "sip show peer 77120077"
```

```
  * Name       : 77120077
    Context    : internal
    Callgroup  :  
    Insecure   : invite,port
    Nat        : no
    ACL        : No
    Callerid   :  <77120077>
```

---

## ✅ Амжилт шалгуур

1. ✅ `sippeers` table бий болсон
2. ✅ `extensions` table бий болсон
3. ✅ Database холболт ажиллаж байна (`res_config_mysql`)
4. ✅ Asterisk `sip show peers` хэрэглэгч харуулж байна
5. ✅ `insecure=invite,port` байна (NO PASSWORD!)

---

## 🐛 Troubleshooting

### **Problem 1: `sippeers` table үүсээгүй**

```bash
# Manually create
mysql -u root -p billing_db < setup_legacy_sip_realtime.sql

# Шалгах
mysql -u root -p billing_db -e "SHOW TABLES;"
```

### **Problem 2: `res_config_mysql` module ачаалаагүй**

```bash
# Module байгаа эсэх шалгах
sudo asterisk -rx "module show like res_config"

# Manual ачааллах
sudo asterisk -rx "module load res_config_mysql.so"
```

### **Problem 3: Database холболт амжилтгүй**

```bash
# Connection тест
mysql -u root -p -h localhost billing_db

# Password шалгах
cat /etc/asterisk/res_config_mysql.conf | grep dbpass
```

### **Problem 4: SIP peer харагдахгүй байна**

```bash
# Reload
sudo asterisk -rx "sip reload"
sudo asterisk -rx "module reload chan_sip.so"

# Debug mode
sudo asterisk -rvvv
sip set debug on
```

---

## 🎉 Summary

✅ **Database tables үүсгэгдсэн:**
- `sippeers` - Legacy SIP peers (NO PASSWORD!)
- `extensions` - Dialplan entries

✅ **Asterisk Realtime тохиргоо:**
- `/etc/asterisk/extconfig.conf` - Database mapping
- `/etc/asterisk/res_config_mysql.conf` - MySQL холболт
- `/etc/asterisk/sip.conf` - Realtime enabled

✅ **Integration ажиллаж байна:**
- `python create_user_with_asterisk.py` ⟶ Database ⟶ Asterisk
- NO permission алдаа
- NO password шаардлагатай

---

## 🚀 Next Steps

1. **Google OAuth нэвтрэх үед автомат:**
   - Google-ээр нэвтрэх
   - Утас, нууц үг оруулах
   - Asterisk SIP автоматаар үүсгэгдэнэ

2. **SIP Client холбох:**
   - **Server:** localhost (эсвэл ТА-н Asterisk server IP)
   - **Username:** 77120077
   - **Password:** (байхгүй - IP-based auth)
   - **Domain:** localhost

3. **Production:**
   - SIP domain солих (`localhost` → `sip.yourcompany.com`)
   - External IP тохируулах
   - Firewall rules (5060 UDP, RTP)

---

Амжилт хүсье! 🎉
