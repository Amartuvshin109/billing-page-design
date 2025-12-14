"""
Password Hash Шалгагч
Database дотор password hash хийгдсэн эсэхийг шалгана
"""
import pymysql

DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': '1234',
    'database': 'billing_db',
    'charset': 'utf8mb4'
}


def check_passwords():
    """Database дотор password hash шалгах"""
    try:
        connection = pymysql.connect(**DB_CONFIG)
        cursor = connection.cursor()
        
        print("\n" + "="*70)
        print("🔐 PASSWORD HASH ШАЛГАХ")
        print("="*70)
        
        cursor.execute("SELECT phone, password FROM users LIMIT 5")
        users = cursor.fetchall()
        
        print(f"\n📊 Нийт {len(users)} хэрэглэгч:")
        print("-"*70)
        
        bcrypt_count = 0
        plain_count = 0
        
        for phone, password in users:
            is_bcrypt = password.startswith('$2b$') or password.startswith('$2a$') or password.startswith('$2y$')
            
            if is_bcrypt:
                bcrypt_count += 1
                status = "✅ BCRYPT HASH"
                color = "\033[92m"  # Green
            else:
                plain_count += 1
                status = "⚠️  PLAIN TEXT"
                color = "\033[93m"  # Yellow
            
            reset = "\033[0m"
            print(f"{color}{phone:15} | {password[:50]:50} | {status}{reset}")
        
        print("-"*70)
        print(f"\n📈 Статистик:")
        print(f"   ✅ Bcrypt Hash: {bcrypt_count}")
        print(f"   ⚠️  Plain Text:  {plain_count}")
        
        if plain_count > 0:
            print(f"\n⚠️  АНХААРУУЛГА:")
            print(f"   {plain_count} хэрэглэгчийн нууц үг hash хийгдээгүй байна!")
            print(f"   python seed_data.py ажиллуулж hash хий!")
        else:
            print(f"\n🎉 Бүх нууц үг bcrypt hash хийгдсэн байна!")
        
        connection.close()
        print("="*70 + "\n")
        
    except Exception as e:
        print(f"\n❌ Алдаа: {e}\n")


if __name__ == '__main__':
    check_passwords()
