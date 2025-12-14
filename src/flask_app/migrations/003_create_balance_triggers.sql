-- ============================================
-- Migration 003: Balance Auto-Update Triggers
-- Дуудлага/SMS хийх бүрд balance автоматаар өөрчлөгдөнө
-- ============================================

USE billing_db;

-- ============================================
-- 1. Call CDR Insert Trigger (Дуудлага дууссан үед)
-- ============================================

DROP TRIGGER IF EXISTS after_call_insert;

DELIMITER $$

CREATE TRIGGER after_call_insert
AFTER INSERT ON call_cdr
FOR EACH ROW
BEGIN
    DECLARE user_type VARCHAR(10);
    
    -- Хэрэглэгчийн төрөл шалгах
    SELECT type INTO user_type FROM users WHERE phone = NEW.src_id LIMIT 1;
    
    IF user_type = 'PREPAID' THEN
        -- PREPAID: Balance-аас хасах
        UPDATE users 
        SET balance = balance - NEW.call_charge
        WHERE phone = NEW.src_id;
        
    ELSEIF user_type = 'POSTPAID' THEN
        -- POSTPAID: Credit limit-аас хасах (одоогийн сарын зарцуулалт)
        -- Balance = Credit Limit - Одоогийн сарын нийт зарцуулалт
        UPDATE users 
        SET balance = credit_limit - (
            SELECT COALESCE(SUM(call_charge), 0) 
            FROM call_cdr 
            WHERE src_id = NEW.src_id 
            AND MONTH(call_date) = MONTH(NOW())
            AND YEAR(call_date) = YEAR(NOW())
        ) - (
            SELECT COALESCE(SUM(sms_charge), 0)
            FROM sms_cdr
            WHERE src_id = NEW.src_id
            AND MONTH(sms_date) = MONTH(NOW())
            AND YEAR(sms_date) = YEAR(NOW())
        )
        WHERE phone = NEW.src_id;
    END IF;
END$$

DELIMITER ;


-- ============================================
-- 2. SMS CDR Insert Trigger (SMS илгээсэн үед)
-- ============================================

DROP TRIGGER IF EXISTS after_sms_insert;

DELIMITER $$

CREATE TRIGGER after_sms_insert
AFTER INSERT ON sms_cdr
FOR EACH ROW
BEGIN
    DECLARE user_type VARCHAR(10);
    
    -- Хэрэглэгчийн төрөл шалгах
    SELECT type INTO user_type FROM users WHERE phone = NEW.src_id LIMIT 1;
    
    IF user_type = 'PREPAID' THEN
        -- PREPAID: Balance-аас хасах
        UPDATE users 
        SET balance = balance - NEW.sms_charge
        WHERE phone = NEW.src_id;
        
    ELSEIF user_type = 'POSTPAID' THEN
        -- POSTPAID: Credit limit-аас хасах
        UPDATE users 
        SET balance = credit_limit - (
            SELECT COALESCE(SUM(call_charge), 0) 
            FROM call_cdr 
            WHERE src_id = NEW.src_id 
            AND MONTH(call_date) = MONTH(NOW())
            AND YEAR(call_date) = YEAR(NOW())
        ) - (
            SELECT COALESCE(SUM(sms_charge), 0)
            FROM sms_cdr
            WHERE src_id = NEW.src_id
            AND MONTH(sms_date) = MONTH(NOW())
            AND YEAR(sms_date) = YEAR(NOW())
        )
        WHERE phone = NEW.src_id;
    END IF;
END$$

DELIMITER ;


-- ============================================
-- 3. Topup Insert Trigger (Цэнэглэлт хийсэн үед)
-- ============================================

DROP TRIGGER IF EXISTS after_topup_insert;

DELIMITER $$

CREATE TRIGGER after_topup_insert
AFTER INSERT ON topup_logs
FOR EACH ROW
BEGIN
    -- PREPAID хэрэглэгчдэд л цэнэглэлт нэмэгдэнэ
    UPDATE users 
    SET balance = balance + NEW.amount
    WHERE phone = NEW.phone AND type = 'PREPAID';
END$$

DELIMITER ;


-- ============================================
-- Triggers амжилттай үүсгэгдлээ!
-- ============================================

SELECT '✅ Balance auto-update triggers үүсгэгдлээ!' AS status;

-- Triggers харуулах
SHOW TRIGGERS WHERE `Trigger` LIKE 'after_%';
