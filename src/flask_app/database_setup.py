"""
Database Setup Script
MySQL database-ыг бэлтгэх, migration ажиллуулах
"""
import pymysql
import os
from getpass import getpass

# Database configuration
DB_HOST = 'localhost'
DB_PORT = 3306
DB_USER = 'root'
DB_PASSWORD = '1234'
DB_NAME = 'billing_db'


def run_sql_file(cursor, filename):
    """SQL файл ажиллуулах"""
    print(f"\n📄 {filename} ажиллуулж байна...")
    
    with open(filename, 'r', encoding='utf-8') as f:
        sql_commands = f.read()
    
    # Split by ; but ignore those in comments
    commands = []
    current = ''
    for line in sql_commands.split('\n'):
        # Skip comments
        if line.strip().startswith('--'):
            continue
        current += line + '\n'
        if ';' in line:
            commands.append(current)
            current = ''
    
    for command in commands:
        command = command.strip()
        if command and not command.startswith('--'):
            try:
                cursor.execute(command)
                print(f"  ✅ Амжилттай")
            except Exception as e:
                print(f"  ⚠️  {str(e)[:100]}")
    
    print(f"✅ {filename} дууслаа!")


def check_database_exists():
    """Database байгаа эсэхийг шалгах"""
    try:
        connection = pymysql.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD
        )
        cursor = connection.cursor()
        cursor.execute(f"SHOW DATABASES LIKE '{DB_NAME}'")
        result = cursor.fetchone()
        connection.close()
        return result is not None
    except Exception as e:
        print(f"❌ Алдаа: {e}")
        return False


def run_migrations():
    """Migration scripts ажиллуулах"""
    print("\n" + "="*50)
    print("🗄️  DATABASE MIGRATION")
    print("="*50)
    
    if not check_database_exists():
        print(f"\n❌ '{DB_NAME}' database олдсонгүй!")
        print(f"   phpMyAdmin дээр '{DB_NAME}' үүсгэнэ үү.")
        return False
    
    try:
        # Database холбох
        connection = pymysql.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            autocommit=True
        )
        cursor = connection.cursor()
        
        print(f"\n✅ '{DB_NAME}' database-д холбогдлоо!")
        
        # Migration файлууд
        migrations = [
            'migrations/001_alter_users_table.sql',
            'migrations/002_create_monthly_bills.sql',
            'migrations/add_oauth_fields.sql',  # Google OAuth 2.0 support
        ]
        
        for migration_file in migrations:
            if os.path.exists(migration_file):
                run_sql_file(cursor, migration_file)
            else:
                print(f"⚠️  {migration_file} олдсонгүй!")
        
        connection.close()
        
        print("\n" + "="*50)
        print("✅ БҮГД АМЖИЛТТАЙ!")
        print("="*50)
        return True
        
    except Exception as e:
        print(f"\n❌ Алдаа гарлаа: {e}")
        return False


def test_connection():
    """Database холболт шалгах"""
    print("\n🔍 Database холболт шалгаж байна...")
    print(f"   Host: {DB_HOST}:{DB_PORT}")
    print(f"   User: {DB_USER}")
    print(f"   Database: {DB_NAME}")
    
    try:
        connection = pymysql.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME
        )
        
        cursor = connection.cursor()
        
        # Tables шалгах
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        
        print(f"\n✅ Амжилттай холбогдлоо!")
        print(f"\n📋 Хүснэгтүүд ({len(tables)}):")
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
            count = cursor.fetchone()[0]
            print(f"   • {table[0]:<20} ({count} бичлэг)")
        
        connection.close()
        return True
        
    except Exception as e:
        print(f"\n❌ Холболт амжилтгүй: {e}")
        return False


def main():
    """Main function"""
    print("\n" + "="*60)
    print("🚀 ASTERISK BILLING - DATABASE SETUP")
    print("="*60)
    
    print("\n📌 Одоогийн тохиргоо:")
    print(f"   Host: {DB_HOST}:{DB_PORT}")
    print(f"   User: {DB_USER}")
    print(f"   Database: {DB_NAME}")
    
    choice = input("\n▶️  Үргэлжлүүлэх үү? (y/n): ").lower()
    
    if choice != 'y':
        print("❌ Цуцлагдлаа.")
        return
    
    # 1. Холболт шалгах
    print("\n" + "="*60)
    print("АЛХАМ 1: Холболт шалгах")
    print("="*60)
    if not test_connection():
        print("\n⚠️  Эхлээд database холболтоо шалгана уу!")
        return
    
    # 2. Migration ажиллуулах
    print("\n" + "="*60)
    print("АЛХАМ 2: Migration ажиллуулах")
    print("="*60)
    
    if run_migrations():
        # 3. Дахин шалгах
        print("\n" + "="*60)
        print("АЛХАМ 3: Эцсийн шалгалт")
        print("="*60)
        test_connection()
        
        print("\n" + "="*60)
        print("🎉 БҮГД БЭЛЭН БОЛЛОО!")
        print("="*60)
        print("\n📌 Дараагийн алхам:")
        print("   1. python seed_data.py  (Тест өгөгдөл оруулах)")
        print("   2. python app.py         (Flask сервер эхлүүлэх)")
        print("   3. http://localhost:5000 (Browser нээх)")


if __name__ == '__main__':
    main()