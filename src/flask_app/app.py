"""
Asterisk Billing System - Flask Application
MySQL Database Integration with bcrypt authentication + Google OAuth 2.0
"""
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from flask_bcrypt import Bcrypt
from datetime import datetime, timedelta
from sqlalchemy import func, extract
import os
import secrets
import requests
import json

from config import config
from models import db, User, CallCDR, SmsCDR, TopupLog, MonthlyBill, AuthUser
from asterisk_integration import AsteriskIntegration

# Flask app үүсгэх
app = Flask(__name__)

# Configuration ачааллах
env = os.environ.get('FLASK_ENV', 'development')
app.config.from_object(config[env])

# Database initialization
db.init_app(app)

# Bcrypt initialization (password hashing)
bcrypt = Bcrypt(app)


# ============================================
# Startup Checks
# ============================================

def check_oauth_config():
    """Google OAuth тохиргоо шалгах"""
    client_id = app.config.get('GOOGLE_CLIENT_ID')
    client_secret = app.config.get('GOOGLE_CLIENT_SECRET')
    
    if not client_id or client_id == 'your-google-client-id.apps.googleusercontent.com':
        print("\n" + "="*70)
        print("⚠️  WARNING: Google OAuth тохиргоо байхгүй!")
        print("="*70)
        print("📌 .env файлд дараах утгуудыг оруулна уу:")
        print("   GOOGLE_CLIENT_ID=your-client-id.apps.googleusercontent.com")
        print("   GOOGLE_CLIENT_SECRET=your-client-secret")
        print("\n📖 Дэлгэрэнгүй: MIGRATION_GUIDE.md болон QUICK_START.md")
        print("🌐 Google Cloud Console: https://console.cloud.google.com")
        print("="*70)
        print("✅ Утас + Нууц үг нэвтрэх ажиллана (Google OAuth идэвхгүй)\n")
        return False
    return True

# Check OAuth config on startup
with app.app_context():
    check_oauth_config()


# ============================================
# Jinja2 Template Filters
# ============================================

@app.template_filter('format_phone')
def format_phone_filter(phone):
    """Jinja2 filter: Утасны дугаар форматлах: 77112233 -> 7711 2233"""
    return format_phone(phone)


# ============================================
# Helper Functions
# ============================================

def format_phone(phone):
    """Утасны дугаар форматлах: 77112233 -> 7711 2233"""
    if not phone:
        return ''
    phone_clean = phone.replace(' ', '').replace('-', '')
    if len(phone_clean) == 8:
        return f"{phone_clean[:4]} {phone_clean[4:]}"
    return phone_clean


def verify_password(hashed_password, plain_password):
    """Password шалгах"""
    try:
        return bcrypt.check_password_hash(hashed_password, plain_password)
    except:
        # Plain text password шалгах (migration хугацаанд)
        return hashed_password == plain_password


def get_user_data(phone):
    """Хэрэглэгчийн мэдээллийг татах"""
    user = User.query.filter_by(phone=phone).first()
    if not user:
        return None
    
    return {
        'phone_number': user.phone,
        'name': user.name or 'User',
        'account_id': user.account_id or f'AST-{user.id}',
        'account_type': user.type,
        'balance': user.balance,  # Database balance
        'credit_limit': user.credit_limit,
        'price_per_minute': user.voice_price,
        'price_per_sms': user.sms_price,
        'email': user.email or f'{user.phone}@asterisk.mn',
        'registered_date': user.created_at.strftime('%Y-%m-%d') if user.created_at else '',
        'avatar_url': user.avatar_url,  # Profile picture
        'oauth_provider': user.oauth_provider  # Google, etc.
    }


def calculate_real_time_balance(user):
    """
    Real-time balance тоцоолох
    PREPAID: нэглэсэн - Зарцуулсан
    POSTPAID: Credit Limit - Одоогийн сарын зарцуулалт
    """
    if user.type == 'PREPAID':
        # Нийт цэнэглэлт
        total_topup = db.session.query(func.sum(TopupLog.amount)).filter(
            TopupLog.phone == user.phone
        ).scalar() or 0
        
        # Нийт дуудлагын төлбөр
        total_calls = db.session.query(func.sum(CallCDR.call_charge)).filter(
            CallCDR.src_id == user.phone
        ).scalar() or 0
        
        # Нийт SMS төлбөр
        total_sms = db.session.query(func.sum(SmsCDR.sms_charge)).filter(
            SmsCDR.src_id == user.phone
        ).scalar() or 0
        
        return total_topup - total_calls - total_sms
    
    else:  # POSTPAID
        # Одоогийн сарын дуудлагын төлбөр
        month_calls = db.session.query(func.sum(CallCDR.call_charge)).filter(
            CallCDR.src_id == user.phone,
            extract('month', CallCDR.call_date) == datetime.now().month,
            extract('year', CallCDR.call_date) == datetime.now().year
        ).scalar() or 0
        
        # Одоогийн сарын SMS төлбөр
        month_sms = db.session.query(func.sum(SmsCDR.sms_charge)).filter(
            SmsCDR.src_id == user.phone,
            extract('month', SmsCDR.sms_date) == datetime.now().month,
            extract('year', SmsCDR.sms_date) == datetime.now().year
        ).scalar() or 0
        
        return user.credit_limit - month_calls - month_sms


def get_call_history(phone, limit=30):
    """Дуудлагын түүх (сүүлийн 30 хоног)"""
    thirty_days_ago = datetime.now() - timedelta(days=30)
    
    calls = CallCDR.query.filter(
        CallCDR.src_id == phone,
        CallCDR.call_date >= thirty_days_ago
    ).order_by(CallCDR.call_date.desc()).limit(50).all()
    
    return [call.to_dict() for call in calls]


def get_sms_history(phone, limit=30):
    """SMS түүх (сүүлийн 30 хоног)"""
    thirty_days_ago = datetime.now() - timedelta(days=30)
    
    sms_list = SmsCDR.query.filter(
        SmsCDR.src_id == phone,
        SmsCDR.sms_date >= thirty_days_ago
    ).order_by(SmsCDR.sms_date.desc()).limit(50).all()
    
    return [sms.to_dict() for sms in sms_list]


def get_topup_history(phone, limit=10):
    """Цэнэглэлтийн түүх"""
    topups = TopupLog.query.filter_by(phone=phone).order_by(
        TopupLog.created_at.desc()
    ).limit(limit).all()
    
    return [topup.to_dict() for topup in topups]


def get_monthly_payments(phone, account_type):
    """Сарын төлбөрийн түүх"""
    if account_type == 'POSTPAID':
        # POSTPAID: monthly_bills хүснэгтэс авах
        bills = MonthlyBill.query.filter_by(phone=phone).order_by(
            MonthlyBill.year.desc(),
            MonthlyBill.month.desc()
        ).limit(6).all()
        
        return [bill.to_dict() for bill in bills]
    
    else:
        # PREPAID: Сар үрийн topup болон usage тооцоолох
        # Энэ хэсгийг илүү нарийвчилсан бичих хэрэгтэй
        # Одоогоор хоосон буцаах
        return []


def calculate_call_cost(phone, days=30):
    """Дуудлагын нийт төлбөр"""
    days_ago = datetime.now() - timedelta(days=days)
    
    total = db.session.query(func.sum(CallCDR.call_charge)).filter(
        CallCDR.src_id == phone,
        CallCDR.call_date >= days_ago
    ).scalar()
    
    return total or 0


def calculate_sms_cost(phone, days=30):
    """SMS нийт төлбөр"""
    days_ago = datetime.now() - timedelta(days=days)
    
    total = db.session.query(func.sum(SmsCDR.sms_charge)).filter(
        SmsCDR.src_id == phone,
        SmsCDR.sms_date >= days_ago
    ).scalar()
    
    return total or 0


def create_asterisk_sip_account(user):
    """
    Asterisk PBX дээр SIP account үүсгэх
    Шинэ хэрэглэгч бүртгэгдэх үед автоматаар уудагдана
    
    Args:
        user: User object (User model instance)
    
    Returns:
        dict: {'success': bool, 'sip_data': dict or None, 'message': str}
    """
    try:
        # Asterisk integration үүсгэх
        # mode='file' - Configuration files (sip.conf, extensions.conf) засварлах
        # sip_type='legacy' - Legacy SIP (chan_sip) - NO PASSWORD!
        asterisk = AsteriskIntegration(mode='file', sip_type='legacy', db=db)
        
        # SIP account үүсгэх (НУУЦ ҮГ ОГТХОН АШИГЛАХГҮЙ - legacy SIP)
        sip_result = asterisk.create_sip_account(
            username=user.phone,
            password="",  # NO PASSWORD for legacy SIP
            display_name=user.name or f'User-{user.phone}',
            extension=user.phone,
            account_type=user.type  # PREPAID or POSTPAID
        )
        
        if sip_result['success']:
            app.logger.info(f"✅ Asterisk SIP account үүсгэгдлээ: {user.phone}")
            return {
                'success': True,
                'sip_data': {
                    'sip_username': user.phone,
                    'sip_password': 'NO PASSWORD (IP-based auth)',  # Legacy SIP нууц үггүй
                    'sip_domain': 'localhost',
                    'extension': user.phone
                },
                'message': 'SIP account амжилттай үүсгэгдлээ'
            }
        else:
            app.logger.error(f"❌ Asterisk SIP үүсгэх алдаа: {sip_result['message']}")
            return {
                'success': False,
                'sip_data': None,
                'message': sip_result['message']
            }
    
    except Exception as e:
        app.logger.error(f"❌ Asterisk integration алдаа: {str(e)}")
        # Asterisk алдаа гарсан ч billing system үүсгэхийг үргэлжлүүлнэ
        return {
            'success': False,
            'sip_data': None,
            'message': f'Asterisk алдаа: {str(e)} (Billing систем хэвийн үргэлжилнэ)'
        }


# ============================================
# Routes
# ============================================

@app.route('/')
def landing():
    """Нүүр хуудас"""
    return render_template('landing.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Нэвтрэх хуудас"""
    if request.method == 'POST':
        phone_number = request.form.get('phone_number', '').replace(' ', '').replace('-', '')
        password = request.form.get('password', '')
        
        # Database-аас хэрэглэгч хайх
        user = User.query.filter_by(phone=phone_number).first()
        
        if user and verify_password(user.password, password):
            # Session үүсгэх
            session['phone_number'] = user.phone
            session['logged_in'] = True
            session['user_type'] = user.type
            session.permanent = True
            
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error='Invalid credentials')
    
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    """
    Бүртгүүлэх хуудас - Шинэ хэрэглэгч үүсгэх
    
    Процесс:
    1. Form validation
    2. Database-д хэрэглэгч үүсгэх
    3. Asterisk PBX дээр SIP account үүсгэх (FILE MODE)
    4. Автоматаар нэвтрэх
    5. Dashboard руу шилжих
    """
    if request.method == 'POST':
        try:
            # Form-аас мэдээлэл авах
            phone_number = request.form.get('phone_number', '').replace(' ', '').replace('-', '')
            name = request.form.get('name', '').strip()
            email = request.form.get('email', '').strip() or None
            password = request.form.get('password', '')
            confirm_password = request.form.get('confirm_password', '')
            account_type = request.form.get('account_type', 'PREPAID')
            
            # ========================================
            # 1. VALIDATION
            # ========================================
            
            # Phone number validation
            if not phone_number or len(phone_number) != 8 or not phone_number.isdigit():
                return render_template('register.html', error='Утасны дугаар 8 оронтой тоо байх ёстой!')
            
            # Name validation
            if not name or len(name) < 2:
                return render_template('register.html', error='Нэр хамгийн багадаа 2 тэмдэгт байх ёстой!')
            
            # Password validation
            if not password or len(password) < 6:
                return render_template('register.html', error='Нууц үг хамгийн багадаа 6 тэмдэгт байх ёстой!')
            
            if password != confirm_password:
                return render_template('register.html', error='Нууц үг таарахгүй байна!')
            
            # Email validation (optional)
            if email and '@' not in email:
                return render_template('register.html', error='Email буруу форматтай байна!')
            
            # Check if user already exists
            existing_user = User.query.filter_by(phone=phone_number).first()
            if existing_user:
                return render_template('register.html', error='Энэ утасны дугаараар аль хэдийн бүртгэлтэй байна!')
            
            # Check email uniqueness (if provided)
            if email:
                existing_email = User.query.filter_by(email=email).first()
                if existing_email:
                    return render_template('register.html', error='Энэ email-ээр аль хэдийн бүртгэлтэй байна!')
            
            # ========================================
            # 2. CREATE USER IN DATABASE
            # ========================================
            
            # Password hash-лах
            hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
            
            # Default values
            voice_price = 15  # 15₮/мин
            sms_price = 10    # 10₮/SMS
            balance = 0       # Эхний үлдэгдэл 0₮
            credit_limit = 0  # Credit limit (PREPAID)
            
            # Шинэ хэрэглэгч үүсгэх
            new_user = User(
                phone=phone_number,
                name=name,
                email=email,
                type=account_type,
                password=hashed_password,
                voice_price=voice_price,
                sms_price=sms_price,
                balance=balance,
                credit_limit=credit_limit,
                created_at=datetime.now()
            )
            
            db.session.add(new_user)
            db.session.commit()
            
            app.logger.info(f"✅ Шинэ хэрэглэгч үүсгэгдлээ: {phone_number} ({name})")
            
            # ========================================
            # 3. CREATE ASTERISK SIP ACCOUNT
            # ========================================
            
            sip_result = create_asterisk_sip_account(new_user)
            
            if sip_result['success']:
                app.logger.info(f"✅ Asterisk SIP account үүсгэгдлээ: {phone_number}")
            else:
                app.logger.warning(f"⚠️ Asterisk SIP үүсгэхэд алдаа гарсан (Billing систем хэвийн): {sip_result['message']}")
            
            # ========================================
            # 4. AUTO LOGIN
            # ========================================
            
            session['phone_number'] = new_user.phone
            session['logged_in'] = True
            session['user_type'] = new_user.type
            session.permanent = True
            
            app.logger.info(f"✅ Автоматаар нэвтэрлээ: {phone_number}")
            
            # ========================================
            # 5. REDIRECT TO DASHBOARD
            # ========================================
            
            return redirect(url_for('dashboard'))
        
        except Exception as e:
            db.session.rollback()
            app.logger.error(f"❌ Бүртгүүлэх алдаа: {str(e)}")
            return render_template('register.html', error=f'Систем алдаа гарлаа. Дахин оролдоно уу.')
    
    # GET request - бүртгүүлэх form харуулах
    return render_template('register.html')


@app.route('/dashboard')
def dashboard():
    """Dashboard хуудас - нэвтэрсэн хэрэглэгчдэд"""
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    phone_number = session.get('phone_number')
    
    # Хэрэглэгчийн мэдээлэл
    user = get_user_data(phone_number)
    
    if not user:
        return redirect(url_for('logout'))
    
    # Түүхүүд татах
    call_history = get_call_history(phone_number)
    sms_history = get_sms_history(phone_number)
    recharge_history = get_topup_history(phone_number)
    monthly_payments = get_monthly_payments(phone_number, user['account_type'])
    
    # Нийт төлбөр тооцоолох
    total_call_cost = calculate_call_cost(phone_number)
    total_sms_cost = calculate_sms_cost(phone_number)
    
    return render_template(
        'dashboard.html',
        user=user,
        call_history=call_history,
        sms_history=sms_history,
        recharge_history=recharge_history,
        monthly_payments=monthly_payments,
        total_call_cost=total_call_cost,
        total_sms_cost=total_sms_cost
    )


@app.route('/logout')
def logout():
    """Гарах"""
    session.clear()
    return redirect(url_for('landing'))


# ============================================
# Admin Login Routes
# ============================================

@app.route('/admin-login', methods=['GET', 'POST'])
def admin_login():
    """Админ нэвтрэх хуудас"""
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        
        # Database-аас админ хэрэглэгч хайх
        admin = AuthUser.query.filter_by(username=username).first()
        
        if admin and verify_password(admin.password, password):
            # Session үүсгэх
            session['admin_username'] = admin.username
            session['admin_logged_in'] = True
            session.permanent = True
            
            return redirect(url_for('admin_dashboard'))
        else:
            return render_template('admin_login.html', error='Нэвтрэх нэр эсвэл нууц үг буруу байна')
    
    return render_template('admin_login.html')


@app.route('/admin-dashboard')
def admin_dashboard():
    """Админ dashboard"""
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    
    admin_username = session.get('admin_username')
    
    # Statistics татах
    total_users = User.query.count()
    prepaid_users = User.query.filter_by(type='PREPAID').count()
    postpaid_users = User.query.filter_by(type='POSTPAID').count()
    
    # Сүүлийн 7 хоногийн дуудлага
    seven_days_ago = datetime.now() - timedelta(days=7)
    recent_calls = CallCDR.query.filter(CallCDR.call_date >= seven_days_ago).count()
    
    # Сүүлийн 7 хоногийн SMS
    recent_sms = SmsCDR.query.filter(SmsCDR.sms_date >= seven_days_ago).count()
    
    # Сүүлийн 7 хоногийн цэнэглэлт
    recent_topups_sum = db.session.query(func.sum(TopupLog.amount)).filter(
        TopupLog.created_at >= seven_days_ago
    ).scalar() or 0
    
    # Нийт revenue (сүүлийн 30 хоног)
    thirty_days_ago = datetime.now() - timedelta(days=30)
    total_call_revenue = db.session.query(func.sum(CallCDR.call_charge)).filter(
        CallCDR.call_date >= thirty_days_ago
    ).scalar() or 0
    total_sms_revenue = db.session.query(func.sum(SmsCDR.sms_charge)).filter(
        SmsCDR.sms_date >= thirty_days_ago
    ).scalar() or 0
    
    total_revenue = total_call_revenue + total_sms_revenue
    
    # Бүх хэрэглэгчдийн жагсаалт
    users = User.query.order_by(User.created_at.desc()).limit(100).all()
    users_list = [user.to_dict() for user in users]
    
    return render_template(
        'admin_dashboard.html',
        admin_username=admin_username,
        total_users=total_users,
        prepaid_users=prepaid_users,
        postpaid_users=postpaid_users,
        recent_calls=recent_calls,
        recent_sms=recent_sms,
        recent_topups_sum=recent_topups_sum,
        total_revenue=total_revenue,
        users=users_list
    )


@app.route('/admin-logout')
def admin_logout():
    """Админ гарах"""
    session.pop('admin_username', None)
    session.pop('admin_logged_in', None)
    return redirect(url_for('admin_login'))


# ============================================
# Google OAuth 2.0 Routes
# ============================================

@app.route('/oauth/google/login')
def google_login():
    """Google OAuth нэвтрэх эхлүүлэх"""
    # OAuth state parameter үүсгэх (CSRF халдлагаас хамгаалах)
    state = secrets.token_urlsafe(32)
    session['oauth_state'] = state
    
    # Google OAuth URL үүсгэх
    client_id = app.config.get('GOOGLE_CLIENT_ID')
    redirect_uri = url_for('google_callback', _external=True)
    scope = 'openid email profile'
    
    auth_url = (
        f"https://accounts.google.com/o/oauth2/v2/auth?"
        f"client_id={client_id}&"
        f"redirect_uri={redirect_uri}&"
        f"response_type=code&"
        f"scope={scope}&"
        f"state={state}&"
        f"access_type=offline&"
        f"prompt=select_account"
    )
    
    return redirect(auth_url)


@app.route('/oauth/google/callback')
def google_callback():
    """Google OAuth callback handler"""
    try:
        # State parameter шалгах (CSRF protection)
        state = request.args.get('state')
        if state != session.get('oauth_state'):
            return render_template('login.html', error='Invalid OAuth state. Please try again.')
        
        # Authorization code авах
        code = request.args.get('code')
        if not code:
            error = request.args.get('error', 'Unknown error')
            return render_template('login.html', error=f'Google login failed: {error}')
        
        # Access token авах
        token_url = 'https://oauth2.googleapis.com/token'
        token_data = {
            'code': code,
            'client_id': app.config.get('GOOGLE_CLIENT_ID'),
            'client_secret': app.config.get('GOOGLE_CLIENT_SECRET'),
            'redirect_uri': url_for('google_callback', _external=True),
            'grant_type': 'authorization_code'
        }
        
        token_response = requests.post(token_url, data=token_data)
        token_json = token_response.json()
        
        if 'error' in token_json:
            return render_template('login.html', error=f"Token error: {token_json.get('error_description', 'Unknown')}")
        
        access_token = token_json.get('access_token')
        
        # User info авах
        userinfo_url = 'https://www.googleapis.com/oauth2/v2/userinfo'
        headers = {'Authorization': f'Bearer {access_token}'}
        userinfo_response = requests.get(userinfo_url, headers=headers)
        user_info = userinfo_response.json()
        
        # User мэдээлэл задлах
        google_id = user_info.get('id')
        email = user_info.get('email')
        name = user_info.get('name')
        picture = user_info.get('picture')
        
        # Database дотор хэрэглэгч байгаа эсэхийг шалгах
        # 1. Google ID-аар хайх
        user = User.query.filter_by(oauth_provider='google', oauth_id=google_id).first()
        
        # 2. Email-аар хайх (өмнө н бүртгүүлсэн байж магадгүй)
        if not user and email:
            user = User.query.filter_by(email=email).first()
            if user:
                # Хуучин данст Google OAuth холбох
                user.oauth_provider = 'google'
                user.oauth_id = google_id
                user.avatar_url = picture
                db.session.commit()
                
                # Session үүсгэх
                session['phone_number'] = user.phone
                session['logged_in'] = True
                session['user_type'] = user.type
                session['oauth_provider'] = 'google'
                session.permanent = True
                session.pop('oauth_state', None)
                
                return redirect(url_for('dashboard'))
        
        # 3. Шинэ хэрэглэгч - setup page руу явуулах
        if not user:
            # Google мэдээллийг session-д хадгалах
            session['oauth_google_id'] = google_id
            session['oauth_name'] = name
            session['oauth_email'] = email
            session['oauth_picture'] = picture
            
            return redirect(url_for('oauth_setup'))
        
        # 4. Google-ээр аль хэдийн бүртгүүлсэн - шууд нэвтэрүүлэх
        session['phone_number'] = user.phone
        session['logged_in'] = True
        session['user_type'] = user.type
        session['oauth_provider'] = 'google'
        session.permanent = True
        session.pop('oauth_state', None)
        
        return redirect(url_for('dashboard'))
        
    except Exception as e:
        print(f"OAuth Error: {e}")
        return render_template('login.html', error=f'Google нэвтрэх алдаа: {str(e)}')


@app.route('/oauth/setup')
def oauth_setup():
    """OAuth setup page - утасны дугаар, нууц үг, төрөл сонгох"""
    if not session.get('oauth_google_id'):
        return redirect(url_for('login'))
    
    # Санал болго утасны дугаарууд үүсгэх
    import random
    suggested_phones = []
    for _ in range(5):
        # 8 оронтой санамсаргүй дугаар
        phone = ''.join([str(random.randint(0, 9)) for _ in range(8)])
        # Database-д байхгүй эсэхийг шалгах
        existing = User.query.filter_by(phone=phone).first()
        if not existing:
            suggested_phones.append(phone)
    
    return render_template(
        'oauth_setup.html',
        google_id=session.get('oauth_google_id'),
        name=session.get('oauth_name'),
        email=session.get('oauth_email'),
        picture=session.get('oauth_picture'),
        suggested_phones=suggested_phones
    )


@app.route('/oauth/complete-setup', methods=['POST'])
def oauth_complete_setup():
    """OAuth setup бөглөх"""
    if not session.get('oauth_google_id'):
        return redirect(url_for('login'))
    
    try:
        # Form data авах
        phone_suggest = request.form.get('phone_number')
        phone_custom = request.form.get('phone_custom')
        password = request.form.get('password')
        account_type = request.form.get('account_type', 'PREPAID')
        
        # Утасны дугаар тодорхойлох
        phone = phone_custom if phone_custom else phone_suggest
        
        if not phone or len(phone) != 8:
            return render_template(
                'oauth_setup.html',
                error='8 оронтой утасны дугаар оруулна уу',
                google_id=session.get('oauth_google_id'),
                name=session.get('oauth_name'),
                email=session.get('oauth_email'),
                picture=session.get('oauth_picture'),
                suggested_phones=[]
            )
        
        # Дугаар давхардсан эсэх шалгах
        existing_user = User.query.filter_by(phone=phone).first()
        if existing_user:
            return render_template(
                'oauth_setup.html',
                error=f'Утасны дугаар {phone} аль хэдийн бүртгэгдсэн байна',
                google_id=session.get('oauth_google_id'),
                name=session.get('oauth_name'),
                email=session.get('oauth_email'),
                picture=session.get('oauth_picture'),
                suggested_phones=[]
            )
        
        # Нууц үг шалгах
        if not password or len(password) < 6:
            return render_template(
                'oauth_setup.html',
                error='Нууц үг хамгийн багадаа 6 тэмдэгт байх ёстой',
                google_id=session.get('oauth_google_id'),
                name=session.get('oauth_name'),
                email=session.get('oauth_email'),
                picture=session.get('oauth_picture'),
                suggested_phones=[]
            )
        
        # Account ID үүсгэх
        user_count = User.query.count()
        account_id = f"AST-G{user_count + 1:05d}"
        
        # Шинэ хэрэглэгч үүсгэх
        user = User(
            phone=phone,
            name=session.get('oauth_name') or 'Google User',
            email=session.get('oauth_email'),
            account_id=account_id,
            type=account_type,
            password=bcrypt.generate_password_hash(password).decode('utf-8'),
            balance=0,
            credit_limit=50000 if account_type == 'POSTPAID' else 0,
            oauth_provider='google',
            oauth_id=session.get('oauth_google_id'),
            avatar_url=session.get('oauth_picture')
        )
        
        db.session.add(user)
        db.session.commit()
        
        # Welcome bonus олгох
        welcome_topup = TopupLog(
            phone=user.phone,
            amount=5000,
            source='Google OAuth Welcome Bonus'
        )
        db.session.add(welcome_topup)
        
        # Update user balance after welcome bonus
        user.balance = 5000
        
        db.session.commit()
        
        # ⭐ ASTERISK INTEGRATION: SIP Account үүсгэх
        app.logger.info(f"🔧 Asterisk SIP account үүсгэж байна: {user.phone}")
        sip_result = create_asterisk_sip_account(user)
        
        if sip_result['success']:
            app.logger.info(f"✅ SIP Account үүсгэгдлээ: {sip_result['sip_data']}")
            # SIP мэдээллийг session-д хадгалах (хэрэв хэрэгтэй бол)
            session['sip_created'] = True
        else:
            app.logger.warning(f"⚠️ SIP үүсгэх амжилтгүй: {sip_result['message']}")
            # Billing систем үргэлжлүүлнэ
        
        # OAuth session variables устгах
        session.pop('oauth_google_id', None)
        session.pop('oauth_name', None)
        session.pop('oauth_email', None)
        session.pop('oauth_picture', None)
        session.pop('oauth_state', None)
        
        # Login session үүсгэх
        session['phone_number'] = user.phone
        session['logged_in'] = True
        session['user_type'] = user.type
        session['oauth_provider'] = 'google'
        session.permanent = True
        
        return redirect(url_for('dashboard'))
        
    except Exception as e:
        print(f"Setup Error: {e}")
        return render_template(
            'oauth_setup.html',
            error=f'Алдаа гарлаа: {str(e)}',
            google_id=session.get('oauth_google_id'),
            name=session.get('oauth_name'),
            email=session.get('oauth_email'),
            picture=session.get('oauth_picture'),
            suggested_phones=[]
        )
        
# ============================================
# API Endpoints
# ============================================

@app.route('/api/user-info')
def api_user_info():
    """Хэрэглэгчийн мэдээлэл API"""
    if not session.get('logged_in'):
        return jsonify({'error': 'Not logged in'}), 401
    
    phone_number = session.get('phone_number')
    user = get_user_data(phone_number)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    return jsonify(user)


@app.route('/api/refresh-balance')
def api_refresh_balance():
    """Үлдэгдэл шинэчлэх"""
    if not session.get('logged_in'):
        return jsonify({'error': 'Not logged in'}), 401
    
    phone_number = session.get('phone_number')
    user = User.query.filter_by(phone=phone_number).first()
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    return jsonify({
        'balance': user.balance,
        'credit_limit': user.credit_limit,
        'account_type': user.type
    })


@app.route('/api/update-profile', methods=['POST'])
def api_update_profile():
    """Хэрэглэгчийн мэдээлэл шинэчлэх"""
    if not session.get('logged_in'):
        return jsonify({'error': 'Not logged in'}), 401
    
    phone_number = session.get('phone_number')
    user = User.query.filter_by(phone=phone_number).first()
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    try:
        data = request.get_json()
        
        # Name шинэчлэх
        if 'name' in data and data['name']:
            user.name = data['name']
        
        # Email шинэчлэх
        if 'email' in data and data['email']:
            user.email = data['email']
        
        # Avatar URL шинэчлэх
        if 'avatar_url' in data:
            user.avatar_url = data['avatar_url']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Мэдээлэл амжилттай шинэчлэгдлээ',
            'user': get_user_data(phone_number)
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/api/switch-plan', methods=['POST'])
def api_switch_plan():
    """Account төрө солих (PREPAID ↔ POSTPAID)"""
    if not session.get('logged_in'):
        return jsonify({'error': 'Not logged in'}), 401
    
    phone_number = session.get('phone_number')
    user = User.query.filter_by(phone=phone_number).first()
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    try:
        data = request.get_json()
        new_plan = data.get('plan')
        
        if new_plan not in ['PREPAID', 'POSTPAID']:
            return jsonify({'error': 'Invalid plan type'}), 400
        
        if user.type == new_plan:
            return jsonify({'error': 'Same plan type'}), 400
        
        # Plan солих
        old_plan = user.type
        user.type = new_plan
        
        # POSTPAID болвол credit limit өгөх
        if new_plan == 'POSTPAID':
            user.credit_limit = 50000  # Default 50,000₮
        else:
            user.credit_limit = 0
        
        # Session шинэчлэх
        session['user_type'] = new_plan
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'{old_plan} → {new_plan} амжилттай солигдлоо',
            'user': get_user_data(phone_number)
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# ============================================
# Change Password API
# ============================================

@app.route('/api/change-password', methods=['POST'])
def api_change_password():
    """Хэрэглэгч нууц үг солих"""
    if not session.get('logged_in'):
        return jsonify({'error': 'Not logged in'}), 401
    
    phone_number = session.get('phone_number')
    user = User.query.filter_by(phone=phone_number).first()
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    try:
        data = request.get_json()
        current_password = data.get('current_password')
        new_password = data.get('new_password')
        
        # Validate inputs
        if not current_password or not new_password:
            return jsonify({'error': 'Missing password fields'}), 400
        
        # Verify current password
        if not verify_password(user.password, current_password):
            return jsonify({'error': 'Одогийн нууц үг буруу байна'}), 400
        
        # Hash new password
        hashed_password = bcrypt.generate_password_hash(new_password).decode('utf-8')
        user.password = hashed_password
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Нууц үг амжилттай солгдлоо'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/api/admin-change-password', methods=['POST'])
def api_admin_change_password():
    """Админ нууц үг солих"""
    if not session.get('admin_logged_in'):
        return jsonify({'error': 'Not logged in as admin'}), 401
    
    admin_username = session.get('admin_username')
    admin = AuthUser.query.filter_by(username=admin_username).first()
    
    if not admin:
        return jsonify({'error': 'Admin user not found'}), 404
    
    try:
        data = request.get_json()
        current_password = data.get('current_password')
        new_password = data.get('new_password')
        
        # Validate inputs
        if not current_password or not new_password:
            return jsonify({'error': 'Missing password fields'}), 400
        
        # Verify current password
        if not verify_password(admin.password, current_password):
            return jsonify({'error': 'Одоогийн нууц үг буруу байна'}), 400
        
        # Hash new password
        hashed_password = bcrypt.generate_password_hash(new_password).decode('utf-8')
        admin.password = hashed_password
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Админ нууц үг амжилттай солигдлоо'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/api/admin-user-details/<phone>')
def api_admin_user_details(phone):
    """Админд зориулсан хэрэглэгчийн дэлгэрэнгүй мэдээлэл"""
    if not session.get('admin_logged_in'):
        return jsonify({'error': 'Not logged in as admin'}), 401
    
    try:
        # Хэрэглэгчийн үндсэн мэдээлэл
        user = User.query.filter_by(phone=phone).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Сүүлийн 30 хоногийн статистик
        thirty_days_ago = datetime.now() - timedelta(days=30)
        
        # Дуудлагын статистик
        calls_query = CallCDR.query.filter(
            CallCDR.src_id == phone,
            CallCDR.call_date >= thirty_days_ago
        )
        calls_count = calls_query.count()
        calls_cost = db.session.query(func.sum(CallCDR.call_charge)).filter(
            CallCDR.src_id == phone,
            CallCDR.call_date >= thirty_days_ago
        ).scalar() or 0
        
        # SMS статистик
        sms_query = SmsCDR.query.filter(
            SmsCDR.src_id == phone,
            SmsCDR.sms_date >= thirty_days_ago
        )
        sms_count = sms_query.count()
        sms_cost = db.session.query(func.sum(SmsCDR.sms_charge)).filter(
            SmsCDR.src_id == phone,
            SmsCDR.sms_date >= thirty_days_ago
        ).scalar() or 0
        
        # Цэнэглэлтийн статистик
        topups_query = TopupLog.query.filter(
            TopupLog.phone == phone,
            TopupLog.created_at >= thirty_days_ago
        )
        topups_count = topups_query.count()
        topups_sum = db.session.query(func.sum(TopupLog.amount)).filter(
            TopupLog.phone == phone,
            TopupLog.created_at >= thirty_days_ago
        ).scalar() or 0
        
        # Дуудлагын түүх (сүүлийн 50)
        calls = CallCDR.query.filter_by(src_id=phone).order_by(
            CallCDR.call_date.desc()
        ).limit(50).all()
        
        # SMS түүх (сүүлийн 50)
        sms_list = SmsCDR.query.filter_by(src_id=phone).order_by(
            SmsCDR.sms_date.desc()
        ).limit(50).all()
        
        # Цэнэглэлтийн түүх (сүүлийн 20)
        topups = TopupLog.query.filter_by(phone=phone).order_by(
            TopupLog.created_at.desc()
        ).limit(20).all()
        
        return jsonify({
            'user': {
                'id': user.id,
                'phone': user.phone,
                'name': user.name,
                'email': user.email,
                'account_id': user.account_id,
                'type': user.type,
                'balance': user.balance,
                'credit_limit': user.credit_limit,
                'voice_price': user.voice_price,
                'sms_price': user.sms_price,
                'oauth_provider': user.oauth_provider,
                'avatar_url': user.avatar_url,
                'created_at': user.created_at.strftime('%Y-%m-%d') if user.created_at else None
            },
            'stats': {
                'calls_count': calls_count,
                'calls_cost': calls_cost,
                'sms_count': sms_count,
                'sms_cost': sms_cost,
                'topups_count': topups_count,
                'topups_sum': topups_sum
            },
            'calls': [call.to_dict() for call in calls],
            'sms': [sms.to_dict() for sms in sms_list],
            'topups': [
                {
                    'id': topup.id,
                    'date': topup.created_at.strftime('%Y-%m-%d %H:%M') if topup.created_at else '',
                    'amount': topup.amount,
                    'source': topup.source
                } for topup in topups
            ]
        })
        
    except Exception as e:
        print(f"Error in api_admin_user_details: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/admin-update-user/<phone>', methods=['POST'])
def api_admin_update_user(phone):
    """Админ хэрэглэгчийн мэдээлэл засах"""
    if not session.get('admin_logged_in'):
        return jsonify({'error': 'Not logged in as admin'}), 401
    
    try:
        user = User.query.filter_by(phone=phone).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        
        # Update fields
        if 'name' in data and data['name']:
            user.name = data['name']
        
        if 'email' in data:
            user.email = data['email']
        
        if 'type' in data and data['type'] in ['PREPAID', 'POSTPAID']:
            user.type = data['type']
        
        if 'credit_limit' in data:
            user.credit_limit = int(data['credit_limit'])
        
        if 'voice_price' in data:
            user.voice_price = int(data['voice_price'])
        
        if 'sms_price' in data:
            user.sms_price = int(data['sms_price'])
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Хэрэглэгчийн мэдээлэл амжилттай шинэчлэгдлээ'
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"Error in api_admin_update_user: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/admin-topup/<phone>', methods=['POST'])
def api_admin_topup(phone):
    """Админ хэрэглэгчдэд цэнэглэлт олгох"""
    if not session.get('admin_logged_in'):
        return jsonify({'error': 'Not logged in as admin'}), 401
    
    try:
        user = User.query.filter_by(phone=phone).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        amount = int(data.get('amount', 0))
        note = data.get('note', 'Admin топап')
        
        if amount < 100:
            return jsonify({'error': 'Дүн хамгийн багадаа 100₮ байх ёстой'}), 400
        
        if amount > 1000000:
            return jsonify({'error': 'Дүн хэт их байна (максимум 1,000,000₮)'}), 400
        
        # Create topup log
        admin_username = session.get('admin_username')
        topup = TopupLog(
            phone=phone,
            amount=amount,
            source=f'Admin: {admin_username} - {note}'
        )
        
        db.session.add(topup)
        
        # Update user balance: current balance + new topup amount
        user.balance = user.balance + amount
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'{amount:,}₮ амжилттай цэнэглэгдлээ',
            'new_balance': user.balance
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"Error in api_admin_topup: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/admin-deduct/<phone>', methods=['POST'])
def api_admin_deduct(phone):
    """Админ хэрэглэгчийн үлдэгдэл хасах"""
    if not session.get('admin_logged_in'):
        return jsonify({'error': 'Not logged in as admin'}), 401
    
    try:
        user = User.query.filter_by(phone=phone).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        amount = int(data.get('amount', 0))
        note = data.get('note', 'Admin үлдэгдэл хасах')
        
        if amount < 100:
            return jsonify({'error': 'Дүн хамгийн багадаа 100₮ байх ёстой'}), 400
        
        if amount > 1000000:
            return jsonify({'error': 'Дүн хэт их байна (максимум 1,000,000₮)'}), 400
        
        # Check if user has enough balance
        if user.balance < amount:
            return jsonify({'error': f'Үлдэгдэл хүрэлцэхгүй байна (Одоогийн: {user.balance:,}₮)'}), 400
        
        # Create negative topup log (deduction record)
        admin_username = session.get('admin_username')
        deduction = TopupLog(
            phone=phone,
            amount=-amount,  # Negative amount for deduction
            source=f'Admin Deduct: {admin_username} - {note}'
        )
        
        db.session.add(deduction)
        
        # Update user balance: current balance - deduction amount
        user.balance = user.balance - amount
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'{amount:,}₮ амжилттай хасагдлаа',
            'new_balance': user.balance
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"Error in api_admin_deduct: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/admin/delete-user/<phone>', methods=['DELETE'])
def admin_delete_user(phone):
    """Админ хэрэглэгч устгах"""
    if not session.get('admin_logged_in'):
        return jsonify({'error': 'Not logged in as admin'}), 401
    
    try:
        user = User.query.filter_by(phone=phone).first()
        if not user:
            return jsonify({'error': 'Хэрэглэгч олдсонгүй'}), 404
        
        # Delete related records first (foreign key constraints)
        try:
            # Delete call logs (src_id буюу эх дугаар)
            CallCDR.query.filter_by(src_id=phone).delete()
            
            # Delete SMS logs (src_id буюу эх дугаар)
            SmsCDR.query.filter_by(src_id=phone).delete()
            
            # Delete topup logs
            TopupLog.query.filter_by(phone=phone).delete()
            
            # Delete user
            db.session.delete(user)
            db.session.commit()
            
            print(f"✅ Admin {session.get('admin_username')} deleted user: {phone}")
            
            return jsonify({
                'success': True,
                'message': f'Хэрэглэгч {phone} амжилттай устгагдлаа'
            })
            
        except Exception as delete_error:
            db.session.rollback()
            print(f"Error deleting user records: {delete_error}")
            return jsonify({'error': f'Холбогдох мэдээлэл устгахад алдаа гарлаа: {str(delete_error)}'}), 500
        
    except Exception as e:
        db.session.rollback()
        print(f"Error in admin_delete_user: {e}")
        return jsonify({'error': str(e)}), 500


# ============================================
# Topup Route (PREPAID хэрэглэгчдэд)
# ============================================

@app.route('/topup', methods=['POST'])
def topup():
    """Цэнэглэх"""
    if not session.get('logged_in'):
        return jsonify({'error': 'Not logged in'}), 401
    
    phone_number = session.get('phone_number')
    user = User.query.filter_by(phone=phone_number).first()
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    try:
        data = request.get_json()
        amount = float(data.get('amount', 0))
        
        if amount <= 0:
            return jsonify({'error': 'Invalid amount'}), 400
        
        # Topup log үүсгэх
        topup_log = TopupLog(
            phone=user.phone,
            amount=amount,
            source='Manual Topup'
        )
        
        db.session.add(topup_log)
        
        # Update user balance: current balance + new topup amount
        user.balance = user.balance + amount
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'{amount:,.0f}₮ амжилттай цэнэглэгдлээ',
            'balance': user.balance
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# ============================================
# Application Entry Point
# ============================================

if __name__ == '__main__':
    with app.app_context():
        # Database tables үүсгэх
        try:
            db.create_all()
            print("\n" + "="*70)
            print("✅ Database tables амжилттай үүсгэгдлээ!")
            print("="*70)
        except Exception as e:
            print("\n" + "="*70)
            print(f"⚠️  Database холболт амжилтгүй: {e}")
            print("="*70)
            print("📌 Шалгах:")
            print("   1. MySQL Server ажиллаж байгаа эсэх (XAMPP/WAMP)")
            print("   2. .env файл дахь DB_PASSWORD зөв эсэх")
            print("   3. billing_db database үүсгэсэн эсэх (phpMyAdmin)")
            print("="*70)
            print()
    
    # Flask сервер эхлүүлэх
    app.run(debug=True, host='0.0.0.0', port=5000)