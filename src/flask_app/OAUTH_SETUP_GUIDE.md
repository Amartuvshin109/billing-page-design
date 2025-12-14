# 🔐 OAuth 2.0 Setup Guide

OAuth 2.0 нэвтрэх системийг production-д суулгах заавар.

---

## ✅ Одоогийн байдал

### **1. Password Hash:** ✅ Bcrypt хийгдсэн
```bash
# Шалгах:
python check_password_hash.py
```

### **2. OAuth 2.0 UI:** ✅ Бэлэн
- ✅ Google Login товчлуур
- ✅ Facebook Login товчлуур  
- ✅ Apple Sign In товчлуур
- ✅ Modal заавартай

### **3. Production API Keys:** ⚠️ Хэрэгтэй
Production-д ашиглахын тулд жинхэнэ API credentials авах хэрэгтэй.

---

## 🚀 OAuth 2.0 Providers Суулгах

---

## 1️⃣ Google OAuth 2.0

### Алхам 1: Google Cloud Console

1. **Google Cloud Console нээх:**
   ```
   https://console.cloud.google.com/
   ```

2. **Project үүсгэх:**
   - "New Project" дарах
   - Project нэр: `Asterisk Billing System`
   - "Create" дарах

3. **OAuth Consent Screen тохируулах:**
   - "APIs & Services" → "OAuth consent screen"
   - User Type: "External" сонгох
   - App name: `Asterisk Billing`
   - User support email: Таны email
   - Developer contact: Таны email
   - "Save and Continue"

4. **Credentials үүсгэх:**
   - "Credentials" → "Create Credentials" → "OAuth Client ID"
   - Application type: "Web application"
   - Name: `Asterisk Web Client`
   - Authorized redirect URIs:
     ```
     http://localhost:5000/oauth/google/callback
     http://yourdomain.com/oauth/google/callback
     ```
   - "Create" дарах

5. **Client ID болон Secret авах:**
   ```
   Client ID: 123456789-abc123.apps.googleusercontent.com
   Client Secret: GOCSPX-abc123def456
   ```

---

### Алхам 2: Flask App дотор суулгах

**Flask routes нэмэх (app.py):**

```python
from authlib.integrations.flask_client import OAuth

oauth = OAuth(app)

# Google OAuth Configuration
google = oauth.register(
    name='google',
    client_id='YOUR_GOOGLE_CLIENT_ID',
    client_secret='YOUR_GOOGLE_CLIENT_SECRET',
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={
        'scope': 'openid email profile'
    }
)

@app.route('/oauth/google/login')
def google_login():
    """Google OAuth нэвтрэх"""
    redirect_uri = url_for('google_callback', _external=True)
    return google.authorize_redirect(redirect_uri)

@app.route('/oauth/google/callback')
def google_callback():
    """Google OAuth callback"""
    try:
        token = google.authorize_access_token()
        user_info = token.get('userinfo')
        
        # Email шалгах
        email = user_info.get('email')
        name = user_info.get('name')
        google_id = user_info.get('sub')
        
        # Database дотор хэрэглэгч байгаа эсэхийг шалгах
        user = User.query.filter_by(email=email).first()
        
        if not user:
            # Шинэ хэрэглэгч үүсгэх
            user = User(
                phone=f'GOOGLE_{google_id[:8]}',
                name=name,
                email=email,
                type='PREPAID',
                password=bcrypt.generate_password_hash('oauth_user').decode('utf-8'),
                balance=0
            )
            db.session.add(user)
            db.session.commit()
        
        # Session-д хадгалах
        session['user_phone'] = user.phone
        session['user_name'] = user.name
        
        return redirect(url_for('dashboard'))
        
    except Exception as e:
        return redirect(url_for('login', error='Google нэвтрэх амжилтгүй'))
```

---

### Алхам 3: Packages суулгах

```bash
pip install authlib requests
```

---

### Алхам 4: Environment Variables

**.env файл үүсгэх:**

```bash
# Google OAuth
GOOGLE_CLIENT_ID=123456789-abc123.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=GOCSPX-abc123def456

# Flask
SECRET_KEY=your-super-secret-key-here
```

**config.py-д нэмэх:**

```python
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Google OAuth
    GOOGLE_CLIENT_ID = os.getenv('GOOGLE_CLIENT_ID')
    GOOGLE_CLIENT_SECRET = os.getenv('GOOGLE_CLIENT_SECRET')
```

---

## 2️⃣ Facebook Login

### Алхам 1: Facebook Developer Console

1. **Facebook Developers нээх:**
   ```
   https://developers.facebook.com/
   ```

2. **App үүсгэх:**
   - "My Apps" → "Create App"
   - Type: "Consumer"
   - App Name: `Asterisk Billing`
   - "Create App"

3. **Facebook Login нэмэх:**
   - Dashboard → "Add Product" → "Facebook Login"
   - "Settings" → "Client OAuth Settings"
   - Valid OAuth Redirect URIs:
     ```
     http://localhost:5000/oauth/facebook/callback
     http://yourdomain.com/oauth/facebook/callback
     ```

4. **App ID болон Secret авах:**
   - Settings → Basic
   ```
   App ID: 1234567890123456
   App Secret: abc123def456ghi789
   ```

---

### Алхам 2: Flask Routes

```python
# Facebook OAuth Configuration
facebook = oauth.register(
    name='facebook',
    client_id='YOUR_FACEBOOK_APP_ID',
    client_secret='YOUR_FACEBOOK_APP_SECRET',
    access_token_url='https://graph.facebook.com/v18.0/oauth/access_token',
    authorize_url='https://www.facebook.com/v18.0/dialog/oauth',
    api_base_url='https://graph.facebook.com/v18.0/',
    client_kwargs={'scope': 'email public_profile'}
)

@app.route('/oauth/facebook/login')
def facebook_login():
    redirect_uri = url_for('facebook_callback', _external=True)
    return facebook.authorize_redirect(redirect_uri)

@app.route('/oauth/facebook/callback')
def facebook_callback():
    try:
        token = facebook.authorize_access_token()
        resp = facebook.get('me?fields=id,name,email')
        user_info = resp.json()
        
        email = user_info.get('email')
        name = user_info.get('name')
        fb_id = user_info.get('id')
        
        # User үүсгэх эсвэл олох...
        
        session['user_phone'] = user.phone
        return redirect(url_for('dashboard'))
        
    except Exception as e:
        return redirect(url_for('login', error='Facebook нэвтрэх амжилтгүй'))
```

---

## 3️⃣ Apple Sign In

### Алхам 1: Apple Developer Console

1. **Apple Developer нээх:**
   ```
   https://developer.apple.com/account/
   ```

2. **App ID үүсгэх:**
   - Certificates, IDs & Profiles → Identifiers
   - "Sign In with Apple" capability нэмэх

3. **Service ID үүсгэх:**
   - Type: "Services IDs"
   - Identifier: `com.asterisk.billing.web`
   - Return URLs:
     ```
     http://localhost:5000/oauth/apple/callback
     http://yourdomain.com/oauth/apple/callback
     ```

4. **Key файл татах:**
   - Keys → "+" → "Sign In with Apple"
   - Key файл (.p8) татах
   - Key ID хадгалах

---

### Алхам 2: Flask Routes

```python
# Apple Sign In нь илүү төвөгтэй (JWT token үүсгэх хэрэгтэй)
# apple-auth-py package ашиглана

from apple_auth import AppleAuth

apple_auth = AppleAuth(
    client_id='com.asterisk.billing.web',
    team_id='YOUR_TEAM_ID',
    key_id='YOUR_KEY_ID',
    private_key_path='path/to/AuthKey_XXX.p8'
)

@app.route('/oauth/apple/callback', methods=['POST'])
def apple_callback():
    try:
        authorization_code = request.form.get('code')
        user_info = apple_auth.validate_authorization_code(authorization_code)
        
        # User үүсгэх...
        
    except Exception as e:
        return redirect(url_for('login', error='Apple нэвтрэх амжилтгүй'))
```

---

## 📦 Dependencies

**requirements.txt-д нэмэх:**

```txt
# OAuth 2.0
authlib==1.2.1
requests==2.31.0
python-dotenv==1.0.0

# Apple Sign In (optional)
apple-auth-py==0.4.0
```

**Суулгах:**

```bash
pip install -r requirements.txt
```

---

## 🗄️ Database Schema Update

**users хүснэгтэд OAuth fields нэмэх:**

```sql
ALTER TABLE users
ADD COLUMN oauth_provider VARCHAR(20) NULL COMMENT 'google, facebook, apple',
ADD COLUMN oauth_id VARCHAR(255) NULL COMMENT 'OAuth user ID',
ADD COLUMN avatar_url VARCHAR(500) NULL COMMENT 'Profile picture URL',
ADD INDEX idx_oauth (oauth_provider, oauth_id);
```

**models.py update:**

```python
class User(db.Model):
    # ... existing fields ...
    oauth_provider = db.Column(db.String(20), nullable=True)
    oauth_id = db.Column(db.String(255), nullable=True)
    avatar_url = db.Column(db.String(500), nullable=True)
```

---

## 🧪 Testing

### Local Testing

**1. Google OAuth тестлэх:**
```
http://localhost:5000/oauth/google/login
```

**2. Facebook тестлэх:**
```
http://localhost:5000/oauth/facebook/login
```

**3. Apple тестлэх:**
```
http://localhost:5000/oauth/apple/login
```

---

## 🔒 Security Best Practices

### 1. Environment Variables ашиглах
```python
# ❌ Буруу
GOOGLE_CLIENT_SECRET = 'abc123'

# ✅ Зөв
GOOGLE_CLIENT_SECRET = os.getenv('GOOGLE_CLIENT_SECRET')
```

### 2. HTTPS ашиглах
```python
# Production-д HTTPS заавал хэрэгтэй
app.config['SESSION_COOKIE_SECURE'] = True
app.config['SESSION_COOKIE_HTTPONLY'] = True
```

### 3. State parameter ашиглах
```python
# CSRF халдлагаас хамгаалах
@app.route('/oauth/google/login')
def google_login():
    state = secrets.token_urlsafe(32)
    session['oauth_state'] = state
    return google.authorize_redirect(redirect_uri, state=state)
```

---

## 📚 Resources

### Google OAuth
- [Google OAuth 2.0 Documentation](https://developers.google.com/identity/protocols/oauth2)
- [Google Cloud Console](https://console.cloud.google.com/)

### Facebook Login
- [Facebook Login Documentation](https://developers.facebook.com/docs/facebook-login/web)
- [Facebook Developer Console](https://developers.facebook.com/)

### Apple Sign In
- [Apple Sign In Documentation](https://developer.apple.com/sign-in-with-apple/)
- [Apple Developer Portal](https://developer.apple.com/account/)

### Libraries
- [Authlib Documentation](https://docs.authlib.org/en/latest/)
- [Flask-Dance](https://flask-dance.readthedocs.io/) (alternative)

---

## ✅ Хураангуй

### Одоо хийгдсэн:
- ✅ OAuth 2.0 UI (Google, Facebook, Apple)
- ✅ JavaScript modal заавартай
- ✅ Password bcrypt hash

### Production-д хийх:
1. ⏳ OAuth Provider credentials авах
2. ⏳ Flask routes нэмэх
3. ⏳ Database schema update
4. ⏳ Environment variables тохируулах
5. ⏳ HTTPS суулгах

---

**Туршиж үзээрэй!** 🎉

```bash
python app.py
# http://localhost:5000/login
# Google/Facebook/Apple товчлуур дарах
# → Modal нээгдэж заавар харуулна
```
