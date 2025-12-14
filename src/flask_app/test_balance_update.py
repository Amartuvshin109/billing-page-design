"""
Balance Update Test Script
Дуудлага нэмээд balance өөрчлөгдөхийг шалгах
"""
import pymysql
from datetime import datetime

DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': '1234',
    'database': 'billing_db',
    'charset': 'utf8mb4'
}


def get_user_balance(cursor, phone):
    """Хэрэглэгчийн үлдэгдэл авах"""
    cursor.execute("SELECT name, type, balance FROM users WHERE phone = %s", (phone,))
    result = cursor.fetchone()
    if result:
        return {
            'name': result[0],
            'type': result[1],
            'balance': result[2]
        }
    return None


def add_test_call(cursor, phone, duration=60, charge=60):
    """Тест дуудлага нэмэх"""
    cursor.execute("""
        INSERT INTO call_cdr (src_id, dst_id, status, called_sec, call_charge, call_date)
        VALUES (%s, '99887766', 'ANSWERED', %s, %s, NOW())
    """, (phone, duration, charge))
    return cursor.lastrowid


def add_test_sms(cursor, phone, charge=20):
    """Тест SMS нэмэх"""
    cursor.execute("""
        INSERT INTO sms_cdr (src_id, dst_id, sms_charge, sms_date)
        VALUES (%s, '99887766', %s, NOW())
    """, (phone, charge))
    return cursor.lastrowid


def add_test_topup(cursor, phone, amount=10000):
    """Тест цэнэглэлт нэмэх"""
    cursor.execute("""
        INSERT INTO topup_logs (phone, amount, source, created_at)
        VALUES (%s, %s, 'TEST', NOW())
    """, (phone, amount))
    return cursor.lastrowid


def calculate_real_balance(cursor, phone, user_type):
    """Real-time balance тооцоолох"""
    if user_type == 'PREPAID':
        # Нийт цэнэглэлт
        cursor.execute("SELECT COALESCE(SUM(amount), 0) FROM topup_logs WHERE phone = %s", (phone,))
        topup = cursor.fetchone()[0]
        
        # Нийт дуудлага
        cursor.execute("SELECT COALESCE(SUM(call_charge), 0) FROM call_cdr WHERE src_id = %s", (phone,))
        calls = cursor.fetchone()[0]
        
        # Нийт SMS
        cursor.execute("SELECT COALESCE(SUM(sms_charge), 0) FROM sms_cdr WHERE src_id = %s", (phone,))
        sms = cursor.fetchone()[0]
        
        return topup - calls - sms
    
    else:  # POSTPAID
        # Credit limit
        cursor.execute("SELECT credit_limit FROM users WHERE phone = %s", (phone,))
        credit = cursor.fetchone()[0]
        
        # Одоогийн сарын зарцуулалт
        cursor.execute("""
            SELECT COALESCE(SUM(call_charge), 0) 
            FROM call_cdr 
            WHERE src_id = %s 
            AND MONTH(call_date) = MONTH(NOW())
            AND YEAR(call_date) = YEAR(NOW())
        """, (phone,))
        calls = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT COALESCE(SUM(sms_charge), 0)
            FROM sms_cdr
            WHERE src_id = %s
            AND MONTH(sms_date) = MONTH(NOW())
            AND YEAR(sms_date) = YEAR(NOW())
        """, (phone,))
        sms = cursor.fetchone()[0]
        
        return credit - calls - sms


def main():
    """Main test function"""
    print("\n" + "="*60)
    print("🧪 BALANCE UPDATE TEST")
    print("="*60)
    
    try:
        connection = pymysql.connect(**DB_CONFIG)
        cursor = connection.cursor()
        
        # Test хэрэглэгч сонгох
        print("\n📱 Аль дансаар туршиж үзэх вэ?")
        print("   1. 77112233 (PREPAID)")
        print("   2. 77110077 (POSTPAID)")
        
        choice = input("\n▶️  Сонгох (1/2): ").strip()
        
        if choice == '1':
            phone = '77112233'
        elif choice == '2':
            phone = '77110077'
        else:
            print("❌ Буруу сонголт!")
            return
        
        # Эхлэх үлдэгдэл
        print(f"\n" + "="*60)
        print(f"📊 ЭХЛЭХ БАЙДАЛ - {phone}")
        print("="*60)
        
        user = get_user_balance(cursor, phone)
        if not user:
            print(f"❌ {phone} олдсонгүй!")
            return
        
        print(f"   Нэр: {user['name']}")
        print(f"   Төрөл: {user['type']}")
        print(f"   Database balance: {user['balance']:,}₮")
        
        real_balance = calculate_real_balance(cursor, phone, user['type'])
        print(f"   Real-time balance: {real_balance:,}₮")
        
        # Action сонгох
        print(f"\n" + "="*60)
        print("🎯 Юу туршиж үзэх вэ?")
        print("="*60)
        print("   1. Дуудлага нэмэх (60 секунд, 60₮)")
        print("   2. SMS нэмэх (20₮)")
        print("   3. Цэнэглэлт нэмэх (10,000₮)")
        
        action = input("\n▶️  Сонгох (1/2/3): ").strip()
        
        if action == '1':
            print("\n📞 Дуудлага нэмж байна...")
            call_id = add_test_call(cursor, phone)
            connection.commit()
            print(f"   ✅ Call ID {call_id} нэмэгдлээ!")
            
        elif action == '2':
            print("\n💬 SMS нэмж байна...")
            sms_id = add_test_sms(cursor, phone)
            connection.commit()
            print(f"   ✅ SMS ID {sms_id} нэмэгдлээ!")
            
        elif action == '3':
            if user['type'] != 'PREPAID':
                print("   ⚠️  POSTPAID дансанд цэнэглэлт хийх боломжгүй!")
                return
            print("\n💰 Цэнэглэлт нэмж байна...")
            topup_id = add_test_topup(cursor, phone)
            connection.commit()
            print(f"   ✅ Topup ID {topup_id} нэмэгдлээ!")
        else:
            print("❌ Буруу сонголт!")
            return
        
        # Дараах үлдэгдэл
        print(f"\n" + "="*60)
        print(f"📊 ДАРААХ БАЙДАЛ - {phone}")
        print("="*60)
        
        user_after = get_user_balance(cursor, phone)
        print(f"   Database balance: {user_after['balance']:,}₮")
        
        real_balance_after = calculate_real_balance(cursor, phone, user['type'])
        print(f"   Real-time balance: {real_balance_after:,}₮")
        
        # Харьцуулалт
        print(f"\n" + "="*60)
        print("📈 ӨӨРЧЛӨЛТ")
        print("="*60)
        
        db_change = user_after['balance'] - user['balance']
        real_change = real_balance_after - real_balance
        
        print(f"   Database өөрчлөлт: {db_change:+,}₮")
        print(f"   Real-time өөрчлөлт: {real_change:+,}₮")
        
        # Trigger шалгах
        print(f"\n" + "="*60)
        print("🔍 TRIGGER STATUS")
        print("="*60)
        
        cursor.execute("SHOW TRIGGERS WHERE `Trigger` LIKE 'after_%'")
        triggers = cursor.fetchall()
        
        if triggers:
            print(f"   ✅ {len(triggers)} triggers байна:")
            for trigger in triggers:
                print(f"      • {trigger[0]}")
            print("\n   ✅ Triggers ажиллаж байгаа бол Database balance автоматаар өөрчлөгдөх ёстой!")
        else:
            print("   ⚠️  Triggers үүсээгүй байна!")
            print("      python database_setup.py ажиллуулаад 003_create_balance_triggers.sql ажиллуулна уу")
        
        # Flask дээр шалгах заавар
        print(f"\n" + "="*60)
        print("🌐 FLASK ДЭР ШАЛГАХ")
        print("="*60)
        print(f"   1. python app.py ажиллуулах")
        print(f"   2. http://localhost:5000 нээх")
        print(f"   3. {phone} / {phone} оруулж нэвтрэх")
        print(f"   4. Dashboard дээр үлдэгдэл шалгах")
        print(f"   5. Browser refresh хийж үлдэгдэл шинэчлэгдсэн эсэхийг харах")
        
        connection.close()
        
        print("\n" + "="*60)
        print("✅ ТЕСТ АМЖИЛТТАЙ ДУУСЛАА!")
        print("="*60)
        
    except Exception as e:
        print(f"\n❌ Алдаа: {e}")


if __name__ == '__main__':
    main()
