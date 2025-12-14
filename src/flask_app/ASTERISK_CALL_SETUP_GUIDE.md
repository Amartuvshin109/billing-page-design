# Asterisk дээр дуудлага хийх - Бүрэн гарын авлага

## 🎯 Зорилго

Asterisk Billing System-д бүртгэгдсэн хэрэглэгчээр:
1. ✅ SIP client холбогдох (Zoiper, Linphone, Softphone)
2. ✅ Хоорондоо дуудлага хийх
3. ✅ SMS илгээх (optional)

---

## 📋 Шаардлагатай зүйлс

### **A. Server талд:**
- ✅ Asterisk суусан байх
- ✅ MySQL database (`billing_db`)
- ✅ `sippeers` table үүссэн
- ✅ `extensions` table үүссэн
- ✅ Asterisk Realtime тохиргоо

### **B. Client талд:**
- ✅ SIP Client software (Zoiper, Linphone, MicroSIP)
- ✅ Хэрэглэгчийн SIP credentials (username, no password)

---

## 🔧 STEP 1: Asterisk Realtime Тохиргоо

### **1.1. Database Tables шалгах:**

```bash
mysql -u root -p billing_db
```

```sql
-- sippeers table
SELECT name, host, type, context, insecure FROM sippeers;

-- extensions table
SELECT context, exten, app, appdata FROM extensions;
```

**Expected:**
```
+----------+---------+--------+----------+-------------+
| name     | host    | type   | context  | insecure    |
+----------+---------+--------+----------+-------------+
| 77120077 | dynamic | friend | internal | invite,port |
+----------+---------+--------+----------+-------------+
```

---

### **1.2. Asterisk Realtime Configuration:**

#### **A. `/etc/asterisk/extconfig.conf`**

```bash
sudo nano /etc/asterisk/extconfig.conf
```

```ini
[settings]
sippeers => mysql,asterisk,sippeers
sipusers => mysql,asterisk,sippeers
extensions => mysql,asterisk,extensions
```

**Тайлбар:**
- `sippeers => mysql,asterisk,sippeers` - SIP peers-ийг MySQL `billing_db` database-аас унших
- `extensions => mysql,asterisk,extensions` - Dialplan-ийг database-аас унших

---

#### **B. `/etc/asterisk/res_config_mysql.conf`**

```bash
sudo nano /etc/asterisk/res_config_mysql.conf
```

```ini
[general]
dbhost = localhost
dbname = billing_db
dbuser = root
dbpass = YOUR_MYSQL_ROOT_PASSWORD
dbport = 3306
dbcharset = utf8mb4
```

**⚠️ АНХААР:** `dbpass` дээр MySQL root нууц үгээ бичнэ үү!

---

#### **C. `/etc/asterisk/sip.conf`**

```bash
sudo nano /etc/asterisk/sip.conf
```

```ini
[general]
context=internal                ; Default context
allowguest=no                   ; Гадны хэрэглэгч хориглох
language=mn                     ; Монгол хэл
bindport=5060                   ; SIP port
bindaddr=0.0.0.0                ; Бүх IP-д bind хийх

; Audio codecs
disallow=all
allow=ulaw
allow=alaw
allow=gsm

; Realtime configuration
rtcachefriends=yes              ; Cache database entries
rtsavesysname=yes               ; Save system name
rtupdate=yes                    ; Update database
rtautoclear=yes                 ; Auto-clear cache

; NAT settings (if behind router)
nat=no
localnet=192.168.1.0/255.255.255.0  ; Local network
externip=YOUR_PUBLIC_IP              ; Public IP (if needed)

; SIP MESSAGE support (SMS)
accept_outofcall_message=yes
auth_message_requests=no
outofcall_message_context=sms
```

---

#### **D. `/etc/asterisk/extensions.conf`**

```bash
sudo nano /etc/asterisk/extensions.conf
```

```ini
[general]
static=yes
writeprotect=no

; Internal context - бүх хэрэглэгчид хоорондоо дуудлага хийх
[internal]
; Database-аас extension уншина (Realtime)
switch => Realtime/@extensions

; Fallback: Manual extension pattern
exten => _XXXX,1,NoOp(Calling ${EXTEN})
exten => _XXXX,n,Dial(SIP/${EXTEN},30)
exten => _XXXX,n,Hangup()

; 8 digit numbers (77XXXXXX)
exten => _XXXXXXXX,1,NoOp(Calling ${EXTEN})
exten => _XXXXXXXX,n,Dial(SIP/${EXTEN},30)
exten => _XXXXXXXX,n,Hangup()

; Echo test (для тестирования)
exten => 600,1,Answer()
exten => 600,n,Playback(demo-echotest)
exten => 600,n,Echo()
exten => 600,n,Playback(demo-echodone)
exten => 600,n,Hangup()

; Voicemail (optional)
exten => *97,1,VoiceMailMain(${CALLERID(num)})
exten => *97,n,Hangup()

; SMS context (optional)
[sms]
exten => _X.,1,NoOp(Received SMS from ${MESSAGE(from)} to ${MESSAGE(to)})
exten => _X.,n,Set(MSGBODY=${MESSAGE(body)})
exten => _X.,n,Verbose(1,SMS: ${MSGBODY})
exten => _X.,n,Hangup()
```

**Тайлбар:**
- `switch => Realtime/@extensions` - Database-аас extensions уншина
- `_XXXXXXXX` - 8 оронтой дугаар (77120077)
- `600` - Echo test (дууны тест)

---

### **1.3. Asterisk Reload:**

```bash
# MySQL module ачааллах
sudo asterisk -rx "module load res_config_mysql.so"

# Module loaded эсэхийг шалгах
sudo asterisk -rx "module show like res_config"

# Reload бүх modules
sudo asterisk -rx "sip reload"
sudo asterisk -rx "dialplan reload"
sudo asterisk -rx "core reload"

# Эсвэл Asterisk бүхэлд нь дахин ачааллах
sudo systemctl restart asterisk
```

---

### **1.4. Connection тест:**

```bash
# Asterisk CLI руу орох
sudo asterisk -rvvv

# Database холболт шалгах
CLI> realtime load sippeers name 77120077

# SIP peers харах
CLI> sip show peers

# Extensions харах
CLI> dialplan show internal

# Exit
CLI> exit
```

**Expected output:**
```
Name/username  Host         Dyn Forcerport ACL Port  Status
77120077       (Unspecified) D  No             0     Unmonitored
```

---

## 📱 STEP 2: SIP Client холбох

### **2.1. SIP Client татах:**

**Windows/Mac/Linux:**
- **Zoiper** (FREE): https://www.zoiper.com/
- **Linphone** (FREE): https://www.linphone.org/
- **MicroSIP** (Windows only): https://www.microsip.org/
- **X-Lite**: https://www.counterpath.com/x-lite/

**Android:**
- Zoiper (Google Play)
- Linphone (Google Play)

**iOS:**
- Zoiper (App Store)
- Linphone (App Store)

---

### **2.2. Zoiper тохиргоо (жишээ):**

#### **Account нэмэх:**

1. Zoiper нээх
2. **Settings** → **Accounts** → **Add Account**
3. **SIP** сонгох

#### **Account details:**

```
Account Name:    Amaraa (77120077)
Domain:          YOUR_ASTERISK_SERVER_IP (эсвэл localhost)
Username:        77120077
Password:        (хоосон орхих - NO PASSWORD!)
```

#### **Advanced settings:**

```
Authentication:  None (эсвэл "Allow insecure")
Transport:       UDP
Port:            5060
```

4. **Save** дарах
5. **Status:** "Registered" харагдана

---

### **2.3. Linphone тохиргоо:**

1. Linphone нээх
2. **Menu** → **Preferences** → **Manage SIP Accounts**
3. **Add** дарах

```
Username:        77120077
Password:        (хоосон)
Domain:          YOUR_ASTERISK_SERVER_IP
Transport:       UDP
```

4. **Add** → **Done**
5. Status: **Registered** харагдана

---

## ☎️ STEP 3: Дуудлага тест хийх

### **3.1. Echo Test (600):**

**Zoiper/Linphone дээр:**
1. Dial pad нээх
2. `600` гэж бичих
3. **Call** дарах
4. Та өөрийн дууг сонсоно (echo test)

**CLI дээр харах:**
```bash
sudo asterisk -rvvv
```

**Output:**
```
-- Executing [600@internal:1] Answer("SIP/77120077-00000001", "") in new stack
-- Executing [600@internal:2] Echo("SIP/77120077-00000001", "") in new stack
```

---

### **3.2. Хоёр хэрэглэгч хооронд дуудлага:**

#### **A. Хоёр дахь хэрэглэгч үүсгэх:**

```bash
cd flask_app
python create_user_with_asterisk.py

# Input:
Утасны дугаар: 77120088
Нэр: Dorj
...
```

#### **B. Хоёр дахь SIP Client холбох:**

- **Компьютер 2** эсвэл **Mobile app** дээр
- Username: `77120088`
- Password: (хоосон)
- Domain: YOUR_ASTERISK_SERVER_IP

#### **C. Дуудлага хийх:**

**77120077 → 77120088 руу дуудна:**
1. Zoiper дээр `77120088` гэж бичих
2. **Call** дарах
3. 77120088 дугаарын SIP client дуугарна (ringing)
4. **Answer** дарах
5. Ярилцана!

---

### **3.3. Asterisk CLI дээр харах:**

```bash
sudo asterisk -rvvv
```

**Дуудлага үед:**
```
-- Executing [77120088@internal:1] Dial("SIP/77120077-00000001", "SIP/77120088,30") in new stack
-- Called SIP/77120088
-- SIP/77120088-00000002 is ringing
-- SIP/77120088-00000002 answered SIP/77120077-00000001
-- Native bridging SIP/77120077-00000001 and SIP/77120088-00000002
```

---

## 🧪 STEP 4: Тестлэх checklist

### ✅ **Database:**
```bash
mysql -u root -p billing_db -e "SELECT name FROM sippeers;"
```

### ✅ **Asterisk Modules:**
```bash
sudo asterisk -rx "module show like res_config"
```

### ✅ **SIP Peers:**
```bash
sudo asterisk -rx "sip show peers"
```

### ✅ **Realtime Load:**
```bash
sudo asterisk -rx "realtime load sippeers name 77120077"
```

### ✅ **Dialplan:**
```bash
sudo asterisk -rx "dialplan show internal"
```

### ✅ **SIP Registration:**
- Zoiper/Linphone Status: **Registered** (ногоон)

### ✅ **Echo Test:**
- Дуудах: `600`
- Өөрийн дууг сонсох

### ✅ **Peer-to-Peer Call:**
- 77120077 → 77120088 дуудлага
- Хариу авах
- Ярилцах

---

## 🐛 Troubleshooting

### **Problem 1: "Not Registered" гэсэн алдаа**

**Шалтгаан:**
- Asterisk ажиллахгүй байна
- Network холболт муу
- SIP port хаалттай байна

**Шийдэл:**
```bash
# Asterisk ажиллаж байгаа эсэх
sudo systemctl status asterisk

# SIP port нээлттэй эсэх
sudo netstat -tulpn | grep 5060

# Firewall шалгах
sudo ufw allow 5060/udp

# Asterisk restart
sudo systemctl restart asterisk
```

---

### **Problem 2: Echo test ажиллахгүй (600)**

**Шалтгаан:**
- `extensions.conf` буруу тохируулагдсан
- Dialplan reload хийгээгүй

**Шийдэл:**
```bash
# extensions.conf шалгах
sudo nano /etc/asterisk/extensions.conf

# [internal] context байгаа эсэх
# exten => 600,1,Answer() байгаа эсэх

# Reload
sudo asterisk -rx "dialplan reload"
sudo asterisk -rx "dialplan show internal"
```

---

### **Problem 3: Peer-to-peer дуудлага ажиллахгүй**

**Шалтгаан:**
- `sippeers` table-д хоёр дахь хэрэглэгч байхгүй
- Dialplan буруу

**Шийдэл:**
```bash
# Database шалгах
mysql -u root -p billing_db -e "SELECT name FROM sippeers;"

# SIP peers шалгах
sudo asterisk -rx "sip show peers"

# Dialplan шалгах
sudo asterisk -rx "dialplan show internal"

# Debug mode
sudo asterisk -rvvv
sip set debug on
```

---

### **Problem 4: "403 Forbidden" алдаа**

**Шалтгаан:**
- Password шаардаж байна
- `insecure=invite,port` тохируулаагүй

**Шийдэл:**
```sql
-- Database update
UPDATE sippeers SET insecure = 'invite,port' WHERE name = '77120077';
```

```bash
# Asterisk reload
sudo asterisk -rx "sip reload"
```

---

## 📊 Network Requirements

### **Local Network (same LAN):**
- ✅ Server IP: 192.168.1.100
- ✅ Client 1: 192.168.1.101
- ✅ Client 2: 192.168.1.102
- ✅ Port: 5060 (SIP)
- ✅ Port: 10000-20000 (RTP voice)

### **Remote (Internet):**
- ✅ Public IP эсвэл domain (sip.example.com)
- ✅ Port forwarding: 5060 UDP
- ✅ Port forwarding: 10000-20000 UDP
- ✅ `/etc/asterisk/sip.conf`:
  ```ini
  externip=YOUR_PUBLIC_IP
  localnet=192.168.1.0/255.255.255.0
  ```

---

## 🎉 Success Criteria

### ✅ **Phase 1: Setup**
- [x] Database tables үүссэн
- [x] Asterisk Realtime configured
- [x] `res_config_mysql` loaded
- [x] SIP peers database-аас unшиж байна

### ✅ **Phase 2: Registration**
- [x] Zoiper/Linphone "Registered" статустай
- [x] `sip show peers` хэрэглэгч харуулж байна
- [x] IP address болон port харагдаж байна

### ✅ **Phase 3: Calling**
- [x] Echo test (600) ажиллаж байна
- [x] Peer-to-peer (77120077 → 77120088) ажиллаж байна
- [x] Audio дуу сонсогдож байна
- [x] CDR logs үүссэн байна

---

## 🚀 Next Steps

### **1. CDR (Call Detail Records) идэвхжүүлэх:**

```ini
# /etc/asterisk/cdr_mysql.conf
[global]
hostname=localhost
dbname=billing_db
table=call_cdr
user=root
password=YOUR_MYSQL_ROOT_PASSWORD
```

```bash
sudo asterisk -rx "module load cdr_mysql.so"
sudo asterisk -rx "cdr mysql status"
```

### **2. Billing Integration:**
- Дуудлага дууссаны дараа `call_cdr` table шалгах
- Python script ашиглан балансаас хасах
- Real-time balance update

### **3. SMS Support:**
- `/etc/asterisk/sip.conf`: `accept_outofcall_message=yes`
- `[sms]` context тохируулах
- Database-д SMS CDR хадгалах

---

## 📚 Холбоотой файлууд

| Файл | Тайлбар |
|------|---------|
| `/etc/asterisk/extconfig.conf` | Realtime mapping |
| `/etc/asterisk/res_config_mysql.conf` | MySQL холболт |
| `/etc/asterisk/sip.conf` | SIP тохиргоо |
| `/etc/asterisk/extensions.conf` | Dialplan |
| `setup_legacy_sip_realtime.sql` | Database schema |
| `create_user_with_asterisk.py` | Хэрэглэгч үүсгэх script |

---

## 📞 Дэмжлэг

Асуулт байвал:
- 📖 Documentation: `/flask_app/DOCS_INDEX.md`
- 🐛 Troubleshooting: `/flask_app/TROUBLESHOOTING.md`
- 📧 Email: support@asterisk-billing.mn

---

**Амжилт хүсье!** 🎉☎️
