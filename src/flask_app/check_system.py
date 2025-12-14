"""
System Check Script
Системийн бэлэн байдлыг шалгах
"""
import sys
import os

def print_header(text):
    """Header хэвлэх"""
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60)


def check_python():
    """Python хувилбар шалгах"""
    print("\n🐍 Python хувилбар:")
    version = sys.version_info
    print(f"   {version.major}.{version.minor}.{version.micro}")
    
    if version.major >= 3 and version.minor >= 7:
        print("   ✅ Python 3.7+ байна")
        return True
    else:
        print("   ❌ Python 3.7+ шаардлагатай!")
        return False


def check_packages():
    """Python packages шалгах"""
    print("\n📦 Python Packages:")
    
    required = [
        'flask',
        'flask_sqlalchemy',
        'pymysql',
        'flask_bcrypt',
    ]
    
    all_ok = True
    for package in required:
        try:
            __import__(package)
            print(f"   ✅ {package}")
        except ImportError:
            print(f"   ❌ {package} - Суулгаагүй байна")
            all_ok = False
    
    if not all_ok:
        print("\n   💡 Суулгах команд:")
        print("      pip install -r requirements.txt")
    
    return all_ok


def check_files():
    """Файлууд байгаа эсэхийг шалгах"""
    print("\n📁 Файлууд:")
    
    required_files = [
        'app.py',
        'config.py',
        'models.py',
        'requirements.txt',
        'database_setup.py',
        'seed_data.py',
        'templates/base.html',
        'templates/landing.html',
        'templates/login.html',
        'templates/dashboard.html',
        'static/js/translations.js',
        'static/js/snowfall.js',
        'static/js/dashboard.js',
        'migrations/001_alter_users_table.sql',
        'migrations/002_create_monthly_bills.sql',
    ]
    
    all_ok = True
    for filepath in required_files:
        if os.path.exists(filepath):
            print(f"   ✅ {filepath}")
        else:
            print(f"   ❌ {filepath} - Олдсонгүй")
            all_ok = False
    
    return all_ok


def check_mysql():
    """MySQL холболт шалгах"""
    print("\n🗄️  MySQL Database:")
    
    try:
        import pymysql
        
        connection = pymysql.connect(
            host='localhost',
            port=3306,
            user='root',
            password='1234',
            database='billing_db'
        )
        
        cursor = connection.cursor()
        
        # Tables шалгах
        cursor.execute("SHOW TABLES")
        tables = [table[0] for table in cursor.fetchall()]
        
        print(f"   ✅ billing_db холбогдлоо")
        print(f"\n   📋 Хүснэгтүүд ({len(tables)}):")
        
        expected_tables = ['users', 'call_cdr', 'sms_cdr', 'topup_logs', 'monthly_bills']
        
        for table in expected_tables:
            if table in tables:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                count = cursor.fetchone()[0]
                print(f"      ✅ {table:<20} ({count} бичлэг)")
            else:
                print(f"      ❌ {table:<20} (Байхгүй)")
        
        connection.close()
        return True
        
    except ImportError:
        print("   ❌ pymysql суулгаагүй байна")
        print("      pip install PyMySQL")
        return False
    except Exception as e:
        print(f"   ❌ Холболт амжилтгүй: {e}")
        print("\n   💡 Шалгах зүйлс:")
        print("      1. XAMPP/WAMP MySQL эхэлсэн эсэх")
        print("      2. billing_db database үүссэн эсэх")
        print("      3. Password зөв эсэх (config.py)")
        return False


def check_migrations():
    """Migration хийгдсэн эсэхийг шалгах"""
    print("\n🔄 Database Migration:")
    
    try:
        import pymysql
        
        connection = pymysql.connect(
            host='localhost',
            port=3306,
            user='root',
            password='1234',
            database='billing_db'
        )
        
        cursor = connection.cursor()
        
        # users хүснэгтийн баганууд шалгах
        cursor.execute("DESCRIBE users")
        columns = [col[0] for col in cursor.fetchall()]
        
        required_columns = ['name', 'email', 'account_id']
        missing = [col for col in required_columns if col not in columns]
        
        if missing:
            print(f"   ⚠️  users хүснэгтэд {', '.join(missing)} дутуу байна")
            print("      python database_setup.py ажиллуулна уу")
            connection.close()
            return False
        else:
            print("   ✅ users хүснэгт засварлагдсан")
        
        # monthly_bills шалгах
        cursor.execute("SHOW TABLES LIKE 'monthly_bills'")
        if cursor.fetchone():
            print("   ✅ monthly_bills хүснэгт үүссэн")
        else:
            print("   ⚠️  monthly_bills хүснэгт байхгүй байна")
            print("      python database_setup.py ажиллуулна уу")
            connection.close()
            return False
        
        connection.close()
        return True
        
    except Exception as e:
        print(f"   ❌ Шалгах боломжгүй: {e}")
        return False


def show_summary(results):
    """Хураангуй харуулах"""
    print_header("ХУРААНГУЙ")
    
    all_ok = all(results.values())
    
    for check, status in results.items():
        icon = "✅" if status else "❌"
        print(f"{icon} {check}")
    
    print("\n" + "="*60)
    
    if all_ok:
        print("🎉 БҮХ ЗҮЙЛ БЭЛЭН БАЙНА!")
        print("="*60)
        print("\n▶️  Сервер эхлүүлэх:")
        print("   python app.py")
        print("\n🌐 Browser нээх:")
        print("   http://localhost:5000")
        print("\n🔐 Нэвтрэх:")
        print("   PREPAID:  77112233 / 77112233")
        print("   POSTPAID: 77110077 / 77110077")
    else:
        print("⚠️  ДУТУУ ЗҮЙЛС БАЙНА")
        print("="*60)
        print("\n📚 Заавар:")
        print("   1. QUICK_START.md")
        print("   2. DATABASE_GUIDE.md")
        print("   3. INSTALLATION_GUIDE_MN.md")


def main():
    """Main function"""
    print_header("🔍 ASTERISK BILLING - СИСТЕМИЙН ШАЛГАЛТ")
    
    results = {
        'Python 3.7+': check_python(),
        'Python Packages': check_packages(),
        'Файлууд': check_files(),
        'MySQL Холболт': check_mysql(),
        'Database Migration': check_migrations(),
    }
    
    show_summary(results)


if __name__ == '__main__':
    main()
