"""
CDR Processor - Call Detail Record Processing
Дуудлага болон SMS-ийн төлбөр тооцоолж, данснаас хасах

Version: 2.1.0
Features:
- PREPAID: balance-аас хасна
- POSTPAID: credit_limit-ээс хасна
- Low balance/credit notifications
- Asterisk Integration APIs
"""
from datetime import datetime
from models import db, User, CallCDR, SmsCDR
from notifications import notify_low_balance


# ============================================
# Call CDR Processing
# ============================================

def process_call_cdr(src_phone, dst_phone, duration_seconds, status='ANSWERED'):
    """
    Дуудлагын CDR бүртгэж, төлбөр тооцоолох
    
    Args:
        src_phone: Дуудсан дугаар
        dst_phone: Хүлээн авсан дугаар
        duration_seconds: Дуудлагын хугацаа (секунд)
        status: Дуудлагын статус (ANSWERED, BUSY, NO_ANSWER, FAILED)
    
    Returns:
        dict: {'success': bool, 'charge': int, 'remaining_balance': int, 'error': str}
    """
    try:
        # Find user
        user = User.query.filter_by(phone=src_phone).first()
        
        if not user:
            return {
                'success': False,
                'error': f'User not found: {src_phone}'
            }
        
        # Calculate charge (only for ANSWERED calls)
        charge = 0
        if status == 'ANSWERED' and duration_seconds > 0:
            # Round up to nearest minute
            duration_minutes = (duration_seconds + 59) // 60  # Ceiling division
            charge = duration_minutes * user.voice_price
        
        # Create CDR record
        cdr = CallCDR(
            src_id=src_phone,
            dst_id=dst_phone,
            status=status,
            called_sec=duration_seconds,
            call_charge=charge,
            call_date=datetime.now()
        )
        db.session.add(cdr)
        
        # Deduct from balance/credit_limit
        remaining_balance = 0
        
        if charge > 0:
            if user.type == 'PREPAID':
                # PREPAID: Deduct from balance
                if user.balance < charge:
                    db.session.rollback()
                    return {
                        'success': False,
                        'error': 'Insufficient balance',
                        'charge': charge,
                        'balance': user.balance
                    }
                
                user.balance -= charge
                remaining_balance = user.balance
                
                # Low balance notification
                if user.balance < 5000:  # 5000₮ threshold
                    notify_low_balance(user.phone, user.balance)
            
            else:  # POSTPAID
                # POSTPAID: Deduct from credit_limit
                if user.credit_limit < charge:
                    db.session.rollback()
                    return {
                        'success': False,
                        'error': 'Credit limit exceeded',
                        'charge': charge,
                        'credit_limit': user.credit_limit
                    }
                
                user.credit_limit -= charge
                remaining_balance = user.credit_limit
                
                # Low credit notification
                if user.credit_limit < 10000:  # 10000₮ threshold
                    notify_low_balance(user.phone, user.credit_limit)
        
        # Commit to database
        db.session.commit()
        
        print(f"✅ Call CDR processed: {src_phone} → {dst_phone} | {duration_seconds}s | {charge}₮ | Remaining: {remaining_balance}₮")
        
        return {
            'success': True,
            'charge': charge,
            'duration_seconds': duration_seconds,
            'remaining_balance': remaining_balance,
            'account_type': user.type,
            'cdr_id': cdr.id
        }
    
    except Exception as e:
        db.session.rollback()
        print(f"❌ Call CDR processing error: {e}")
        return {
            'success': False,
            'error': str(e)
        }


# ============================================
# SMS CDR Processing
# ============================================

def process_sms_cdr(src_phone, dst_phone):
    """
    SMS CDR бүртгэж, төлбөр тооцоолох
    
    Args:
        src_phone: Илгээсэн дугаар
        dst_phone: Хүлээн авсан дугаар
    
    Returns:
        dict: {'success': bool, 'charge': int, 'remaining_balance': int, 'error': str}
    """
    try:
        # Find user
        user = User.query.filter_by(phone=src_phone).first()
        
        if not user:
            return {
                'success': False,
                'error': f'User not found: {src_phone}'
            }
        
        # SMS charge
        charge = user.sms_price  # Default: 20₮
        
        # Create SMS CDR record
        sms_cdr = SmsCDR(
            src_id=src_phone,
            dst_id=dst_phone,
            sms_charge=charge,
            sms_date=datetime.now()
        )
        db.session.add(sms_cdr)
        
        # Deduct from balance/credit_limit
        remaining_balance = 0
        
        if user.type == 'PREPAID':
            # PREPAID: Deduct from balance
            if user.balance < charge:
                db.session.rollback()
                return {
                    'success': False,
                    'error': 'Insufficient balance',
                    'charge': charge,
                    'balance': user.balance
                }
            
            user.balance -= charge
            remaining_balance = user.balance
            
            # Low balance notification
            if user.balance < 5000:
                notify_low_balance(user.phone, user.balance)
        
        else:  # POSTPAID
            # POSTPAID: Deduct from credit_limit
            if user.credit_limit < charge:
                db.session.rollback()
                return {
                    'success': False,
                    'error': 'Credit limit exceeded',
                    'charge': charge,
                    'credit_limit': user.credit_limit
                }
            
            user.credit_limit -= charge
            remaining_balance = user.credit_limit
            
            # Low credit notification
            if user.credit_limit < 10000:
                notify_low_balance(user.phone, user.credit_limit)
        
        # Commit to database
        db.session.commit()
        
        print(f"✅ SMS CDR processed: {src_phone} → {dst_phone} | {charge}₮ | Remaining: {remaining_balance}₮")
        
        return {
            'success': True,
            'charge': charge,
            'remaining_balance': remaining_balance,
            'account_type': user.type,
            'sms_id': sms_cdr.id
        }
    
    except Exception as e:
        db.session.rollback()
        print(f"❌ SMS CDR processing error: {e}")
        return {
            'success': False,
            'error': str(e)
        }


# ============================================
# Bulk CDR Processing (from Asterisk)
# ============================================

def process_cdr_batch(cdr_list):
    """
    Asterisk-аас ирсэн олон CDR бүртгэх
    
    Args:
        cdr_list: List of CDR records
            [
                {
                    'type': 'call',
                    'src': '88001122',
                    'dst': '99887766',
                    'duration': 120,
                    'status': 'ANSWERED'
                },
                {
                    'type': 'sms',
                    'src': '88001122',
                    'dst': '99887766'
                }
            ]
    
    Returns:
        dict: {'success': int, 'failed': int, 'results': list}
    """
    success_count = 0
    failed_count = 0
    results = []
    
    for cdr in cdr_list:
        try:
            if cdr['type'] == 'call':
                result = process_call_cdr(
                    src_phone=cdr['src'],
                    dst_phone=cdr['dst'],
                    duration_seconds=cdr.get('duration', 0),
                    status=cdr.get('status', 'ANSWERED')
                )
            elif cdr['type'] == 'sms':
                result = process_sms_cdr(
                    src_phone=cdr['src'],
                    dst_phone=cdr['dst']
                )
            else:
                result = {'success': False, 'error': 'Unknown CDR type'}
            
            if result['success']:
                success_count += 1
            else:
                failed_count += 1
            
            results.append(result)
        
        except Exception as e:
            failed_count += 1
            results.append({
                'success': False,
                'error': str(e)
            })
    
    return {
        'success': success_count,
        'failed': failed_count,
        'total': len(cdr_list),
        'results': results
    }


# ============================================
# Check User Credit (before call/sms)
# ============================================

def check_user_credit(phone, amount):
    """
    Хэрэглэгч дуудлага/SMS хийхээс өмнө үлдэгдэл шалгах
    
    Args:
        phone: Утасны дугаар
        amount: Шаардлагатай дүн
    
    Returns:
        dict: {'allowed': bool, 'balance': int, 'account_type': str}
    """
    try:
        user = User.query.filter_by(phone=phone).first()
        
        if not user:
            return {
                'allowed': False,
                'error': 'User not found'
            }
        
        if user.type == 'PREPAID':
            allowed = user.balance >= amount
            return {
                'allowed': allowed,
                'balance': user.balance,
                'account_type': 'PREPAID'
            }
        else:  # POSTPAID
            allowed = user.credit_limit >= amount
            return {
                'allowed': allowed,
                'balance': user.credit_limit,
                'account_type': 'POSTPAID'
            }
    
    except Exception as e:
        print(f"❌ Check credit error: {e}")
        return {
            'allowed': False,
            'error': str(e)
        }


# ============================================
# Test Functions
# ============================================

def test_call_cdr():
    """Test дуудлагын CDR"""
    print("\n" + "="*70)
    print("📞 CALL CDR TEST")
    print("="*70 + "\n")
    
    # Test call: 88001122 → 99887766, 125 seconds (3 minutes)
    result = process_call_cdr(
        src_phone='88001122',
        dst_phone='99887766',
        duration_seconds=125,
        status='ANSWERED'
    )
    
    if result['success']:
        print(f"✅ SUCCESS")
        print(f"   Charge: {result['charge']}₮")
        print(f"   Duration: {result['duration_seconds']}s")
        print(f"   Remaining: {result['remaining_balance']}₮")
        print(f"   Account: {result['account_type']}")
    else:
        print(f"❌ FAILED")
        print(f"   Error: {result['error']}")
    
    print("\n" + "="*70 + "\n")


def test_sms_cdr():
    """Test SMS CDR"""
    print("\n" + "="*70)
    print("💬 SMS CDR TEST")
    print("="*70 + "\n")
    
    # Test SMS: 88001122 → 99887766
    result = process_sms_cdr(
        src_phone='88001122',
        dst_phone='99887766'
    )
    
    if result['success']:
        print(f"✅ SUCCESS")
        print(f"   Charge: {result['charge']}₮")
        print(f"   Remaining: {result['remaining_balance']}₮")
        print(f"   Account: {result['account_type']}")
    else:
        print(f"❌ FAILED")
        print(f"   Error: {result['error']}")
    
    print("\n" + "="*70 + "\n")


# ============================================
# Main Entry Point
# ============================================

if __name__ == '__main__':
    # Test CDR processing
    # test_call_cdr()
    # test_sms_cdr()
    pass
