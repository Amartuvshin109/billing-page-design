-- OAuth 2.0 Fields нэмэх (Safe Migration - аль хэдийн байвал алгасна)
-- users хүснэгтэд Google OAuth дэмжлэг нэмэх

USE billing_db;

-- Step 1: oauth_provider column шалгаад нэмэх
SET @column_exists = (
    SELECT COUNT(*)
    FROM INFORMATION_SCHEMA.COLUMNS
    WHERE TABLE_SCHEMA = 'billing_db'
      AND TABLE_NAME = 'users'
      AND COLUMN_NAME = 'oauth_provider'
);

SET @sql = IF(@column_exists = 0,
    'ALTER TABLE users ADD COLUMN oauth_provider VARCHAR(20) NULL COMMENT ''OAuth provider: google, facebook, apple'' AFTER created_at',
    'SELECT ''oauth_provider аль хэдийн байна'' AS status'
);
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- Step 2: oauth_id column шалгаад нэмэх
SET @column_exists = (
    SELECT COUNT(*)
    FROM INFORMATION_SCHEMA.COLUMNS
    WHERE TABLE_SCHEMA = 'billing_db'
      AND TABLE_NAME = 'users'
      AND COLUMN_NAME = 'oauth_id'
);

SET @sql = IF(@column_exists = 0,
    'ALTER TABLE users ADD COLUMN oauth_id VARCHAR(255) NULL COMMENT ''OAuth user ID from provider'' AFTER oauth_provider',
    'SELECT ''oauth_id аль хэдийн байна'' AS status'
);
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- Step 3: avatar_url column шалгаад нэмэх
SET @column_exists = (
    SELECT COUNT(*)
    FROM INFORMATION_SCHEMA.COLUMNS
    WHERE TABLE_SCHEMA = 'billing_db'
      AND TABLE_NAME = 'users'
      AND COLUMN_NAME = 'avatar_url'
);

SET @sql = IF(@column_exists = 0,
    'ALTER TABLE users ADD COLUMN avatar_url VARCHAR(500) NULL COMMENT ''User profile picture URL'' AFTER oauth_id',
    'SELECT ''avatar_url аль хэдийн байна'' AS status'
);
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- Step 4: Indexes шалгаад нэмэх
SET @index_exists = (
    SELECT COUNT(*)
    FROM INFORMATION_SCHEMA.STATISTICS
    WHERE TABLE_SCHEMA = 'billing_db'
      AND TABLE_NAME = 'users'
      AND INDEX_NAME = 'idx_oauth_provider'
);

SET @sql = IF(@index_exists = 0,
    'ALTER TABLE users ADD INDEX idx_oauth_provider (oauth_provider)',
    'SELECT ''idx_oauth_provider аль хэдийн байна'' AS status'
);
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @index_exists = (
    SELECT COUNT(*)
    FROM INFORMATION_SCHEMA.STATISTICS
    WHERE TABLE_SCHEMA = 'billing_db'
      AND TABLE_NAME = 'users'
      AND INDEX_NAME = 'idx_oauth_id'
);

SET @sql = IF(@index_exists = 0,
    'ALTER TABLE users ADD INDEX idx_oauth_id (oauth_id)',
    'SELECT ''idx_oauth_id аль хэдийн байна'' AS status'
);
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- Эцсийн шалгалт - бүх OAuth талбарууд байгаа эсэх
SELECT 
    COLUMN_NAME,
    COLUMN_TYPE,
    IS_NULLABLE,
    COLUMN_KEY,
    COLUMN_COMMENT
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_SCHEMA = 'billing_db'
  AND TABLE_NAME = 'users'
  AND COLUMN_NAME IN ('oauth_provider', 'oauth_id', 'avatar_url')
ORDER BY ORDINAL_POSITION;

-- Success message
SELECT '✅ OAuth fields migration бэлэн!' AS status;
