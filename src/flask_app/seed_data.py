"""
Seed Data Script
Тест өгөгдөл database-д оруулах
"""
import pymysql
from datetime import datetime, timedelta
import random

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': '1234',
    'database': 'billing_db',
    'charset': 'utf8mb4'
}


def hash_password_bcrypt(password):
    """
    Bcrypt password hash үүсгэх
    Жинхэнэ Flask-Bcrypt ашиглаж байхад энийг ашиглана
    """
    try:
        from flask_bcrypt import Bcrypt
        bcrypt = Bcrypt()
        return bcrypt.generate_password_hash(password).decode('utf-8')
    except:
        # Bcrypt ажиллахгүй бол plain text
        return password


def add_test_users(cursor):
    """Тест хэрэглэгчид нэмэх"""
    print("\n👥 Хэрэглэгчид нэмж байна...")
    
    # Одоо байгаа хэрэглэгчдийг шалгах
    cursor.execute("SELECT phone FROM users")
    existing = [row[0] for row in cursor.fetchall()]
    
    # Одоо байгаа хэрэглэгчдэд name, email, account_id нэмэх
    if '77112233' in existing:
        cursor.execute("""
            UPDATE users SET 
                name = 'Дорж',
                email = '77112233@asterisk.mn',
                account_id = 'AST-2024-0001'
            WHERE phone = '77112233'
        """)
        print("  ✅ 77112233 - Дорж (PREPAID) шинэчлэгдлээ")
    
    if '77110077' in existing:
        cursor.execute("""
            UPDATE users SET 
                name = 'Бат-Эрдэнэ',
                email = '77110077@asterisk.mn',
                account_id = 'AST-2024-0002'
            WHERE phone = '77110077'
        """)
        print("  ✅ 77110077 - Бат-Эрдэнэ (POSTPAID) шинэчлэгдлээ")


def add_call_cdr(cursor):
    """Дуудлагын бичлэг нэмэх"""
    print("\n📞 Дуудлагын түүх нэмж байна...")
    
    # 77112233 (PREPAID) хэрэглэгчийн дуудлага
    calls = [
        ('77112233', '99887766', 'ANSWERED', 245, 245, datetime.now() - timedelta(hours=2)),
        ('77112233', '88776655', 'ANSWERED', 567, 567, datetime.now() - timedelta(hours=5)),
        ('77112233', '77665544', 'MISSED', 0, 0, datetime.now() - timedelta(hours=8)),
        ('77112233', '99887766', 'ANSWERED', 123, 123, datetime.now() - timedelta(days=1, hours=3)),
        ('77112233', '88990011', 'FAILED', 0, 0, datetime.now() - timedelta(days=1, hours=6)),
        ('77112233', '77112200', 'ANSWERED', 789, 789, datetime.now() - timedelta(days=2)),
    ]
    
    # 77110077 (POSTPAID) хэрэглэгчийн дуудлага
    calls.extend([
        ('77110077', '99887766', 'ANSWERED', 320, 320, datetime.now() - timedelta(hours=1)),
        ('77110077', '88776655', 'ANSWERED', 445, 445, datetime.now() - timedelta(hours=4)),
        ('77110077', '77665544', 'ANSWERED', 178, 178, datetime.now() - timedelta(hours=7)),
        ('77110077', '99887766', 'MISSED', 0, 0, datetime.now() - timedelta(days=1, hours=2)),
        ('77110077', '88990011', 'ANSWERED', 634, 634, datetime.now() - timedelta(days=1, hours=5)),
        ('77110077', '77112200', 'ANSWERED', 256, 256, datetime.now() - timedelta(days=2, hours=3)),
    ])
    
    for src, dst, status, sec, charge, date in calls:
        try:
            cursor.execute("""
                INSERT INTO call_cdr (src_id, dst_id, status, called_sec, call_charge, call_date)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (src, dst, status, sec, charge, date))
        except:
            pass
    
    print(f"  ✅ {len(calls)} дуудлага нэмэгдлээ")


def add_sms_cdr(cursor):
    """SMS бичлэг нэмэх"""
    print("\n💬 SMS түүх нэмж байна...")
    
    sms_list = [
        ('77112233', '99887766', 20, datetime.now() - timedelta(hours=1)),
        ('77112233', '88776655', 20, datetime.now() - timedelta(hours=3)),
        ('77112233', '77665544', 20, datetime.now() - timedelta(hours=6)),
        ('77112233', '99887766', 20, datetime.now() - timedelta(days=1)),
        ('77112233', '88990011', 0, datetime.now() - timedelta(days=2)),
        
        ('77110077', '99887766', 20, datetime.now() - timedelta(minutes=30)),
        ('77110077', '88776655', 20, datetime.now() - timedelta(hours=2)),
        ('77110077', '77665544', 20, datetime.now() - timedelta(hours=5)),
        ('77110077', '99887766', 20, datetime.now() - timedelta(days=1, hours=1)),
    ]
    
    for src, dst, charge, date in sms_list:
        try:
            cursor.execute("""
                INSERT INTO sms_cdr (src_id, dst_id, sms_charge, sms_date)
                VALUES (%s, %s, %s, %s)
            """, (src, dst, charge, date))
        except:
            pass
    
    print(f"  ✅ {len(sms_list)} SMS нэмэгдлээ")


def add_topup_logs(cursor):
    """Цэнэглэлтийн түүх нэмэх"""
    print("\n💰 Цэнэглэлт нэмж байна...")
    
    topups = [
        ('77112233', 50000, 'Card', datetime.now() - timedelta(days=5)),
        ('77112233', 30000, 'ADMIN', datetime.now() - timedelta(days=10)),
        ('77112233', 20000, 'Card', datetime.now() - timedelta(days=20)),
        
        ('77110077', 40000, 'manual', datetime.now() - timedelta(days=7)),
        ('77110077', 25000, 'Card', datetime.now() - timedelta(days=15)),
    ]
    
    for phone, amount, source, date in topups:
        try:
            cursor.execute("""
                INSERT INTO topup_logs (phone, amount, source, created_at)
                VALUES (%s, %s, %s, %s)
            """, (phone, amount, source, date))
        except:
            pass
    
    print(f"  ✅ {len(topups)} цэнэглэлт нэмэгдлээ")


def update_balances(cursor):
    """Үлдэгдэл шинэчлэх (тооцоолж)"""
    print("\n💵 Үлдэгдэл тооцоолж байна...")
    
    # PREPAID: Цэнэглэсэн - Зарцуулсан
    cursor.execute("""
        UPDATE users u SET balance = (
            SELECT COALESCE(SUM(amount), 0) 
            FROM topup_logs 
            WHERE phone = u.phone
        ) - (
            SELECT COALESCE(SUM(call_charge), 0) 
            FROM call_cdr 
            WHERE src_id = u.phone
        ) - (
            SELECT COALESCE(SUM(sms_charge), 0) 
            FROM sms_cdr 
            WHERE src_id = u.phone
        )
        WHERE type = 'PREPAID'
    """)
    
    # POSTPAID: Credit limit - Одоогийн сарын зарцуулалт
    cursor.execute("""
        UPDATE users u SET balance = u.credit_limit - (
            SELECT COALESCE(SUM(call_charge), 0) 
            FROM call_cdr 
            WHERE src_id = u.phone 
            AND MONTH(call_date) = MONTH(NOW())
            AND YEAR(call_date) = YEAR(NOW())
        ) - (
            SELECT COALESCE(SUM(sms_charge), 0) 
            FROM sms_cdr 
            WHERE src_id = u.phone
            AND MONTH(sms_date) = MONTH(NOW())
            AND YEAR(sms_date) = YEAR(NOW())
        )
        WHERE type = 'POSTPAID'
    """)
    
    print("  ✅ Үлдэгдэл шинэчлэгдлээ")


def show_summary(cursor):
    """Хураангуй харуулах"""
    print("\n" + "="*60)
    print("📊 ХУРААНГУЙ")
    print("="*60)
    
    # Хэрэглэгчид
    cursor.execute("SELECT phone, name, type, balance FROM users ORDER BY id")
    users = cursor.fetchall()
    print(f"\n👥 Хэрэглэгчид ({len(users)}):")
    for phone, name, acc_type, balance in users:
        print(f"   • {phone:<12} {name:<15} {acc_type:<10} {balance:>10}₮")
    
    # Дуудлага
    cursor.execute("SELECT COUNT(*), SUM(call_charge) FROM call_cdr")
    call_count, call_total = cursor.fetchone()
    print(f"\n📞 Дуудлага: {call_count} бичлэг, нийт {call_total or 0}₮")
    
    # SMS
    cursor.execute("SELECT COUNT(*), SUM(sms_charge) FROM sms_cdr")
    sms_count, sms_total = cursor.fetchone()
    print(f"💬 SMS: {sms_count} бичлэг, нийт {sms_total or 0}₮")
    
    # Цэнэглэлт
    cursor.execute("SELECT COUNT(*), SUM(amount) FROM topup_logs")
    topup_count, topup_total = cursor.fetchone()
    print(f"💰 Цэнэглэлт: {topup_count} бичлэг, нийт {topup_total or 0}₮")
    
    # Төлбөр
    cursor.execute("SELECT COUNT(*) FROM monthly_bills")
    bill_count = cursor.fetchone()[0]
    print(f"📋 Төлбөрийн түүх: {bill_count} бичлэг")


def main():
    """Main function"""
    print("\n" + "="*60)
    print("🌱 SEED DATA - Тест өгөгдөл нэмэх")
    print("="*60)
    
    choice = input("\n⚠️  Тест өгөгдөл нэмэх үү? (y/n): ").lower()
    
    if choice != 'y':
        print("❌ Цуцлагдлаа.")
        return
    
    try:
        # Database холбох
        connection = pymysql.connect(**DB_CONFIG)
        cursor = connection.cursor()
        
        print(f"\n✅ '{DB_CONFIG['database']}' database-д холбогдлоо!")
        
        # Өгөгдөл нэмэх
        add_test_users(cursor)
        add_call_cdr(cursor)
        add_sms_cdr(cursor)
        add_topup_logs(cursor)
        update_balances(cursor)
        
        # Commit
        connection.commit()
        
        # Хураангуй
        show_summary(cursor)
        
        connection.close()
        
        print("\n" + "="*60)
        print("✅ АМЖИЛТТАЙ ДУУСЛАА!")
        print("="*60)
        print("\n📌 Дараагийн алхам:")
        print("   python app.py")
        print("   http://localhost:5000")
        print("\n🔐 Нэвтрэх:")
        print("   PREPAID:  77112233 / 77112233")
        print("   POSTPAID: 77110077 / 77110077")
        
    except Exception as e:
        print(f"\n❌ Алдаа: {e}")


if __name__ == '__main__':
    main()
