-- ============================================
-- Migration 002: Create monthly_bills table
-- POSTPAID хэрэглэгчдийн сарын төлбөр
-- ============================================

USE billing_db;

-- monthly_bills хүснэгт үүсгэх
CREATE TABLE IF NOT EXISTS monthly_bills (
    id INT AUTO_INCREMENT PRIMARY KEY,
    phone VARCHAR(20) NOT NULL,
    year INT NOT NULL,
    month INT NOT NULL COMMENT '1-12',
    month_name_mn VARCHAR(50) NOT NULL COMMENT 'Арванхоёрдугаар сар',
    month_name_en VARCHAR(50) NOT NULL COMMENT 'December',
    credit_limit INT NOT NULL DEFAULT 0 COMMENT 'Зөвшөөрөгдсөн хязгаар',
    billed_amount INT NOT NULL DEFAULT 0 COMMENT 'Нэхэмжилсэн дүн',
    paid_amount INT NOT NULL DEFAULT 0 COMMENT 'Төлсөн дүн',
    status ENUM('PAID', 'UNPAID', 'OVERDUE') NOT NULL DEFAULT 'UNPAID',
    due_date DATE NULL COMMENT 'Төлбөр төлөх хугацаа',
    paid_date DATETIME NULL COMMENT 'Төлсөн огноо',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    -- Foreign key
    FOREIGN KEY (phone) REFERENCES users(phone) ON DELETE CASCADE,
    
    -- Indexes
    INDEX idx_phone (phone),
    INDEX idx_year_month (year, month),
    INDEX idx_status (status),
    
    -- Unique constraint: нэг хэрэглэгч, нэг сар, нэг төлбөр
    UNIQUE KEY unique_phone_month (phone, year, month)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Demo POSTPAID хэрэглэгчдэд төлбөрийн түүх үүсгэх
INSERT INTO monthly_bills (phone, year, month, month_name_mn, month_name_en, credit_limit, billed_amount, paid_amount, status, due_date, paid_date)
VALUES
    -- 2024-12 (Одоогийн сар - Төлөөгүй)
    ('77110077', 2024, 12, 'Арванхоёрдугаар сар', 'December', 100000, 1535, 0, 'UNPAID', '2025-01-10', NULL),
    
    -- 2024-11 (Төлсөн)
    ('77110077', 2024, 11, 'Арваннэгдүгээр сар', 'November', 100000, 4250, 4250, 'PAID', '2024-12-10', '2024-12-08 14:30:00'),
    
    -- 2024-10 (Төлсөн)
    ('77110077', 2024, 10, 'Аравдугаар сар', 'October', 100000, 3800, 3800, 'PAID', '2024-11-10', '2024-11-07 09:15:00'),
    
    -- 2024-09 (Төлсөн)
    ('77110077', 2024, 9, 'Есдүгээр сар', 'September', 100000, 2950, 2950, 'PAID', '2024-10-10', '2024-10-09 16:20:00'),
    
    -- 2024-08 (Төлсөн)
    ('77110077', 2024, 8, 'Наймдугаар сар', 'August', 100000, 4100, 4100, 'PAID', '2024-09-10', '2024-09-05 11:45:00'),
    
    -- 2024-07 (Төлсөн)
    ('77110077', 2024, 7, 'Долугаар сар', 'July', 100000, 3200, 3200, 'PAID', '2024-08-10', '2024-08-06 13:00:00')
ON DUPLICATE KEY UPDATE billed_amount = VALUES(billed_amount);

-- Амжилттай!
SELECT '✅ monthly_bills хүснэгт амжилттай үүсгэгдлээ!' AS status;
SELECT COUNT(*) as total_bills FROM monthly_bills;
