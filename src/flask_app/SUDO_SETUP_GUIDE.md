# Sudo Without Password Setup - Asterisk Integration

## 🎯 Зорилго

Flask app (amaraa хэрэглэгч) `asterisk_file_helper.sh` script-ийг **нууц үггүй** sudo ашиглан ажиллуулах.

---

## 📋 Setup гарын авлага

### **1. Helper script executable болгох:**

```bash
cd /billing/web/src/flask_app
chmod +x asterisk_file_helper.sh
```

---

### **2. Sudoers тохиргоо нэмэх:**

```bash
sudo visudo
```

**Дараах мөрийг file-ийн төгсгөлд нэмэх:**

```bash
# Allow amaraa to run asterisk helper script without password
amaraa ALL=(ALL) NOPASSWD: /bin/bash /billing/web/src/flask_app/asterisk_file_helper.sh *
```

**⚠️ АНХААР:**
- `amaraa` - Таны хэрэглэгчийн нэр
- `/billing/web/src/flask_app/asterisk_file_helper.sh` - Script-ийн бүтэн зам

**Эсвэл зөвхөн Asterisk commands:**

```bash
# Asterisk reload commands without password
amaraa ALL=(ALL) NOPASSWD: /usr/sbin/asterisk
```

---

### **3. Тохиргоо шалгах:**

```bash
# Test sudo without password
sudo bash /billing/web/src/flask_app/asterisk_file_helper.sh list

# Test create user
sudo bash /billing/web/src/flask_app/asterisk_file_helper.sh create 77120099 testuser PREPAID
```

**Expected:**
- ✅ Нууц үг асуухгүй
- ✅ SIP account үүсгэгдэнэ
- ✅ Asterisk reload хийгдэнэ

---

## 🧪 Manual Test

### **Test 1: Helper script ажиллаж байна эсэх:**

```bash
cd /billing/web/src/flask_app

# Create user
sudo bash asterisk_file_helper.sh create 77120099 TestUser PREPAID

# List peers
sudo bash asterisk_file_helper.sh list

# Delete user
sudo bash asterisk_file_helper.sh delete 77120099
```

### **Test 2: Python-аас дуудах:**

```python
import subprocess

cmd = ['sudo', 'bash', '/billing/web/src/flask_app/asterisk_file_helper.sh', 'create', '77120099', 'amaraa', 'PREPAID']

result = subprocess.run(
    cmd,
    check=True,
    capture_output=True,
    text=True,
    timeout=10
)

print(result.stdout)
```

### **Test 3: Flask app-аас:**

```bash
cd /billing/web/src/flask_app
python create_user_with_asterisk.py
```

**Input:**
```
Утасны дугаар: 77120099
Нэр: TestUser
...
```

**Expected output:**
```
🔧 Asterisk дээр SIP account үүсгэж байна...
✅ Helper script output:
🔧 Creating SIP account: 77120099
✅ Appended to /etc/asterisk/sip.conf
✅ Appended to /etc/asterisk/extensions.conf
🔄 Reloading Asterisk...
✅ SIP account created successfully!

✅ ХЭРЭГЛЭГЧ АМЖИЛТТАЙ ҮҮСГЭГДЛЭЭ!
```

---

## 🛠️ Asterisk Config Files - Manual verification

### **/etc/asterisk/sip.conf:**

```bash
sudo tail -20 /etc/asterisk/sip.conf
```

**Expected:**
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
insecure=invite,port  ; NO PASSWORD REQUIRED!
disallow=all
allow=ulaw,alaw
```

### **/etc/asterisk/extensions.conf:**

```bash
sudo tail -20 /etc/asterisk/extensions.conf
```

**Expected:**
```ini
; Extension for TestUser
exten => 77120099,1,Dial(SIP/77120099,30)
exten => 77120099,n,Hangup()
```

---

## 🔍 Asterisk CLI Verification

```bash
sudo asterisk -rx "sip show peers"
```

**Expected:**
```
Name/username  Host         Dyn Forcerport ACL Port  Status
77120099       (Unspecified) D  No             0     Unmonitored
77110077       10.0.0.152    D  No         43678     OK (15 ms)
77112233       (Unspecified) D  No             0     Unmonitored
```

```bash
sudo asterisk -rx "sip show peer 77120099"
```

**Expected:**
```
  * Name       : 77120099
    Context    : internal
    Insecure   : invite,port
    Callerid   :  <77120099>
```

```bash
sudo asterisk -rx "dialplan show internal"
```

**Expected:**
```
[ Context 'internal' created by 'pbx_config' ]
  '77120099' =>        1. Dial(SIP/77120099,30)       [pbx_config]
                       2. Hangup()                     [pbx_config]
```

---

## ✅ Success Checklist

- [x] `asterisk_file_helper.sh` executable байна
- [x] `sudoers` тохиргоо нэмэгдсэн
- [x] Sudo нууц үггүй ажиллаж байна
- [x] SIP peer `/etc/asterisk/sip.conf` дээр нэмэгдсэн
- [x] Extension `/etc/asterisk/extensions.conf` дээр нэмэгдсэн
- [x] Asterisk reload хийгдсэн
- [x] `sip show peers` шинэ хэрэглэгч харуулж байна
- [x] Python script амжилттай ажиллаж байна

---

## 🐛 Troubleshooting

### **Problem 1: "Permission denied" гэсэн алдаа**

```bash
# Check script executable
ls -la asterisk_file_helper.sh

# Make executable
chmod +x asterisk_file_helper.sh
```

### **Problem 2: "sudo: password required" гэсэн алдаа**

```bash
# Check sudoers
sudo cat /etc/sudoers.d/asterisk

# Recreate
sudo visudo

# Add again:
amaraa ALL=(ALL) NOPASSWD: /bin/bash /billing/web/src/flask_app/asterisk_file_helper.sh *
```

### **Problem 3: Script timeout**

```bash
# Check Asterisk running
sudo systemctl status asterisk

# Restart if needed
sudo systemctl restart asterisk
```

### **Problem 4: Config file not writable**

```bash
# Check permissions
ls -la /etc/asterisk/sip.conf
ls -la /etc/asterisk/extensions.conf

# Should be owned by asterisk:asterisk
sudo chown asterisk:asterisk /etc/asterisk/sip.conf
sudo chown asterisk:asterisk /etc/asterisk/extensions.conf

# Should be writable
sudo chmod 644 /etc/asterisk/sip.conf
sudo chmod 644 /etc/asterisk/extensions.conf
```

---

## 🔒 Security Note

**⚠️ АНХААР:** Sudo without password нь security эрсдэлтэй!

**Илүү сайн шийдэл:**
1. Asterisk user руу шилжих:
   ```bash
   sudo -u asterisk /path/to/script.sh
   ```

2. Эсвэл Asterisk Manager Interface (AMI) ашиглах

3. Эсвэл Database Realtime (MySQL module суулгах)

---

## 📚 Next Steps

1. ✅ **Sudo setup хийх**
2. ✅ **Test manual creation**
3. ✅ **Test Python script**
4. ✅ **Test Flask app**
5. ✅ **Test Google OAuth → Auto SIP creation**

Амжилт хүсье! 🚀
