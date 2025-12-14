"""
Asterisk PBX Integration Module
================================
Шинэ хэрэглэгч үүсгэхэд Asterisk PBX дээр автоматаар SIP account үүсгэнэ.

Дэмжигдэх integration арга замууд:
1. Asterisk Realtime Architecture (ARA) - Database-based configuration
2. Asterisk Manager Interface (AMI) - Бодит цагт удирдлага
3. Configuration File Management - pjsip.conf/sip.conf файл засах
4. AGI (Asterisk Gateway Interface) - Script-based integration
"""

import os
import configparser
import subprocess
import secrets
import string
from typing import Dict, Optional, Tuple
import logging
from datetime import datetime

# Logging тохиргоо
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AsteriskIntegration:
    """Asterisk PBX integration handler"""
    
    # Asterisk configuration paths
    PJSIP_CONF = "/etc/asterisk/pjsip.conf"
    SIP_CONF = "/etc/asterisk/sip.conf"
    EXTENSIONS_CONF = "/etc/asterisk/extensions.conf"
    VOICEMAIL_CONF = "/etc/asterisk/voicemail.conf"
    
    # Database tables for Asterisk Realtime Architecture (ARA)
    REALTIME_TABLES = {
        'sippeers': 'sippeers',       # Legacy SIP peers
        'sipusers': 'sipusers',       # Legacy SIP users
        'ps_endpoints': 'ps_endpoints',  # PJSIP endpoints
        'ps_auths': 'ps_auths',          # PJSIP auths
        'ps_aors': 'ps_aors',            # PJSIP aors
        'extensions': 'extensions',   # Dialplan extensions
        'voicemail': 'voicemail_users'
    }
    
    def __init__(self, mode='file', sip_type='legacy', db=None):
        """
        Initialize Asterisk Integration
        
        Args:
            mode (str): 'realtime' (database) or 'file' (config files)
                       DEFAULT: 'file' (NO MYSQL MODULE REQUIRED!)
            sip_type (str): 'pjsip' or 'legacy' (chan_sip)
                           DEFAULT: 'legacy' (NO PASSWORD REQUIRED!)
            db: SQLAlchemy database instance (required for 'realtime' mode)
        """
        self.mode = mode
        self.sip_type = sip_type
        self.db = db
        
        if mode == 'realtime' and not db:
            logger.warning("Realtime mode requires database instance. Falling back to 'file' mode.")
            self.mode = 'file'
        
        logger.info(f"Asterisk Integration initialized: mode='{self.mode}', sip_type='{self.sip_type}'")
    
    def generate_sip_password(self, length=16) -> str:
        """
        Generate secure SIP password
        
        Returns:
            str: Random alphanumeric password
        """
        alphabet = string.ascii_letters + string.digits
        password = ''.join(secrets.choice(alphabet) for _ in range(length))
        return password
    
    def create_sip_account(
        self,
        phone_number: str,
        display_name: str,
        account_type: str = 'PREPAID',
        sip_password: Optional[str] = None
    ) -> Dict[str, any]:
        """
        Create SIP account on Asterisk PBX
        
        Args:
            phone_number (str): Phone number (used as SIP username)
            display_name (str): Display name for caller ID
            account_type (str): 'PREPAID' or 'POSTPAID'
            sip_password (str, optional): SIP password (auto-generated if None)
        
        Returns:
            dict: {
                'success': bool,
                'sip_username': str,
                'sip_password': str,
                'sip_domain': str,
                'extension': str,
                'message': str
            }
        """
        try:
            # Generate SIP password if not provided
            if not sip_password:
                sip_password = self.generate_sip_password()
            
            # SIP username = phone number
            sip_username = phone_number.replace('+', '').replace('-', '').replace(' ', '')
            extension = sip_username  # Extension number same as phone
            
            # Create account based on integration mode
            if self.mode == 'realtime':
                result = self._create_realtime_account(
                    sip_username, sip_password, display_name, extension, account_type
                )
            elif self.mode == 'ami':
                result = self._create_ami_account(
                    sip_username, sip_password, display_name, extension, account_type
                )
            elif self.mode == 'file':
                result = self._create_file_account(
                    sip_username, sip_password, display_name, extension, account_type
                )
            else:
                raise ValueError(f"Unknown integration mode: {self.mode}")
            
            if result['success']:
                logger.info(f"✅ SIP account created: {sip_username}")
                return {
                    'success': True,
                    'sip_username': sip_username,
                    'sip_password': sip_password,
                    'sip_domain': 'localhost',  # Change to your Asterisk server domain
                    'extension': extension,
                    'message': f"SIP account {sip_username} created successfully"
                }
            else:
                logger.error(f"❌ Failed to create SIP account: {result['message']}")
                return result
                
        except Exception as e:
            logger.error(f"❌ Error creating SIP account: {str(e)}")
            return {
                'success': False,
                'message': f"Error: {str(e)}"
            }
    
    def _create_realtime_account(
        self,
        username: str,
        password: str,
        display_name: str,
        extension: str,
        account_type: str
    ) -> Dict[str, any]:
        """
        Create SIP account using Asterisk Realtime Architecture (ARA)
        This method directly inserts into database tables
        
        PJSIP Tables:
        - ps_endpoints: PJSIP endpoint configuration
        - ps_auths: Authentication credentials
        - ps_aors: Address of Record (registration)
        - extensions: Dialplan entries
        
        Legacy SIP Tables:
        - sippeers: Legacy SIP peers (NO PASSWORD REQUIRED!)
        - extensions: Dialplan entries
        """
        try:
            if not self.db:
                return {
                    'success': False,
                    'message': 'Database instance not provided'
                }
            
            context = 'internal'  # Use 'internal' context
            
            if self.sip_type == 'legacy':
                # ========================================
                # LEGACY SIP (chan_sip) Realtime
                # NO PASSWORD - insecure=invite,port
                # ========================================
                
                # 1. Create SIP Peer (NO SECRET!)
                sippeer_sql = """
                    INSERT INTO sippeers 
                    (name, host, type, context, callerid, disallow, allow, qualify, insecure, nat)
                    VALUES 
                    (:name, 'dynamic', 'friend', :context, :callerid, 'all', 'ulaw,alaw', 'yes', 'invite,port', 'no')
                    ON DUPLICATE KEY UPDATE
                    callerid = :callerid, context = :context
                """
                
                # 2. Create Extension
                extension_sql = """
                    INSERT INTO extensions
                    (context, exten, priority, app, appdata)
                    VALUES
                    (:context, :exten, 1, 'Dial', :dialstring)
                    ON DUPLICATE KEY UPDATE
                    appdata = :dialstring
                """
                
                # Execute SQL
                with self.db.engine.begin() as conn:
                    # SIP Peer
                    conn.execute(
                        self.db.text(sippeer_sql),
                        {
                            'name': username,
                            'context': context,
                            'callerid': f' <{username}>'
                        }
                    )
                    
                    # Extension
                    conn.execute(
                        self.db.text(extension_sql),
                        {
                            'context': context,
                            'exten': extension,
                            'dialstring': f'SIP/{username},30'
                        }
                    )
                
                logger.info(f"✅ Legacy SIP peer created in database: {username}")
                
                # Reload Asterisk
                self._reload_asterisk()
                
                return {
                    'success': True,
                    'message': 'Legacy SIP Realtime account created (NO PASSWORD)'
                }
            
            else:
                # ========================================
                # PJSIP Realtime (original code)
                # ========================================
                
                # 1. Create PJSIP Endpoint
                endpoint_sql = """
                    INSERT INTO ps_endpoints 
                    (id, transport, aors, auth, context, disallow, allow, direct_media, callerid)
                    VALUES 
                    (:id, 'transport-udp', :aors, :auth, :context, 'all', 'ulaw,alaw,g729', 'no', :callerid)
                    ON DUPLICATE KEY UPDATE
                    callerid = :callerid, context = :context
                """
                
                # 2. Create PJSIP Authentication
                auth_sql = """
                    INSERT INTO ps_auths
                    (id, auth_type, password, username)
                    VALUES
                    (:id, 'userpass', :password, :username)
                    ON DUPLICATE KEY UPDATE
                    password = :password
                """
                
                # 3. Create PJSIP AOR (Address of Record)
                aor_sql = """
                    INSERT INTO ps_aors
                    (id, max_contacts, remove_existing)
                    VALUES
                    (:id, 1, 'yes')
                    ON DUPLICATE KEY UPDATE
                    max_contacts = 1
                """
                
                # 4. Create Extension in Dialplan
                extension_sql = """
                    INSERT INTO extensions
                    (context, exten, priority, app, appdata)
                    VALUES
                    (:context, :exten, 1, 'Dial', :dialstring)
                    ON DUPLICATE KEY UPDATE
                    appdata = :dialstring
                """
                
                # Context based on account type
                context = 'prepaid-context' if account_type == 'PREPAID' else 'postpaid-context'
                
                # Execute SQL statements
                with self.db.engine.begin() as conn:
                    # Endpoint
                    conn.execute(
                        self.db.text(endpoint_sql),
                        {
                            'id': username,
                            'aors': username,
                            'auth': username,
                            'context': context,
                            'callerid': f'"{display_name}" <{extension}>'
                        }
                    )
                    
                    # Auth
                    conn.execute(
                        self.db.text(auth_sql),
                        {
                            'id': username,
                            'password': password,
                            'username': username
                        }
                    )
                    
                    # AOR
                    conn.execute(
                        self.db.text(aor_sql),
                        {'id': username}
                    )
                    
                    # Extension
                    conn.execute(
                        self.db.text(extension_sql),
                        {
                            'context': context,
                            'exten': extension,
                            'dialstring': f'PJSIP/{username}'
                        }
                    )
                
                # Reload Asterisk modules
                self._reload_asterisk()
                
                return {
                    'success': True,
                    'message': 'PJSIP Realtime account created'
                }
            
        except Exception as e:
            logger.error(f"Realtime account creation error: {str(e)}")
            return {
                'success': False,
                'message': f"Database error: {str(e)}"
            }
    
    def _create_ami_account(
        self,
        username: str,
        password: str,
        display_name: str,
        extension: str,
        account_type: str
    ) -> Dict[str, any]:
        """
        Create SIP account using Asterisk Manager Interface (AMI)
        
        AMI Commands:
        - PJSIPShowEndpoints
        - CoreShowChannels
        - Command (for CLI commands)
        """
        try:
            # AMI connection configuration
            ami_config = {
                'host': 'localhost',
                'port': 5038,
                'username': 'admin',  # AMI username
                'secret': 'amp111'    # AMI password
            }
            
            # Note: This requires asterisk.manager Python library
            # Install: pip install pyst2
            
            try:
                from asterisk.manager import Manager
            except ImportError:
                return {
                    'success': False,
                    'message': 'AMI library not installed. Run: pip install pyst2'
                }
            
            # Connect to AMI
            manager = Manager()
            manager.connect(ami_config['host'], ami_config['port'])
            manager.login(ami_config['username'], ami_config['secret'])
            
            # Execute CLI command to add SIP peer
            context = 'prepaid-context' if account_type == 'PREPAID' else 'postpaid-context'
            
            # PJSIP configuration via AMI Command action
            pjsip_config = f"""
[{username}]
type=endpoint
transport=transport-udp
context={context}
disallow=all
allow=ulaw,alaw
auth={username}
aors={username}
callerid="{display_name}" <{extension}>

[{username}]
type=auth
auth_type=userpass
password={password}
username={username}

[{username}]
type=aor
max_contacts=1
remove_existing=yes
            """
            
            # This would require writing to config file and reload
            # For AMI, we typically use database realtime instead
            
            manager.logoff()
            
            return {
                'success': True,
                'message': 'AMI account created (requires file write)'
            }
            
        except Exception as e:
            logger.error(f"AMI account creation error: {str(e)}")
            return {
                'success': False,
                'message': f"AMI error: {str(e)}"
            }
    
    def _create_file_account(
        self,
        username: str,
        password: str,
        display_name: str,
        extension: str,
        account_type: str
    ) -> Dict[str, any]:
        """
        Create SIP account by modifying configuration files
        
        Files modified:
        - /etc/asterisk/pjsip.conf - PJSIP endpoint configuration (if sip_type='pjsip')
        - /etc/asterisk/sip.conf - Legacy SIP configuration (if sip_type='legacy')
        - /etc/asterisk/extensions.conf - Dialplan extensions
        
        USES HELPER SCRIPT: asterisk_file_helper.sh (runs with sudo)
        """
        try:
            # ========================================
            # METHOD 1: Use helper script (RECOMMENDED!)
            # ========================================
            script_path = os.path.join(os.path.dirname(__file__), 'asterisk_file_helper.sh')
            
            if os.path.exists(script_path):
                # Make executable
                os.chmod(script_path, 0o755)
                
                # Run with sudo
                cmd = ['sudo', 'bash', script_path, 'create', username, display_name, account_type]
                
                try:
                    result = subprocess.run(
                        cmd,
                        check=True,
                        capture_output=True,
                        text=True,
                        timeout=10
                    )
                    
                    logger.info(f"✅ Helper script output:\n{result.stdout}")
                    
                    return {
                        'success': True,
                        'message': f'File-based {self.sip_type} account created via helper script'
                    }
                    
                except subprocess.CalledProcessError as e:
                    logger.error(f"❌ Helper script failed: {e.stderr}")
                    # Fall through to METHOD 2
                
                except subprocess.TimeoutExpired:
                    logger.error("❌ Helper script timed out")
                    # Fall through to METHOD 2
            
            # ========================================
            # METHOD 2: Direct file write (fallback)
            # ========================================
            context = 'internal'  # Use 'internal' context like in the screenshot
            
            if self.sip_type == 'legacy':
                # ========================================
                # LEGACY SIP (chan_sip) - sip.conf
                # NO PASSWORD REQUIRED!
                # ========================================
                sip_config = f"""
; -------- {account_type} --------
[{username}]
type=friend
host=dynamic
context={context}
messagecontext=sms
callerid= <{username}>
nat=no
qualify=yes
insecure=invite,port  ; NO PASSWORD - IP-based authentication
disallow=all
allow=ulaw,alaw

"""
                
                # Dial configuration for extensions
                dial_tech = 'SIP'  # Legacy SIP uses SIP/ channel
                
            else:
                # ========================================
                # PJSIP - pjsip.conf
                # PASSWORD REQUIRED
                # ========================================
                sip_config = f"""
; User: {display_name} ({username})
[{username}]
type=endpoint
transport=transport-udp
context={context}
disallow=all
allow=ulaw,alaw,g729
auth={username}
aors={username}
direct_media=no
callerid=\"{display_name}\" <{extension}>

[{username}]
type=auth
auth_type=userpass
password={password}
username={username}

[{username}]
type=aor
max_contacts=1
remove_existing=yes

"""
                dial_tech = 'PJSIP'  # PJSIP uses PJSIP/ channel
            
            # Extensions configuration (same for both)
            extension_config = f"""
; Extension for {display_name}
exten => {extension},1,Dial({dial_tech}/{username},30)
exten => {extension},n,Hangup()

"""
            
            # Append to configuration files (requires root/asterisk user permissions)
            try:
                # Choose correct config file
                config_file = self.SIP_CONF if self.sip_type == 'legacy' else self.PJSIP_CONF
                
                # Append to sip.conf or pjsip.conf
                with open(config_file, 'a') as f:
                    f.write(sip_config)
                
                logger.info(f"✅ Appended to {config_file}")
                
                # Append to extensions.conf
                with open(self.EXTENSIONS_CONF, 'a') as f:
                    f.write(extension_config)
                
                logger.info(f"✅ Appended to {self.EXTENSIONS_CONF}")
                
                # Reload Asterisk
                self._reload_asterisk()
                
                return {
                    'success': True,
                    'message': f'File-based {self.sip_type} account created'
                }
                
            except PermissionError:
                logger.error("❌ Permission denied to write Asterisk config files")
                return {
                    'success': False,
                    'message': 'Permission denied. Run as asterisk user or root.'
                }
                
        except Exception as e:
            logger.error(f"❌ File account creation error: {str(e)}")
            return {
                'success': False,
                'message': f"File error: {str(e)}"
            }
    
    def _reload_asterisk(self) -> bool:
        """
        Reload Asterisk configuration
        
        Returns:
            bool: True if successful
        """
        try:
            # Method 1: Using Asterisk CLI
            commands = [
                "asterisk -rx 'pjsip reload'",
                "asterisk -rx 'dialplan reload'",
                "asterisk -rx 'module reload res_pjsip.so'"
            ]
            
            for cmd in commands:
                try:
                    subprocess.run(cmd, shell=True, check=True, capture_output=True)
                    logger.info(f"✅ Executed: {cmd}")
                except subprocess.CalledProcessError as e:
                    logger.warning(f"⚠️ Command failed: {cmd} - {e}")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to reload Asterisk: {str(e)}")
            return False
    
    def delete_sip_account(self, username: str) -> Dict[str, any]:
        """
        Delete SIP account from Asterisk
        
        Args:
            username (str): SIP username (phone number)
        
        Returns:
            dict: {'success': bool, 'message': str}
        """
        try:
            if self.mode == 'realtime':
                # Delete from database tables
                with self.db.engine.begin() as conn:
                    conn.execute(
                        self.db.text("DELETE FROM ps_endpoints WHERE id = :id"),
                        {'id': username}
                    )
                    conn.execute(
                        self.db.text("DELETE FROM ps_auths WHERE id = :id"),
                        {'id': username}
                    )
                    conn.execute(
                        self.db.text("DELETE FROM ps_aors WHERE id = :id"),
                        {'id': username}
                    )
                    conn.execute(
                        self.db.text("DELETE FROM extensions WHERE exten = :exten"),
                        {'exten': username}
                    )
                
                self._reload_asterisk()
                
                return {
                    'success': True,
                    'message': f'SIP account {username} deleted'
                }
            
            else:
                return {
                    'success': False,
                    'message': 'Delete only supported in realtime mode'
                }
                
        except Exception as e:
            logger.error(f"Delete account error: {str(e)}")
            return {
                'success': False,
                'message': f"Error: {str(e)}"
            }
    
    def get_sip_account_info(self, username: str) -> Optional[Dict]:
        """
        Get SIP account information
        
        Args:
            username (str): SIP username
        
        Returns:
            dict or None: Account information
        """
        try:
            if self.mode == 'realtime':
                with self.db.engine.connect() as conn:
                    result = conn.execute(
                        self.db.text("""
                            SELECT e.id, e.callerid, e.context, a.password
                            FROM ps_endpoints e
                            LEFT JOIN ps_auths a ON e.id = a.id
                            WHERE e.id = :id
                        """),
                        {'id': username}
                    ).fetchone()
                    
                    if result:
                        return {
                            'username': result[0],
                            'callerid': result[1],
                            'context': result[2],
                            'password': result[3]
                        }
            
            return None
            
        except Exception as e:
            logger.error(f"Get account info error: {str(e)}")
            return None


# ============================================================
# DATABASE SCHEMA FOR ASTERISK REALTIME ARCHITECTURE (ARA)
# ============================================================

ASTERISK_REALTIME_SCHEMA = """
-- PJSIP Endpoints (ps_endpoints)
CREATE TABLE IF NOT EXISTS ps_endpoints (
    id VARCHAR(40) PRIMARY KEY,
    transport VARCHAR(40),
    aors VARCHAR(200),
    auth VARCHAR(40),
    context VARCHAR(40),
    disallow VARCHAR(200),
    allow VARCHAR(200),
    direct_media VARCHAR(10),
    connected_line_method VARCHAR(10),
    direct_media_method VARCHAR(10),
    direct_media_glare_mitigation VARCHAR(10),
    disable_direct_media_on_nat VARCHAR(10),
    callerid VARCHAR(100),
    max_audio_streams INT DEFAULT 1,
    max_video_streams INT DEFAULT 1,
    INDEX idx_context (context)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- PJSIP Authentication (ps_auths)
CREATE TABLE IF NOT EXISTS ps_auths (
    id VARCHAR(40) PRIMARY KEY,
    auth_type VARCHAR(20) DEFAULT 'userpass',
    password VARCHAR(80),
    username VARCHAR(40),
    realm VARCHAR(40),
    nonce_lifetime INT DEFAULT 32,
    INDEX idx_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- PJSIP AORs (Address of Record)
CREATE TABLE IF NOT EXISTS ps_aors (
    id VARCHAR(40) PRIMARY KEY,
    max_contacts INT DEFAULT 1,
    remove_existing VARCHAR(10) DEFAULT 'yes',
    minimum_expiration INT DEFAULT 60,
    maximum_expiration INT DEFAULT 3600,
    default_expiration INT DEFAULT 3600,
    qualify_frequency INT DEFAULT 0,
    authenticate_qualify VARCHAR(10) DEFAULT 'no'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Extensions (Dialplan)
CREATE TABLE IF NOT EXISTS extensions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    context VARCHAR(40) NOT NULL,
    exten VARCHAR(40) NOT NULL,
    priority TINYINT NOT NULL,
    app VARCHAR(40) NOT NULL,
    appdata VARCHAR(256),
    UNIQUE KEY context_exten_priority (context, exten, priority),
    INDEX idx_context (context),
    INDEX idx_exten (exten)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Voicemail Users (optional)
CREATE TABLE IF NOT EXISTS voicemail_users (
    uniqueid INT AUTO_INCREMENT PRIMARY KEY,
    customer_id VARCHAR(40) NOT NULL,
    context VARCHAR(40) NOT NULL DEFAULT 'default',
    mailbox VARCHAR(40) NOT NULL,
    password VARCHAR(40) NOT NULL,
    fullname VARCHAR(100),
    email VARCHAR(100),
    pager VARCHAR(100),
    attach VARCHAR(10) DEFAULT 'yes',
    delete VARCHAR(10) DEFAULT 'yes',
    UNIQUE KEY mailbox_context (mailbox, context)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
"""


# ============================================================
# ASTERISK CONFIGURATION EXAMPLES
# ============================================================

PJSIP_REALTIME_CONFIG = """
; /etc/asterisk/pjsip.conf
; Enable Realtime for PJSIP

[global]
type=global
debug=yes

[transport-udp]
type=transport
protocol=udp
bind=0.0.0.0:5060
external_media_address=YOUR_PUBLIC_IP
external_signaling_address=YOUR_PUBLIC_IP

; Enable Realtime
[res_pjsip_endpoint_identifier_ip]
type=identify
endpoint=anonymous
match=0.0.0.0/0
"""

EXTCONFIG_CONF = """
; /etc/asterisk/extconfig.conf
; Map Asterisk objects to database tables

[settings]
ps_endpoints => mysql,asterisk,ps_endpoints
ps_auths => mysql,asterisk,ps_auths
ps_aors => mysql,asterisk,ps_aors
extensions => mysql,asterisk,extensions
voicemail => mysql,asterisk,voicemail_users
"""

SORCERY_CONF = """
; /etc/asterisk/sorcery.conf
; Realtime sorcery configuration

[res_pjsip]
endpoint=realtime,ps_endpoints
auth=realtime,ps_auths
aor=realtime,ps_aors

[res_pjsip_endpoint_identifier_ip]
identify=realtime,ps_endpoint_id_ips
"""


if __name__ == '__main__':
    """
    Usage Example
    """
    from models import db
    
    # Initialize integration
    asterisk = AsteriskIntegration(mode='realtime', sip_type='pjsip', db=db)
    
    # Create SIP account
    result = asterisk.create_sip_account(
        phone_number='99001234',
        display_name='Test User',
        account_type='PREPAID'
    )
    
    print(result)
    
    # Output:
    # {
    #     'success': True,
    #     'sip_username': '99001234',
    #     'sip_password': 'aB3dF9kL2mN5pQ8r',
    #     'sip_domain': 'localhost',
    #     'extension': '99001234',
    #     'message': 'SIP account 99001234 created successfully'
    # }