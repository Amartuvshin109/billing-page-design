"""
Create Admin User Script
Админ хэрэглэгч үүсгэх script
"""
from app import app, db, bcrypt
from models import AuthUser

def create_admin():
    """Админ хэрэглэгч үүсгэх"""
    with app.app_context():
        try:
            # Админ байгаа эсэхийг шалгах
            existing_admin = AuthUser.query.filter_by(username='admin').first()
            
            if existing_admin:
                print("\n" + "="*70)
                print("⚠️  Админ хэрэглэгч 'admin' аль хэдийн байна!")
                print("="*70)
                print(f"Username: {existing_admin.username}")
                print(f"Created: {existing_admin.created_at}")
                print("="*70)
                
                # Нууц үг шинэчлэх эсэх
                choice = input("\nНууц үгийг 'admin123' болгож шинэчлэх үү? (y/n): ")
                if choice.lower() == 'y':
                    existing_admin.password = bcrypt.generate_password_hash('admin123').decode('utf-8')
                    db.session.commit()
                    print("\n✅ Нууц үг амжилттай шинэчлэгдлээ!")
                    print(f"   Username: admin")
                    print(f"   Password: admin123")
                else:
                    print("\n❌ Үйлдэл цуцлагдлаа.")
                return
            
            # Шинэ админ үүсгэх
            admin = AuthUser(
                username='admin',
                password=bcrypt.generate_password_hash('admin123').decode('utf-8')
            )
            
            db.session.add(admin)
            db.session.commit()
            
            print("\n" + "="*70)
            print("✅ Админ хэрэглэгч амжилттай үүсгэгдлээ!")
            print("="*70)
            print(f"Username: admin")
            print(f"Password: admin123")
            print(f"\n🌐 Admin Login: http://localhost:5000/admin-login")
            print("="*70)
            print("\n⚠️  АНХААР: Нууц үгээ солиорой!\n")
            
        except Exception as e:
            print(f"\n❌ Алдаа гарлаа: {e}\n")
            db.session.rollback()

if __name__ == '__main__':
    create_admin()
