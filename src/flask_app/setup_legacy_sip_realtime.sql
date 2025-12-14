-- ============================================================
-- Legacy SIP (chan_sip) Realtime Database Tables
-- NO PASSWORD REQUIRED - IP-based authentication
-- ============================================================

-- Legacy SIP Peers (chan_sip)
CREATE TABLE IF NOT EXISTS sippeers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(40) NOT NULL UNIQUE,
    ipaddr VARCHAR(45),
    port INT,
    regseconds INT,
    defaultuser VARCHAR(40),
    fullcontact VARCHAR(80),
    regserver VARCHAR(20),
    useragent VARCHAR(20),
    lastms INT,
    host VARCHAR(40) DEFAULT 'dynamic',
    type VARCHAR(10) DEFAULT 'friend',
    context VARCHAR(40) DEFAULT 'internal',
    permit VARCHAR(95),
    deny VARCHAR(95),
    secret VARCHAR(40),                -- CAN BE NULL (no password!)
    md5secret VARCHAR(40),
    remotesecret VARCHAR(40),
    transport VARCHAR(10),
    dtmfmode VARCHAR(10),
    directmedia VARCHAR(10) DEFAULT 'no',
    nat VARCHAR(29),
    callgroup VARCHAR(40),
    pickupgroup VARCHAR(40),
    language VARCHAR(40),
    disallow VARCHAR(200) DEFAULT 'all',
    allow VARCHAR(200) DEFAULT 'ulaw,alaw',
    insecure VARCHAR(40),              -- 'invite,port' for no auth
    trustrpid VARCHAR(10),
    progressinband VARCHAR(10),
    promiscredir VARCHAR(10),
    useclientcode VARCHAR(10),
    accountcode VARCHAR(40),
    setvar VARCHAR(200),
    callerid VARCHAR(100),
    amaflags VARCHAR(40),
    callcounter VARCHAR(10),
    busylevel INT,
    allowoverlap VARCHAR(10),
    allowsubscribe VARCHAR(10),
    videosupport VARCHAR(10),
    maxcallbitrate INT,
    rfc2833compensate VARCHAR(10),
    mailbox VARCHAR(40),
    `session-timers` VARCHAR(10),
    `session-expires` INT,
    `session-minse` INT,
    `session-refresher` VARCHAR(10),
    t38pt_usertpsource VARCHAR(40),
    regexten VARCHAR(40),
    fromdomain VARCHAR(40),
    fromuser VARCHAR(40),
    qualify VARCHAR(10) DEFAULT 'yes',
    defaultip VARCHAR(45),
    rtptimeout INT,
    rtpholdtimeout INT,
    sendrpid VARCHAR(10),
    outboundproxy VARCHAR(40),
    callbackextension VARCHAR(40),
    timert1 INT,
    timerb INT,
    qualifyfreq INT,
    constantssrc VARCHAR(10),
    contactpermit VARCHAR(95),
    contactdeny VARCHAR(95),
    usereqphone VARCHAR(10),
    textsupport VARCHAR(10),
    faxdetect VARCHAR(10),
    buggymwi VARCHAR(10),
    auth VARCHAR(40),
    fullname VARCHAR(40),
    trunkname VARCHAR(40),
    cid_number VARCHAR(40),
    callingpres VARCHAR(10),
    mohinterpret VARCHAR(40),
    mohsuggest VARCHAR(40),
    parkinglot VARCHAR(40),
    hasvoicemail VARCHAR(10),
    subscribemwi VARCHAR(10),
    vmexten VARCHAR(40),
    autoframing VARCHAR(10),
    rtpkeepalive INT,
    `call-limit` INT,
    g726nonstandard VARCHAR(10),
    ignoresdpversion VARCHAR(10),
    allowtransfer VARCHAR(10),
    dynamic VARCHAR(10),
    path VARCHAR(256),
    supportpath VARCHAR(10),
    
    INDEX idx_name (name),
    INDEX idx_host (host),
    INDEX idx_ipaddr (ipaddr)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- Extensions Table (if not exists)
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


-- ============================================================
-- Sample Data (тест)
-- ============================================================

-- Sample SIP Peer (NO PASSWORD)
INSERT INTO sippeers (
    name, 
    host, 
    type, 
    context, 
    callerid, 
    disallow, 
    allow, 
    qualify,
    insecure,
    nat
) VALUES (
    '77112233',
    'dynamic',
    'friend',
    'internal',
    ' <77112233>',
    'all',
    'ulaw,alaw',
    'yes',
    'invite,port',  -- No authentication required
    'no'
) ON DUPLICATE KEY UPDATE
    callerid = ' <77112233>';


-- Sample Extension
INSERT INTO extensions (
    context,
    exten,
    priority,
    app,
    appdata
) VALUES (
    'internal',
    '77112233',
    1,
    'Dial',
    'SIP/77112233,30'
) ON DUPLICATE KEY UPDATE
    appdata = 'SIP/77112233,30';
