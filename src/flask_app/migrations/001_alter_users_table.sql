-- ============================================
-- Migration 001: Alter users table
-- Нэр, имэйл, данс ID багана нэмэх
-- ============================================

USE billing_db;

-- Шинэ баганууд нэмэх
ALTER TABLE users 
ADD COLUMN name VARCHAR(100) NULL AFTER phone,
ADD COLUMN email VARCHAR(100) NULL AFTER name,
ADD COLUMN account_id VARCHAR(50) NULL AFTER email;

-- Account ID автомат үүсгэх index нэмэх (optional)
ALTER TABLE users 
ADD INDEX idx_account_id (account_id),
ADD INDEX idx_email (email);

-- Одоо байгаа хэрэглэгчдэд default утга өгөх
UPDATE users SET account_id = CONCAT('AST-2024-', LPAD(id, 4, '0')) WHERE account_id IS NULL;
UPDATE users SET name = 'User' WHERE name IS NULL;
UPDATE users SET email = CONCAT(phone, '@asterisk.mn') WHERE email IS NULL;

-- Account ID unique болгох
ALTER TABLE users 
ADD UNIQUE INDEX idx_account_id_unique (account_id);

-- Амжилттай!
SELECT '✅ users хүснэгт амжилттай засварлагдлаа!' AS status;
