"""
Asterisk SIP User Management
SIP extension автомат үүсгэх, устгах, шалгах функцууд

Version: 2.1.0
Features:
- Auto SIP user creation
- PJSIP configuration
- Secure password generation
- User existence check
"""
import subprocess
import os
import re
import secrets
import string


# ============================================
# Configuration
# ============================================

ADD_SIP_USER_SCRIPT = os.getenv('ADD_SIP_USER_SCRIPT', '/usr/local/bin/add_sip_user.sh')
REMOVE_SIP_USER_SCRIPT = os.getenv('REMOVE_SIP_USER_SCRIPT', '/usr/local/bin/remove_sip_user.sh')
PJSIP_CONF = '/etc/asterisk/pjsip.conf'


# ============================================
# SIP Password Generator
# ============================================

def generate_sip_password(length=16):
    """
    Secure SIP password үүсгэх
    
    Args:
        length: Password-ын урт
    
    Returns:
        str: Random password
    """
    alphabet = string.ascii_letters + string.digits
    password = ''.join(secrets.choice(alphabet) for _ in range(length))
    return password


# ============================================
# Create SIP User
# ============================================

def create_sip_user(phone, use_script=True):
    """
    Asterisk SIP user үүсгэх
    
    Args:
        phone: Утасны дугаар (SIP extension number)
        use_script: Bash script ашиглах эсэх
    
    Returns:
        dict: {'success': bool, 'password': str, 'error': str}
    """
    try:
        # Validate phone number
        if not phone or not re.match(r'^\d{8}$', phone):
            return {
                'success': False,
                'error': 'Invalid phone number (must be 8 digits)'
            }
        
        # Check if user already exists
        if sip_user_exists(phone):
            return {
                'success': False,
                'error': f'SIP user {phone} already exists'
            }
        
        if use_script:
            # Use bash script
            result = subprocess.run(
                ['sudo', ADD_SIP_USER_SCRIPT, phone],
                capture_output=True,
                text=True,
                timeout=10,
                check=True
            )
            
            # Extract password from script output
            output = result.stdout.strip()
            password_match = re.search(r'Password:\s*(\S+)', output)
            
            if password_match:
                password = password_match.group(1)
            else:
                # Last line should be the password
                password = output.split('\n')[-1].strip()
            
            print(f"✅ SIP user {phone} created via script")
            return {
                'success': True,
                'phone': phone,
                'password': password
            }
        
        else:
            # Direct Python implementation (no sudo required)
            password = generate_sip_password()
            
            # Add to pjsip.conf
            config_entry = f"""
;===============================================
; Auto-generated SIP User: {phone}
;===============================================
[{phone}]
type=endpoint
context=from-internal
disallow=all
allow=ulaw
allow=alaw
allow=g729
auth={phone}
aors={phone}
direct_media=no
ice_support=yes
force_rport=yes
rewrite_contact=yes

[{phone}]
type=auth
auth_type=userpass
username={phone}
password={password}

[{phone}]
type=aor
max_contacts=3
remove_existing=yes
qualify_frequency=60

"""
            
            # Append to pjsip.conf
            with open(PJSIP_CONF, 'a') as f:
                f.write(config_entry)
            
            # Reload Asterisk
            reload_asterisk_pjsip()
            
            print(f"✅ SIP user {phone} created directly")
            return {
                'success': True,
                'phone': phone,
                'password': password
            }
    
    except subprocess.CalledProcessError as e:
        error_msg = e.stderr.strip() if e.stderr else str(e)
        print(f"❌ SIP user creation failed: {error_msg}")
        return {
            'success': False,
            'error': error_msg
        }
    
    except Exception as e:
        print(f"❌ SIP user creation error: {e}")
        return {
            'success': False,
            'error': str(e)
        }


# ============================================
# Remove SIP User
# ============================================

def remove_sip_user(phone):
    """
    Asterisk SIP user устгах
    
    Args:
        phone: Утасны дугаар
    
    Returns:
        dict: {'success': bool, 'error': str}
    """
    try:
        if not sip_user_exists(phone):
            return {
                'success': False,
                'error': f'SIP user {phone} does not exist'
            }
        
        # Use bash script if available
        if os.path.exists(REMOVE_SIP_USER_SCRIPT):
            subprocess.run(
                ['sudo', REMOVE_SIP_USER_SCRIPT, phone],
                capture_output=True,
                text=True,
                timeout=10,
                check=True
            )
            print(f"✅ SIP user {phone} removed via script")
        else:
            # Direct removal (requires manual config editing)
            print(f"⚠️  Manual removal required for {phone} in {PJSIP_CONF}")
            return {
                'success': False,
                'error': 'Manual removal required - edit pjsip.conf'
            }
        
        return {
            'success': True,
            'phone': phone
        }
    
    except Exception as e:
        print(f"❌ SIP user removal error: {e}")
        return {
            'success': False,
            'error': str(e)
        }


# ============================================
# Check if SIP User Exists
# ============================================

def sip_user_exists(phone):
    """
    SIP user байгаа эсэхийг шалгах
    
    Args:
        phone: Утасны дугаар
    
    Returns:
        bool: Exists
    """
    try:
        if not os.path.exists(PJSIP_CONF):
            return False
        
        with open(PJSIP_CONF, 'r') as f:
            content = f.read()
            # Check for [phone] section
            pattern = rf'^\[{re.escape(phone)}\]'
            return bool(re.search(pattern, content, re.MULTILINE))
    
    except Exception as e:
        print(f"❌ Error checking SIP user: {e}")
        return False


# ============================================
# Get SIP User Info
# ============================================

def get_sip_user_info(phone):
    """
    SIP user-ийн мэдээлэл авах
    
    Args:
        phone: Утасны дугаар
    
    Returns:
        dict: {'exists': bool, 'phone': str, 'context': str}
    """
    try:
        if not sip_user_exists(phone):
            return {'exists': False}
        
        # Parse pjsip.conf for user details
        with open(PJSIP_CONF, 'r') as f:
            content = f.read()
        
        # Extract endpoint section
        pattern = rf'\[{re.escape(phone)}\].*?(?=\n\[|$)'
        match = re.search(pattern, content, re.DOTALL | re.MULTILINE)
        
        if match:
            section = match.group(0)
            
            # Extract context
            context_match = re.search(r'context\s*=\s*(\S+)', section)
            context = context_match.group(1) if context_match else 'unknown'
            
            return {
                'exists': True,
                'phone': phone,
                'context': context
            }
        
        return {'exists': False}
    
    except Exception as e:
        print(f"❌ Error getting SIP user info: {e}")
        return {'exists': False, 'error': str(e)}


# ============================================
# Reload Asterisk PJSIP
# ============================================

def reload_asterisk_pjsip():
    """Asterisk PJSIP reload хийх"""
    try:
        subprocess.run(
            ['asterisk', '-rx', 'pjsip reload'],
            capture_output=True,
            timeout=5,
            check=True
        )
        print("✅ Asterisk PJSIP reloaded")
        return True
    except Exception as e:
        print(f"❌ Asterisk reload error: {e}")
        return False


# ============================================
# List All SIP Users
# ============================================

def list_all_sip_users():
    """
    Бүх SIP user-уудыг жагсаах
    
    Returns:
        list: [{'phone': str, 'context': str}]
    """
    try:
        if not os.path.exists(PJSIP_CONF):
            return []
        
        with open(PJSIP_CONF, 'r') as f:
            content = f.read()
        
        # Find all [8XXXXXXX] sections (8-digit phone numbers)
        pattern = r'^\[(\d{8})\]'
        matches = re.findall(pattern, content, re.MULTILINE)
        
        # Remove duplicates
        unique_phones = list(set(matches))
        
        users = []
        for phone in unique_phones:
            info = get_sip_user_info(phone)
            if info['exists']:
                users.append(info)
        
        return users
    
    except Exception as e:
        print(f"❌ Error listing SIP users: {e}")
        return []


# ============================================
# Test Function
# ============================================

def test_sip_user_creation(phone="88001122"):
    """
    SIP user үүсгэлтийн тест
    
    Args:
        phone: Тест дугаар
    """
    print(f"\n{'='*70}")
    print("🔧 SIP USER CREATION TEST")
    print(f"{'='*70}\n")
    
    print(f"📱 Creating SIP user: {phone}\n")
    
    # Create user
    result = create_sip_user(phone, use_script=False)
    
    if result['success']:
        print(f"✅ SUCCESS!")
        print(f"   Phone: {result['phone']}")
        print(f"   Password: {result['password']}")
        
        # Verify
        info = get_sip_user_info(phone)
        print(f"\n📋 User Info:")
        print(f"   Exists: {info['exists']}")
        print(f"   Context: {info.get('context', 'N/A')}")
    else:
        print(f"❌ FAILED!")
        print(f"   Error: {result['error']}")
    
    print(f"\n{'='*70}\n")


# ============================================
# Main Entry Point
# ============================================

if __name__ == '__main__':
    # Test SIP user creation
    test_sip_user_creation("88001122")
    
    # List all SIP users
    print("\n📋 All SIP Users:")
    users = list_all_sip_users()
    for user in users:
        print(f"   - {user['phone']} ({user['context']})")
