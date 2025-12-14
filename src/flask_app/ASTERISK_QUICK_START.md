# ⚡ Asterisk Integration - Quick Start Guide

## 🎯 Goal

**Шинэ хэрэглэгч үүсгэх бүрт автоматаар:**
1. ✅ `/etc/asterisk/sip.conf` дээр SIP peer нэмэгдэнэ
2. ✅ `/etc/asterisk/extensions.conf` дээр dialplan нэмэгдэнэ
3. ✅ Asterisk автоматаар reload хийгдэнэ
4. ✅ Дуудлага, SMS шууд ажиллана

**NO MySQL Realtime module шаардлагагүй!**

---

## 🚀 Quick Setup (3 commands)

```bash
cd /billing/web/src/flask_app

# 1. Make script executable
chmod +x asterisk_file_helper.sh

# 2. Add sudo permission
sudo bash -c 'echo "amaraa ALL=(ALL) NOPASSWD: /bin/bash '$PWD'/asterisk_file_helper.sh *" >> /etc/sudoers.d/asterisk'

# 3. Test create user
sudo bash asterisk_file_helper.sh create 77120099 TestUser PREPAID
```

**Expected output:**
```
🔧 Creating SIP account: 77120099
✅ Appended to /etc/asterisk/sip.conf
✅ Appended to /etc/asterisk/extensions.conf
🔄 Reloading Asterisk...
✅ SIP account created successfully!

📞 SIP Details:
   Username: 77120099
   Password: (NO PASSWORD - insecure=invite,port)
   Context:  internal
   Extension: 77120099
```

---

## 📋 Step-by-Step Guide

### **Step 1: Prepare helper script**

```bash
cd /billing/web/src/flask_app

# Make executable
chmod +x asterisk_file_helper.sh

# Test manual run
sudo bash asterisk_file_helper.sh list
```

---

### **Step 2: Configure sudo (NO PASSWORD)**

**Option A: Using sudoers.d (RECOMMENDED)**

```bash
# Create dedicated file
sudo bash -c 'cat > /etc/sudoers.d/asterisk << EOF
# Allow amaraa to run Asterisk helper script without password
amaraa ALL=(ALL) NOPASSWD: /bin/bash /billing/web/src/flask_app/asterisk_file_helper.sh *
amaraa ALL=(ALL) NOPASSWD: /usr/sbin/asterisk
EOF'

# Set permissions
sudo chmod 440 /etc/sudoers.d/asterisk

# Verify
sudo cat /etc/sudoers.d/asterisk
```

**Option B: Using main sudoers file**

```bash
sudo visudo
```

Add at the end:
```
amaraa ALL=(ALL) NOPASSWD: /bin/bash /billing/web/src/flask_app/asterisk_file_helper.sh *
```

---

### **Step 3: Test helper script**

```bash
# Create user
sudo bash asterisk_file_helper.sh create 77120099 TestUser PREPAID

# List SIP peers
sudo bash asterisk_file_helper.sh list

# Show extensions
sudo bash asterisk_file_helper.sh extensions

# Delete user
sudo bash asterisk_file_helper.sh delete 77120099
```

---

### **Step 4: Test Python integration**

```bash
cd /billing/web/src/flask_app

# Run create user script
python create_user_with_asterisk.py
```

**Input:**
```
Утасны дугаар: 77120099
Нэр: amaraa
Нууц үг: 123456
...
Данс төрөл: 1 (PREPAID)
```

**Expected output:**
```
🔧 Asterisk дээр SIP account үүсгэж байна...
INFO:asterisk_integration:Asterisk Integration initialized: mode='file', sip_type='legacy'
INFO:asterisk_integration:✅ Helper script output:
🔧 Creating SIP account: 77120099
✅ Appended to /etc/asterisk/sip.conf
✅ Appended to /etc/asterisk/extensions.conf
🔄 Reloading Asterisk...
✅ SIP account created successfully!

======================================================================
✅ ХЭРЭГЛЭГЧ АМЖИЛТТАЙ ҮҮСГЭГДЛЭЭ!
======================================================================

📱 Billing System:
   Утас:         77120099
   Нэр:          amaraa
   Данс төрөл:   PREPAID
   Нууц үг:      123456
   Балансын үлдэгдэл: 0₮

💰 Үнийн мэдээлэл:
   Дуудлага:     60₮/минут
   SMS:          20₮/мессеж

☎️  Asterisk SIP:
   SIP Username: 77120099
   SIP Password: NO PASSWORD (IP-based auth)
   SIP Domain:   localhost
   Extension:    77120099

🌐 Login URL:
   http://localhost:5000/login
======================================================================
```

---

### **Step 5: Verify Asterisk**

```bash
# SIP peers
sudo asterisk -rx "sip show peers"

# Specific peer
sudo asterisk -rx "sip show peer 77120099"

# Dialplan
sudo asterisk -rx "dialplan show internal"

# Full log (real-time)
sudo asterisk -rvvv
```

**Expected SIP peers:**
```
Name/username  Host         Dyn Forcerport ACL Port  Status
77120099       (Unspecified) D  No             0     Unmonitored
```

**Expected dialplan:**
```
[ Context 'internal' created by 'pbx_config' ]
  '77120099' =>        1. Dial(SIP/77120099,30)       [pbx_config]
                       2. Hangup()                     [pbx_config]
```

---

### **Step 6: Test SIP client connection**

#### **A. Download SIP Client:**

- **Zoiper**: https://www.zoiper.com/
- **Linphone**: https://www.linphone.org/
- **Mobile**: Zoiper (Google Play / App Store)

#### **B. Configure account:**

```
Username:    77120099
Password:    (leave empty - NO PASSWORD!)
Domain:      localhost (or your Asterisk server IP)
Transport:   UDP
Port:        5060
```

#### **C. Register:**

- Status should show: **Registered** (green)

#### **D. Test echo:**

- Dial: `600`
- You should hear your own voice (echo test)

---

### **Step 7: Test peer-to-peer call**

```bash
# Create second user
python create_user_with_asterisk.py

Input:
  Утасны дугаар: 77120088
  Нэр: Dorj
  ...
```

**Test call:**
1. Configure second SIP client with `77120088`
2. From first client (77120099), dial: `77120088`
3. Second client should ring
4. Answer and talk!

---

## 📊 What happens when user created?

### **1. Database (billing_db):**
```sql
INSERT INTO users (phone, name, type, ...)
VALUES ('77120099', 'amaraa', 'PREPAID', ...);
```

### **2. Asterisk SIP config (/etc/asterisk/sip.conf):**
```ini
; -------- PREPAID --------
[77120099]
type=friend
host=dynamic
context=internal
messagecontext=sms
callerid= <77120099>
nat=no
qualify=yes
insecure=invite,port  ; NO PASSWORD!
disallow=all
allow=ulaw,alaw
```

### **3. Asterisk Extensions (/etc/asterisk/extensions.conf):**
```ini
; Extension for amaraa
exten => 77120099,1,Dial(SIP/77120099,30)
exten => 77120099,n,Hangup()
```

### **4. Asterisk Reload:**
```bash
asterisk -rx "sip reload"
asterisk -rx "dialplan reload"
```

---

## 🧪 Testing Workflow

```
┌──────────────────┐
│ Flask App        │
│ create_user()    │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Database         │
│ INSERT INTO users│
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ asterisk_        │
│ integration.py   │
│ create_sip_      │
│ account()        │
└─────���──┬─────────┘
         │
         ▼
┌──────────────────┐
│ Helper Script    │
│ sudo bash        │
│ asterisk_file_   │
│ helper.sh        │
└────────┬─────────┘
         │
         ├─────────────┐
         │             │
         ▼             ▼
┌──────────────┐  ┌────────────────┐
│ sip.conf     │  │ extensions.conf│
│ [77120099]   │  │ exten => ...   │
└──────┬───────┘  └────────┬───────┘
       │                   │
       └─────────┬─────────┘
                 │
                 ▼
        ┌──────────────────┐
        │ Asterisk Reload  │
        │ sip reload       │
        │ dialplan reload  │
        └──────────────────┘
```

---

## ✅ Verification Checklist

After creating a new user:

- [ ] Database `users` table-д бүртгэгдсэн
- [ ] `/etc/asterisk/sip.conf` дээр `[username]` section нэмэгдсэн
- [ ] `/etc/asterisk/extensions.conf` дээр `exten => username` нэмэгдсэн
- [ ] `sudo asterisk -rx "sip show peers"` шинэ peer харуулж байна
- [ ] `sudo asterisk -rx "dialplan show internal"` extension харуулж байна
- [ ] Zoiper/Linphone холбогдож байна (Registered status)
- [ ] Echo test (600) ажиллаж байна
- [ ] Peer-to-peer call ажиллаж байна

---

## 🎉 Success!

Хэрэв бүх checklist ✅ бол:

🚀 **Asterisk Integration бүрэн ажиллаж байна!**

Одоо:
- Google OAuth нэвтрэлт автоматаар SIP account үүсгэнэ
- Flask app дээр хэрэглэгч бүртгүүлэх бүрт SIP peer үүсгэгдэнэ
- Дуудлага, SMS шууд ажиллана

---

## 📞 Next: Production Setup

### **1. Public IP / Domain:**

```ini
; /etc/asterisk/sip.conf
[general]
externip=YOUR_PUBLIC_IP
localnet=192.168.1.0/255.255.255.0
```

### **2. Firewall:**

```bash
sudo ufw allow 5060/udp    # SIP signaling
sudo ufw allow 10000:20000/udp  # RTP media
```

### **3. CDR (Call Detail Records):**

Enable MySQL CDR logging to track all calls for billing.

### **4. Real-time Balance:**

After each call, deduct from user balance.

---

## 🐛 Troubleshooting

### **Problem: "Permission denied"**

```bash
# Check sudo config
sudo -l

# Should show:
(ALL) NOPASSWD: /bin/bash /billing/web/src/flask_app/asterisk_file_helper.sh *
```

### **Problem: "Module not found"**

```bash
# Check Python path
cd /billing/web/src/flask_app
python -c "import asterisk_integration; print('OK')"
```

### **Problem: "Asterisk not running"**

```bash
sudo systemctl status asterisk
sudo systemctl start asterisk
```

### **Problem: "SIP peer not showing"**

```bash
# Manual reload
sudo asterisk -rx "sip reload"

# Check config syntax
sudo asterisk -rx "sip show settings"
```

---

## 📚 Documentation

- 📖 **Full Guide:** `ASTERISK_CALL_SETUP_GUIDE.md`
- 🔒 **Sudo Setup:** `SUDO_SETUP_GUIDE.md`
- 🗄️ **Realtime Setup:** `ASTERISK_REALTIME_SETUP_GUIDE.md`

---

**Амжилт хүсье!** 🚀☎️
