-- ============================================================
-- ASTERISK REALTIME ARCHITECTURE (ARA) DATABASE SCHEMA
-- ============================================================
-- Энэ script нь Asterisk-ийн PJSIP, SIP, Extensions зэргийг
-- MySQL database-аас шууд уншиж ажиллах боломжийг олгоно.
--
-- Installation:
--   mysql -u root -p billing_db < setup_asterisk_database.sql
--
-- Documentation:
--   https://wiki.asterisk.org/wiki/display/AST/Realtime+Database+Configuration
-- ============================================================

USE billing_db;

-- ============================================================
-- 1. PJSIP ENDPOINTS (ps_endpoints)
-- ============================================================
-- PJSIP endpoint тохиргоо (SIP хэрэглэгчид)
CREATE TABLE IF NOT EXISTS ps_endpoints (
    id VARCHAR(40) PRIMARY KEY COMMENT 'Endpoint ID (usually phone number)',
    transport VARCHAR(40) DEFAULT 'transport-udp' COMMENT 'Transport protocol',
    aors VARCHAR(200) COMMENT 'Address of Record',
    auth VARCHAR(40) COMMENT 'Authentication ID',
    context VARCHAR(40) DEFAULT 'default' COMMENT 'Dialplan context',
    disallow VARCHAR(200) DEFAULT 'all' COMMENT 'Disallowed codecs',
    allow VARCHAR(200) DEFAULT 'ulaw,alaw,g729' COMMENT 'Allowed codecs',
    direct_media VARCHAR(10) DEFAULT 'no' COMMENT 'Direct media (RTP) between endpoints',
    connected_line_method VARCHAR(10) DEFAULT 'invite' COMMENT 'Connected line update method',
    direct_media_method VARCHAR(10) DEFAULT 'invite' COMMENT 'Direct media method',
    direct_media_glare_mitigation VARCHAR(10) DEFAULT 'none' COMMENT 'Direct media glare mitigation',
    disable_direct_media_on_nat VARCHAR(10) DEFAULT 'no' COMMENT 'Disable direct media on NAT',
    callerid VARCHAR(100) COMMENT 'Caller ID name and number',
    max_audio_streams INT DEFAULT 1 COMMENT 'Maximum audio streams',
    max_video_streams INT DEFAULT 1 COMMENT 'Maximum video streams',
    rtp_symmetric VARCHAR(10) DEFAULT 'yes' COMMENT 'Use symmetric RTP',
    force_rport VARCHAR(10) DEFAULT 'yes' COMMENT 'Force rport parameter',
    rewrite_contact VARCHAR(10) DEFAULT 'yes' COMMENT 'Rewrite contact header',
    ice_support VARCHAR(10) DEFAULT 'no' COMMENT 'ICE support',
    use_ptime VARCHAR(10) DEFAULT 'no' COMMENT 'Use ptime attribute',
    dtmf_mode VARCHAR(20) DEFAULT 'rfc4733' COMMENT 'DTMF mode',
    
    INDEX idx_context (context),
    INDEX idx_transport (transport)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='PJSIP Endpoint Configuration';


-- ============================================================
-- 2. PJSIP AUTHENTICATION (ps_auths)
-- ============================================================
-- SIP нэвтрэх эрхийн мэдээлэл
CREATE TABLE IF NOT EXISTS ps_auths (
    id VARCHAR(40) PRIMARY KEY COMMENT 'Auth ID (matches endpoint ID)',
    auth_type VARCHAR(20) DEFAULT 'userpass' COMMENT 'Authentication type',
    password VARCHAR(80) NOT NULL COMMENT 'SIP password',
    username VARCHAR(40) NOT NULL COMMENT 'SIP username',
    realm VARCHAR(40) DEFAULT '' COMMENT 'Authentication realm',
    nonce_lifetime INT DEFAULT 32 COMMENT 'Nonce lifetime in seconds',
    md5_cred VARCHAR(80) DEFAULT '' COMMENT 'MD5 credential',
    
    INDEX idx_username (username),
    INDEX idx_auth_type (auth_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='PJSIP Authentication';


-- ============================================================
-- 3. PJSIP AOR (Address of Record) (ps_aors)
-- ============================================================
-- SIP хаягийн бүртгэл
CREATE TABLE IF NOT EXISTS ps_aors (
    id VARCHAR(40) PRIMARY KEY COMMENT 'AOR ID (matches endpoint ID)',
    max_contacts INT DEFAULT 1 COMMENT 'Maximum simultaneous contacts',
    remove_existing VARCHAR(10) DEFAULT 'yes' COMMENT 'Remove existing contacts on register',
    minimum_expiration INT DEFAULT 60 COMMENT 'Minimum registration expiration (seconds)',
    maximum_expiration INT DEFAULT 3600 COMMENT 'Maximum registration expiration (seconds)',
    default_expiration INT DEFAULT 3600 COMMENT 'Default registration expiration (seconds)',
    qualify_frequency INT DEFAULT 0 COMMENT 'Qualify (OPTIONS ping) frequency (0=disabled)',
    authenticate_qualify VARCHAR(10) DEFAULT 'no' COMMENT 'Authenticate qualify requests',
    outbound_proxy VARCHAR(256) DEFAULT '' COMMENT 'Outbound proxy URI',
    support_path VARCHAR(10) DEFAULT 'no' COMMENT 'Support Path header',
    
    INDEX idx_max_contacts (max_contacts)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='PJSIP Address of Record';


-- ============================================================
-- 4. PJSIP CONTACTS (ps_contacts)
-- ============================================================
-- Бүртгэгдсэн SIP contact мэдээлэл (динамикаар үүснэ)
CREATE TABLE IF NOT EXISTS ps_contacts (
    id VARCHAR(255) PRIMARY KEY COMMENT 'Contact ID',
    uri VARCHAR(511) NOT NULL COMMENT 'Contact URI (SIP address)',
    expiration_time BIGINT NOT NULL COMMENT 'Expiration timestamp',
    qualify_frequency INT DEFAULT 0 COMMENT 'Qualify frequency',
    outbound_proxy VARCHAR(256) DEFAULT '' COMMENT 'Outbound proxy',
    path TEXT COMMENT 'Path header value',
    user_agent VARCHAR(255) DEFAULT '' COMMENT 'User-Agent string',
    endpoint VARCHAR(40) NOT NULL COMMENT 'Associated endpoint ID',
    reg_server VARCHAR(255) DEFAULT '' COMMENT 'Registrar server',
    
    INDEX idx_endpoint (endpoint),
    INDEX idx_expiration (expiration_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='PJSIP Registered Contacts';


-- ============================================================
-- 5. EXTENSIONS (Dialplan)
-- ============================================================
-- Asterisk dialplan extensions (дугаар залгах логик)
CREATE TABLE IF NOT EXISTS extensions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    context VARCHAR(40) NOT NULL COMMENT 'Dialplan context',
    exten VARCHAR(40) NOT NULL COMMENT 'Extension number',
    priority TINYINT NOT NULL COMMENT 'Priority (execution order)',
    app VARCHAR(40) NOT NULL COMMENT 'Application to execute',
    appdata VARCHAR(512) COMMENT 'Application data/parameters',
    
    UNIQUE KEY context_exten_priority (context, exten, priority),
    INDEX idx_context (context),
    INDEX idx_exten (exten)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='Dialplan Extensions';


-- ============================================================
-- 6. VOICEMAIL USERS (voicemail_users)
-- ============================================================
-- Voicemail хэрэглэгчид
CREATE TABLE IF NOT EXISTS voicemail_users (
    uniqueid INT AUTO_INCREMENT PRIMARY KEY,
    customer_id VARCHAR(40) NOT NULL COMMENT 'Customer/User ID',
    context VARCHAR(40) NOT NULL DEFAULT 'default' COMMENT 'Voicemail context',
    mailbox VARCHAR(40) NOT NULL COMMENT 'Mailbox number',
    password VARCHAR(40) NOT NULL COMMENT 'Voicemail password',
    fullname VARCHAR(100) COMMENT 'Full name',
    email VARCHAR(100) COMMENT 'Email for voicemail notifications',
    pager VARCHAR(100) COMMENT 'Pager email',
    attach VARCHAR(10) DEFAULT 'yes' COMMENT 'Attach voicemail to email',
    attachfmt VARCHAR(10) DEFAULT 'wav49' COMMENT 'Attachment format',
    serveremail VARCHAR(100) DEFAULT 'asterisk' COMMENT 'Server email address',
    language VARCHAR(20) DEFAULT 'en' COMMENT 'Language',
    tz VARCHAR(30) DEFAULT 'central' COMMENT 'Timezone',
    deletevoicemail VARCHAR(10) DEFAULT 'no' COMMENT 'Delete voicemail after email',
    saycid VARCHAR(10) DEFAULT 'yes' COMMENT 'Say caller ID',
    sendvoicemail VARCHAR(10) DEFAULT 'yes' COMMENT 'Allow sending voicemail',
    review VARCHAR(10) DEFAULT 'no' COMMENT 'Review voicemail before sending',
    tempgreetwarn VARCHAR(10) DEFAULT 'yes' COMMENT 'Temporary greeting warning',
    operator VARCHAR(10) DEFAULT 'yes' COMMENT 'Allow operator exit',
    envelope VARCHAR(10) DEFAULT 'no' COMMENT 'Announce envelope info',
    sayduration VARCHAR(10) DEFAULT 'no' COMMENT 'Say message duration',
    saydurationm INT DEFAULT 1 COMMENT 'Say duration minimum',
    forcename VARCHAR(10) DEFAULT 'no' COMMENT 'Force name recording',
    forcegreetings VARCHAR(10) DEFAULT 'no' COMMENT 'Force greeting recording',
    callback VARCHAR(100) DEFAULT '' COMMENT 'Callback context',
    dialout VARCHAR(100) DEFAULT '' COMMENT 'Dialout context',
    exitcontext VARCHAR(100) DEFAULT '' COMMENT 'Exit context',
    maxmsg INT DEFAULT 100 COMMENT 'Maximum messages',
    volgain DECIMAL(5,2) DEFAULT 0.00 COMMENT 'Volume gain',
    imapuser VARCHAR(100) DEFAULT '' COMMENT 'IMAP username',
    imappassword VARCHAR(100) DEFAULT '' COMMENT 'IMAP password',
    imapserver VARCHAR(100) DEFAULT '' COMMENT 'IMAP server',
    imapport VARCHAR(10) DEFAULT '' COMMENT 'IMAP port',
    imapflags VARCHAR(100) DEFAULT '' COMMENT 'IMAP flags',
    stamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT 'Last modified',
    
    UNIQUE KEY mailbox_context (mailbox, context),
    INDEX idx_customer_id (customer_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='Voicemail Users';


-- ============================================================
-- 7. SIP PEERS (Legacy SIP - Optional)
-- ============================================================
-- Legacy chan_sip support (PJSIP recommended)
CREATE TABLE IF NOT EXISTS sip_users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(40) NOT NULL UNIQUE COMMENT 'SIP username',
    defaultuser VARCHAR(40) DEFAULT '' COMMENT 'Default username',
    secret VARCHAR(80) NOT NULL COMMENT 'SIP password',
    md5secret VARCHAR(80) DEFAULT '' COMMENT 'MD5 secret',
    context VARCHAR(40) DEFAULT 'default' COMMENT 'Dialplan context',
    callerid VARCHAR(100) DEFAULT '' COMMENT 'Caller ID',
    host VARCHAR(40) DEFAULT 'dynamic' COMMENT 'Host (IP or dynamic)',
    type VARCHAR(10) DEFAULT 'friend' COMMENT 'Type (friend/peer/user)',
    nat VARCHAR(10) DEFAULT 'force_rport,comedia' COMMENT 'NAT settings',
    port VARCHAR(10) DEFAULT '' COMMENT 'Port',
    qualify VARCHAR(10) DEFAULT 'yes' COMMENT 'Qualify peer',
    disallow VARCHAR(200) DEFAULT 'all' COMMENT 'Disallowed codecs',
    allow VARCHAR(200) DEFAULT 'ulaw,alaw' COMMENT 'Allowed codecs',
    dtmfmode VARCHAR(20) DEFAULT 'rfc2833' COMMENT 'DTMF mode',
    insecure VARCHAR(40) DEFAULT '' COMMENT 'Insecure settings',
    canreinvite VARCHAR(10) DEFAULT 'no' COMMENT 'Allow reinvite',
    accountcode VARCHAR(40) DEFAULT '' COMMENT 'Account code',
    mailbox VARCHAR(40) DEFAULT '' COMMENT 'Voicemail mailbox',
    callgroup VARCHAR(40) DEFAULT '' COMMENT 'Call group',
    pickupgroup VARCHAR(40) DEFAULT '' COMMENT 'Pickup group',
    language VARCHAR(20) DEFAULT 'en' COMMENT 'Language',
    ipaddr VARCHAR(45) DEFAULT '' COMMENT 'IP address',
    regseconds INT DEFAULT 0 COMMENT 'Registration timestamp',
    regexten VARCHAR(40) DEFAULT '' COMMENT 'Registration extension',
    cancallforward VARCHAR(10) DEFAULT 'yes' COMMENT 'Allow call forward',
    setvar VARCHAR(200) DEFAULT '' COMMENT 'Channel variables',
    
    INDEX idx_name (name),
    INDEX idx_host (host),
    INDEX idx_ipaddr (ipaddr)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='Legacy SIP Users';


-- ============================================================
-- 8. CDR (Call Detail Records) - Already exists in billing_db
-- ============================================================
-- Note: calls table already exists, no need to recreate


-- ============================================================
-- 9. SAMPLE DATA: Default Contexts
-- ============================================================

-- PREPAID Context (урьдчилсан төлбөрт)
INSERT INTO extensions (context, exten, priority, app, appdata) VALUES
('prepaid-context', '_X.', 1, 'NoOp', 'PREPAID Call from ${CALLERID(num)} to ${EXTEN}'),
('prepaid-context', '_X.', 2, 'Set', 'CHANNEL(accountcode)=${CALLERID(num)}'),
('prepaid-context', '_X.', 3, 'Dial', 'PJSIP/${EXTEN},30,tT'),
('prepaid-context', '_X.', 4, 'Hangup', '')
ON DUPLICATE KEY UPDATE appdata=VALUES(appdata);

-- POSTPAID Context (дараа төлбөрт)
INSERT INTO extensions (context, exten, priority, app, appdata) VALUES
('postpaid-context', '_X.', 1, 'NoOp', 'POSTPAID Call from ${CALLERID(num)} to ${EXTEN}'),
('postpaid-context', '_X.', 2, 'Set', 'CHANNEL(accountcode)=${CALLERID(num)}'),
('postpaid-context', '_X.', 3, 'Dial', 'PJSIP/${EXTEN},30,tT'),
('postpaid-context', '_X.', 4, 'Hangup', '')
ON DUPLICATE KEY UPDATE appdata=VALUES(appdata);


-- ============================================================
-- 10. VERIFICATION QUERIES
-- ============================================================

-- Check tables created
SELECT 'Tables created successfully:' AS Status;
SHOW TABLES LIKE 'ps_%';
SHOW TABLES LIKE 'extensions';
SHOW TABLES LIKE 'voicemail_users';
SHOW TABLES LIKE 'sip_users';

-- Count records
SELECT 
    'ps_endpoints' AS table_name, COUNT(*) AS count FROM ps_endpoints
UNION ALL
SELECT 'ps_auths', COUNT(*) FROM ps_auths
UNION ALL
SELECT 'ps_aors', COUNT(*) FROM ps_aors
UNION ALL
SELECT 'extensions', COUNT(*) FROM extensions;


-- ============================================================
-- USAGE NOTES
-- ============================================================
/*

1. ASTERISK CONFIGURATION FILES:

   A. /etc/asterisk/res_config_mysql.conf
      ------------------------------------------
      [general]
      dbhost = localhost
      dbname = billing_db
      dbuser = billing_user
      dbpass = YOUR_PASSWORD
      dbport = 3306
      dbcharset = utf8mb4


   B. /etc/asterisk/extconfig.conf
      ------------------------------------------
      [settings]
      ps_endpoints => mysql,general,ps_endpoints
      ps_auths => mysql,general,ps_auths
      ps_aors => mysql,general,ps_aors
      ps_contacts => mysql,general,ps_contacts
      extensions => mysql,general,extensions
      voicemail => mysql,general,voicemail_users
      sippeers => mysql,general,sip_users
      sipusers => mysql,general,sip_users


   C. /etc/asterisk/modules.conf
      ------------------------------------------
      [modules]
      autoload=yes
      
      load => res_config_mysql.so
      load => res_pjsip.so
      load => res_pjsip_endpoint_identifier_user.so
      load => chan_pjsip.so


   D. /etc/asterisk/pjsip.conf
      ------------------------------------------
      [global]
      type=global
      debug=yes
      
      [transport-udp]
      type=transport
      protocol=udp
      bind=0.0.0.0:5060
      external_media_address=YOUR_PUBLIC_IP
      external_signaling_address=YOUR_PUBLIC_IP


2. RELOAD ASTERISK:
   ------------------------------------------
   asterisk -rx "module reload res_config_mysql.so"
   asterisk -rx "module reload res_pjsip.so"
   asterisk -rx "pjsip reload"
   asterisk -rx "dialplan reload"


3. VERIFY:
   ------------------------------------------
   asterisk -rx "pjsip show endpoints"
   asterisk -rx "pjsip show auths"
   asterisk -rx "pjsip show aors"
   asterisk -rx "database show"


4. TEST SIP REGISTRATION:
   ------------------------------------------
   # Using a SIP client (Zoiper, Linphone, etc.)
   SIP Server: YOUR_ASTERISK_IP
   Username: 99001234 (from ps_endpoints.id)
   Password: [auto-generated from ps_auths.password]
   Port: 5060


5. PYTHON INTEGRATION:
   ------------------------------------------
   from asterisk_integration import AsteriskIntegration
   
   asterisk = AsteriskIntegration(mode='realtime', db=db)
   
   result = asterisk.create_sip_account(
       phone_number='99001234',
       display_name='Test User',
       account_type='PREPAID'
   )
   
   print(result)


6. TROUBLESHOOTING:
   ------------------------------------------
   # Check Asterisk logs
   tail -f /var/log/asterisk/full
   
   # Check MySQL connection
   asterisk -rx "module show like mysql"
   
   # Test database connectivity
   mysql -u billing_user -p billing_db -e "SELECT * FROM ps_endpoints;"

*/
