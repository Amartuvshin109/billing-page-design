# 🚀 Asterisk Billing Flask - Суулгах болон Ажиллуулах Заавар

## ✅ Файлууд шалгах

Таны Flask апп дараах бүтэцтэй байх ёстой:

```
flask_app/
├── app.py                      ✅ Flask application
├── requirements.txt            ✅ Python dependencies
├── QUICK_START.md             ✅ Хурдан заавар
├── README.md                  ✅ Дэлгэрэнгүй заавар
├── .gitignore                 ✅ Git ignore
│
├── templates/                 ✅ HTML templates
│   ├── base.html
│   ├── landing.html
│   ├── login.html
│   └── dashboard.html
│
└── static/js/                 ✅ JavaScript files
    ├── translations.js
    ├── snowfall.js
    └── dashboard.js
```

---

## 📋 Шаардлагатай зүйлс

1. **Python 3.7+** суусан байх
2. **pip** (Python package manager)
3. **Terminal/Command Prompt** нээх эрх

---

## 🔧 Алхам 1: Python шалгах

Terminal/CMD нээгээд:

```bash
python --version
```

эсвэл

```bash
python3 --version
```

**Хариу:** `Python 3.7.x` буюу илүү өндөр хувилбар гарах ёстой.

❌ Хэрэв Python байхгүй бол: https://www.python.org/downloads/ -аас татаж суулгана уу.

---

## 🔧 Алхам 2: flask_app folder руу орох

```bash
cd flask_app
```

**Шалгах:** `dir` (Windows) эсвэл `ls` (Mac/Linux) гүйцэтгээд дээрх файлууд харагдах ёстой.

---

## 🔧 Алхам 3: Virtual Environment үүсгэх (САНАЛ БОЛГОЖ БАЙНА)

Энэ нь таны системийн Python packages-уудтай холилдохоос сэргийлнэ.

### Windows:
```bash
python -m venv venv
venv\Scripts\activate
```

### Mac/Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```

**Амжилттай идэвхжсэн үед:** Command line-ийн өмнө `(venv)` гарч ирнэ.

```
(venv) C:\Users\YourName\flask_app>
```

---

## 🔧 Алхам 4: Flask суулгах

```bash
pip install Flask
```

эсвэл requirements.txt-аас:

```bash
pip install -r requirements.txt
```

**Шалгах:**
```bash
pip list
```

Жагсаалтад `Flask` болон `Werkzeug` харагдах ёстой.

---

## 🔧 Алхам 5: Flask аппыг ажиллуулах

```bash
python app.py
```

**Амжилттай эхэлбэл дараах мэдээлэл гарна:**

```
 * Serving Flask app 'app'
 * Debug mode: on
WARNING: This is a development server. Do not use it in a production deployment.
 * Running on http://127.0.0.1:5000
 * Running on http://0.0.0.0:5000
Press CTRL+C to quit
 * Restarting with stat
 * Debugger is active!
```

---

## 🌐 Алхам 6: Browser-аар нээх

Өөрийн browser (Chrome, Firefox, Safari, Edge) нээгээд:

```
http://localhost:5000
```

эсвэл

```
http://127.0.0.1:5000
```

**Танд Asterisk Billing нүүр хуудас (Landing Page) харагдах ёстой!**

---

## 🔐 Алхам 7: Нэвтрэх

Нүүр хуудас дээр **"Нэвтрэх"** товч дарж Login хуудас руу очоод:

### POSTPAID данс:
- **Утас:** `99991234`
- **Нууц үг:** `password123`

### PREPAID данс:
- **Утас:** `88887777`
- **Нууц үг:** `password123`

Нэвтэрсний дараа **Dashboard** харагдана!

---

## ✨ Dashboard боломжууд шалгах

✅ **3 Карт:**
- Үлдэгдэл/Зарцуулалт
- Дуудлагын төлбөр
- SMS төлбөр

✅ **3 Tab:**
- Дуудлагын түүх
- SMS түүх
- Цэнэглэлтийн түүх

✅ **Хэрэглэгчийн цэс** (баруун дээд буланд нэр дарах):
- Хэрэглэгчийн мэдээлэл (Profile Modal)
- Төлбөрийн мэдээлэл (Payment Modal)
- Гарах

✅ **Тохиргоо:**
- 🌐 Хэл солих (MN ↔ EN)
- 🌙 Сэдэв солих (Гэрэл ↔ Харанхуй)

---

## 🛑 Серверыг зогсоох

Terminal дээр:
```
Ctrl + C
```

---

## ⚠️ Түгээмэл асуудлууд

### 1️⃣ "Port 5000 already in use"
**Шийдэл:** Өөр port ашиглах

`app.py` файлын сүүлийн мөрийг өөрчил:
```python
app.run(debug=True, host='0.0.0.0', port=8000)
```

Дараа нь `http://localhost:8000` ашигла.

### 2️⃣ "No module named 'flask'"
**Шийдэл:** Flask суулгаагүй байна
```bash
pip install Flask
```

### 3️⃣ Хуудас харагдахгүй / Style алга
**Шийдэл:** Browser cache цэвэрлэх
- Windows/Linux: `Ctrl + Shift + R`
- Mac: `Cmd + Shift + R`

### 4️⃣ Template not found
**Шийдэл:** Зөв folder дотор байгаа эсэхийг шалгах
```bash
# Одоогийн folder:
pwd   # Mac/Linux
cd    # Windows

# flask_app дотор байх ёстой!
cd flask_app
python app.py
```

---

## 📱 Утсан дээр шалгах

Ижил WiFi-д холбогдсон утаснаас шалгах:

1. Компьютерийн IP хаягийг олох:

**Windows:**
```bash
ipconfig
```
`IPv4 Address` хайгаад хаягийг хуулах (Жишээ: 192.168.1.100)

**Mac/Linux:**
```bash
ifconfig
```
эсвэл
```bash
ip addr
```

2. Утсан дээр browser нээж:
```
http://192.168.1.100:5000
```

---

## 🎯 Дараагийн алхмууд

### Database холбох:
1. SQLite (Хялбар):
```bash
pip install Flask-SQLAlchemy
```

2. MySQL/PostgreSQL (Production):
```bash
pip install Flask-SQLAlchemy psycopg2-binary
```

### Production deploy:
- **Gunicorn** ашиглах:
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

- **Docker** ашиглах
- **Heroku** эсвэл **DigitalOcean** deploy хийх

---

## 📞 Тусламж

Асуудал гарвал:
1. Terminal дээрх error message-ийг унших
2. `app.py` файлын 178-179 мөрөнд `debug=True` байгаа эсэхийг шалгах
3. Flask documentation: https://flask.palletsprojects.com/

---

**Амжилт хүсье! 🎉 Asterisk Billing системийг амжилттай ажиллууллаа!**
