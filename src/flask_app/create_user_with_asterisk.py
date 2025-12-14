#!/usr/bin/env python3
"""
Create User with Asterisk Integration
======================================
Шинэ хэрэглэгч үүсгэхэд Asterisk PBX дээр автоматаар SIP account үүсгэнэ.

Usage:
    python create_user_with_asterisk.py
"""

from app import app, db, bcrypt
from models import User
from asterisk_integration import AsteriskIntegration
import sys
from datetime import datetime


def create_user_with_asterisk(
    phone: str,
    name: str,
    password: str,
    account_type: str = 'PREPAID',
    email: str = None,
    voice_price: int = None,
    sms_price: int = None
):
    """
    Шинэ хэрэглэгч үүсгэж, Asterisk дээр SIP account нэмнэ
    
    Args:
        phone (str): Утасны дугаар (99001234)
        name (str): Нэр
        password (str): Нэвтрэх нууц үг
        account_type (str): 'PREPAID' эсвэл 'POSTPAID'
        email (str, optional): Email хаяг
        voice_price (int, optional): Дуудлагын үнэ (₮/мин)
        sms_price (int, optional): SMS үнэ (₮/SMS)
    
    Returns:
        dict: {'success': bool, 'message': str, 'user': User, 'sip': dict}
    """
    with app.app_context():
        try:
            # 1. Хэрэглэгч байгаа эсэхийг шалгах
            existing_user = User.query.filter_by(phone=phone).first()
            if existing_user:
                return {
                    'success': False,
                    'message': f'❌ Утасны дугаар {phone} аль хэдийн бүртгэгдсэн байна!'
                }
            
            # 2. Default values
            if account_type == 'PREPAID':
                voice_price = voice_price or 15  # 15₮/минут
                sms_price = sms_price or 10      # 10₮/SMS
                balance = 0
                credit_limit = 0
            else:  # POSTPAID
                voice_price = voice_price or 20  # 20₮/минут
                sms_price = sms_price or 15      # 15₮/SMS
                balance = 0
                credit_limit = 50000             # 50,000₮ credit
            
            # 3. Database-д хэрэглэгч үүсгэх
            hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
            
            new_user = User(
                phone=phone,
                name=name,
                email=email,
                type=account_type,
                password=hashed_password,
                voice_price=voice_price,
                sms_price=sms_price,
                balance=balance,
                credit_limit=credit_limit,
                created_at=datetime.utcnow()
            )
            
            db.session.add(new_user)
            db.session.flush()  # Get user ID without committing
            
            # 4. Asterisk дээр SIP account үүсгэх
            print(f"\n🔧 Asterisk дээр SIP account үүсгэж байна...")
            
            asterisk = AsteriskIntegration(mode='realtime', sip_type='legacy', db=db)
            sip_result = asterisk.create_sip_account(
                phone_number=phone,
                display_name=name,
                account_type=account_type
            )
            
            if not sip_result['success']:
                # Asterisk дээр үүсгэж чадаагүй бол rollback
                db.session.rollback()
                return {
                    'success': False,
                    'message': f"❌ Asterisk алдаа: {sip_result['message']}"
                }
            
            # 5. Database commit
            db.session.commit()
            
            # 6. Success
            print("\n" + "="*70)
            print("✅ ХЭРЭГЛЭГЧ АМЖИЛТТАЙ ҮҮСГЭГДЛЭЭ!")
            print("="*70)
            print(f"\n📱 Billing System:")
            print(f"   Утас:         {phone}")
            print(f"   Нэр:          {name}")
            print(f"   Email:        {email or 'Байхгүй'}")
            print(f"   Данс төрөл:   {account_type}")
            print(f"   Нууц үг:      {password}")
            print(f"   Балансын үлдэгдэл: {balance:,}₮")
            if account_type == 'POSTPAID':
                print(f"   Credit хязгаар: {credit_limit:,}₮")
            print(f"\n💰 Үнийн мэдээлэл:")
            print(f"   Дуудлага:     {voice_price}₮/минут")
            print(f"   SMS:          {sms_price}₮/мессеж")
            
            print(f"\n☎️  Asterisk SIP:")
            print(f"   SIP Username: {sip_result['sip_username']}")
            print(f"   SIP Password: {sip_result['sip_password']}")
            print(f"   SIP Domain:   {sip_result['sip_domain']}")
            print(f"   Extension:    {sip_result['extension']}")
            
            print(f"\n🌐 Login URL:")
            print(f"   http://localhost:5000/login")
            print("="*70 + "\n")
            
            return {
                'success': True,
                'message': 'Хэрэглэгч амжилттай үүсгэгдлээ',
                'user': new_user,
                'sip': sip_result
            }
            
        except Exception as e:
            db.session.rollback()
            print(f"\n❌ Алдаа гарлаа: {str(e)}\n")
            return {
                'success': False,
                'message': f'Алдаа: {str(e)}'
            }


def interactive_create_user():
    """Interactive CLI for creating users"""
    print("\n" + "="*70)
    print("📱 ASTERISK BILLING — ШИНЭ ХЭРЭГЛЭГЧ ҮҮСГЭХ")
    print("="*70 + "\n")
    
    # Phone
    phone = input("Утасны дугаар (жишээ: 99001234): ").strip()
    if not phone:
        print("❌ Утасны дугаар шаардлагатай!")
        return
    
    # Name
    name = input("Нэр (жишээ: Бат): ").strip()
    if not name:
        print("❌ Нэр шаардлагатай!")
        return
    
    # Password
    password = input("Нууц үг (default: password123): ").strip() or "password123"
    
    # Email (optional)
    email = input("Email (optional, Enter-ээр алгасах): ").strip() or None
    
    # Account Type
    print("\nДансны төрөл:")
    print("  1. PREPAID (Урьдчилсан төлбөрт)")
    print("  2. POSTPAID (Дараа төлбөрт)")
    account_choice = input("Сонголт (1/2, default: 1): ").strip() or "1"
    account_type = 'PREPAID' if account_choice == '1' else 'POSTPAID'
    
    # Voice Price (optional)
    default_voice = 15 if account_type == 'PREPAID' else 20
    voice_price_input = input(f"Дуудлагын үнэ (₮/мин, default: {default_voice}): ").strip()
    voice_price = int(voice_price_input) if voice_price_input else default_voice
    
    # SMS Price (optional)
    default_sms = 10 if account_type == 'PREPAID' else 15
    sms_price_input = input(f"SMS үнэ (₮/SMS, default: {default_sms}): ").strip()
    sms_price = int(sms_price_input) if sms_price_input else default_sms
    
    # Confirm
    print("\n" + "-"*70)
    print("Баталгаажуулалт:")
    print(f"  Утас:       {phone}")
    print(f"  Нэр:        {name}")
    print(f"  Email:      {email or 'Байхгүй'}")
    print(f"  Данс:       {account_type}")
    print(f"  Нууц үг:    {password}")
    print(f"  Дуудлага:   {voice_price}₮/мин")
    print(f"  SMS:        {sms_price}₮/SMS")
    print("-"*70)
    
    confirm = input("\nҮүсгэх үү? (y/n): ").strip().lower()
    if confirm != 'y':
        print("\n❌ Үйлдэл цуцлагдлаа.\n")
        return
    
    # Create user
    result = create_user_with_asterisk(
        phone=phone,
        name=name,
        password=password,
        account_type=account_type,
        email=email,
        voice_price=voice_price,
        sms_price=sms_price
    )
    
    if not result['success']:
        print(f"\n{result['message']}\n")
    
    return result


def bulk_create_users():
    """Bulk create users from list"""
    users_data = [
        {
            'phone': '99001111',
            'name': 'Батжаргал',
            'password': 'test123',
            'account_type': 'PREPAID',
            'email': 'bat@test.mn'
        },
        {
            'phone': '99002222',
            'name': 'Даваа',
            'password': 'test123',
            'account_type': 'POSTPAID',
            'email': 'davaa@test.mn'
        },
        {
            'phone': '99003333',
            'name': 'Сайнбаяр',
            'password': 'test123',
            'account_type': 'PREPAID'
        }
    ]
    
    print(f"\n📦 {len(users_data)} хэрэглэгч үүсгэж байна...\n")
    
    success_count = 0
    failed_count = 0
    
    for user_data in users_data:
        result = create_user_with_asterisk(**user_data)
        if result['success']:
            success_count += 1
        else:
            failed_count += 1
            print(f"❌ {user_data['phone']}: {result['message']}")
    
    print("\n" + "="*70)
    print(f"✅ Амжилттай: {success_count}")
    print(f"❌ Амжилтгүй: {failed_count}")
    print("="*70 + "\n")


if __name__ == '__main__':
    """
    Main entry point
    """
    if len(sys.argv) > 1 and sys.argv[1] == '--bulk':
        # Bulk mode
        bulk_create_users()
    else:
        # Interactive mode
        interactive_create_user()