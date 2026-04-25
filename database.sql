-- =====================================================
-- نظام ذكي للكشف المبكر عن الهجمات السيبرانية
-- AI-Powered Intrusion Detection & Response System
-- Database Schema for MySQL / phpMyAdmin
-- =====================================================

CREATE DATABASE IF NOT EXISTS cyber_ids CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE cyber_ids;

-- =====================================================
-- 1. جدول المستخدمين (Users)
-- =====================================================
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(200),
    email VARCHAR(200),
    role ENUM('admin', 'analyst', 'viewer') DEFAULT 'viewer',
    is_active TINYINT(1) DEFAULT 1,
    last_login DATETIME,
    login_attempts INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- Default admin user (password: admin123)
INSERT INTO users (username, password_hash, full_name, email, role) VALUES 
('admin', '$2b$12$LJ3m4ys3Lk0TSwMBfuCsLejZLVGnq8MnE9u5.VpREjMFWosvHKfS2', 'مدير النظام', 'admin@cyberids.local', 'admin');

-- =====================================================
-- 2. جدول الجلسات (Sessions)
-- =====================================================
CREATE TABLE IF NOT EXISTS sessions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    session_token VARCHAR(255) NOT NULL UNIQUE,
    ip_address VARCHAR(45),
    user_agent TEXT,
    is_active TINYINT(1) DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at DATETIME,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- =====================================================
-- 3. جدول إعدادات النظام (System Config)
-- =====================================================
CREATE TABLE IF NOT EXISTS system_config (
    id INT AUTO_INCREMENT PRIMARY KEY,
    config_key VARCHAR(100) NOT NULL UNIQUE,
    config_value TEXT,
    description_ar VARCHAR(255),
    description_en VARCHAR(255),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB;

INSERT INTO system_config (config_key, config_value, description_ar, description_en) VALUES
('monitoring_status', 'stopped', 'حالة المراقبة', 'Monitoring Status'),
('auto_block', 'enabled', 'الحظر التلقائي', 'Auto Block'),
('alert_email', 'admin@cyberids.local', 'بريد التنبيهات', 'Alert Email'),
('max_threats_per_page', '50', 'عدد التهديدات في الصفحة', 'Threats Per Page'),
('soc_mode', 'active', 'وضع مركز العمليات', 'SOC Mode');

-- =====================================================
-- 4. جدول أنواع الهجمات (Attack Types)
-- =====================================================
CREATE TABLE IF NOT EXISTS attack_types (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name_en VARCHAR(100) NOT NULL,
    name_ar VARCHAR(100) NOT NULL,
    description_en TEXT,
    description_ar TEXT,
    severity ENUM('critical', 'high', 'medium', 'low') DEFAULT 'medium',
    color_code VARCHAR(7) DEFAULT '#ff3366',
    icon VARCHAR(50) DEFAULT 'fa-shield-alt'
) ENGINE=InnoDB;

INSERT INTO attack_types (name_en, name_ar, description_en, description_ar, severity, color_code, icon) VALUES
('DoS/DDoS', 'هجوم حجب الخدمة', 'Denial of Service attack flooding the network', 'هجوم إغراق الشبكة لإيقاف الخدمة', 'critical', '#ff0040', 'fa-bomb'),
('SQL Injection', 'حقن SQL', 'Injecting malicious SQL queries into inputs', 'حقن استعلامات SQL خبيثة في المدخلات', 'critical', '#ff3366', 'fa-database'),
('Port Scan', 'مسح المنافذ', 'Scanning open ports to find vulnerabilities', 'مسح المنافذ المفتوحة للبحث عن ثغرات', 'medium', '#ffaa00', 'fa-search'),
('Phishing', 'التصيد الاحتيالي', 'Fraudulent attempts to steal credentials', 'محاولات احتيالية لسرقة بيانات الاعتماد', 'high', '#ff6600', 'fa-fish'),
('XSS', 'البرمجة عبر المواقع', 'Cross-Site Scripting injection attacks', 'هجمات حقن البرمجيات عبر المواقع', 'high', '#cc00ff', 'fa-code'),
('Brute Force', 'القوة الغاشمة', 'Repeated login attempts to guess passwords', 'محاولات تسجيل دخول متكررة لتخمين كلمات المرور', 'high', '#ff4444', 'fa-key'),
('Malware', 'برمجيات خبيثة', 'Malicious software distribution or execution', 'توزيع أو تنفيذ برمجيات ضارة', 'critical', '#990000', 'fa-virus'),
('Command Injection', 'حقن الأوامر', 'Injecting OS commands through application', 'حقن أوامر نظام التشغيل عبر التطبيق', 'critical', '#ff0066', 'fa-terminal');

-- =====================================================
-- 5. جدول التهديدات المكتشفة (Threats)
-- =====================================================
CREATE TABLE IF NOT EXISTS threats (
    id INT AUTO_INCREMENT PRIMARY KEY,
    source_ip VARCHAR(45) NOT NULL,
    destination_ip VARCHAR(45),
    source_port INT,
    destination_port INT,
    protocol VARCHAR(20),
    attack_type_id INT,
    severity ENUM('critical', 'high', 'medium', 'low') DEFAULT 'medium',
    confidence DECIMAL(5,2) DEFAULT 0.00,
    description TEXT,
    raw_data TEXT,
    status ENUM('active', 'blocked', 'resolved', 'investigating') DEFAULT 'active',
    detected_by ENUM('isolation_forest', 'xgboost', 'rule_based', 'ai_model', 'rate_based', 'manual') DEFAULT 'rule_based',
    response_action VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved_at DATETIME,
    FOREIGN KEY (attack_type_id) REFERENCES attack_types(id)
) ENGINE=InnoDB;

-- =====================================================
-- 6. جدول العناوين المحظورة (Blocked IPs)
-- =====================================================
CREATE TABLE IF NOT EXISTS blocked_ips (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ip_address VARCHAR(45) NOT NULL,
    reason TEXT,
    blocked_by ENUM('auto', 'manual', 'system_auto') DEFAULT 'auto',
    threat_id INT,
    is_active TINYINT(1) DEFAULT 1,
    blocked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at DATETIME,
    FOREIGN KEY (threat_id) REFERENCES threats(id)
) ENGINE=InnoDB;

-- =====================================================
-- 7. جدول سجلات الحمولات (Payload Logs)
-- =====================================================
CREATE TABLE IF NOT EXISTS payload_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    source_ip VARCHAR(45),
    payload_type ENUM('sql_injection', 'xss', 'command_injection', 'other') DEFAULT 'other',
    payload_content TEXT NOT NULL,
    risk_score DECIMAL(5,2) DEFAULT 0.00,
    is_malicious TINYINT(1) DEFAULT 0,
    detection_details TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- =====================================================
-- 8. جدول فحص الملفات (File Scans)
-- =====================================================
CREATE TABLE IF NOT EXISTS file_scans (
    id INT AUTO_INCREMENT PRIMARY KEY,
    filename VARCHAR(255) NOT NULL,
    file_extension VARCHAR(20),
    file_size BIGINT,
    mime_type VARCHAR(100),
    is_malicious TINYINT(1) DEFAULT 0,
    risk_score DECIMAL(5,2) DEFAULT 0.00,
    scan_details TEXT,
    scanned_by VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- =====================================================
-- 9. جدول فحص الروابط (Link Scans)
-- =====================================================
CREATE TABLE IF NOT EXISTS link_scans (
    id INT AUTO_INCREMENT PRIMARY KEY,
    url TEXT NOT NULL,
    domain VARCHAR(255),
    is_phishing TINYINT(1) DEFAULT 0,
    risk_score DECIMAL(5,2) DEFAULT 0.00,
    scan_details TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- =====================================================
-- 10. جدول حوادث مركز العمليات (SOC Incidents)
-- =====================================================
CREATE TABLE IF NOT EXISTS soc_incidents (
    id INT AUTO_INCREMENT PRIMARY KEY,
    incident_title VARCHAR(255) NOT NULL,
    incident_description TEXT,
    severity ENUM('critical', 'high', 'medium', 'low') DEFAULT 'medium',
    status ENUM('open', 'investigating', 'contained', 'resolved', 'closed') DEFAULT 'open',
    assigned_to VARCHAR(100),
    assigned_role ENUM('manager', 'advanced_analyst', 'operations_monitor') DEFAULT 'operations_monitor',
    threat_id INT,
    response_actions TEXT,
    timeline TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    resolved_at DATETIME,
    FOREIGN KEY (threat_id) REFERENCES threats(id)
) ENGINE=InnoDB;

-- =====================================================
-- 11. جدول سجلات مراقب الشبكة (Network Monitor Logs)
-- =====================================================
CREATE TABLE IF NOT EXISTS network_monitor_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    source_ip VARCHAR(45),
    destination_ip VARCHAR(45),
    protocol VARCHAR(20),
    packet_size INT,
    threat_type VARCHAR(100),
    action_taken VARCHAR(50) DEFAULT 'detected',
    confidence DECIMAL(5,2) DEFAULT 0.00,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- =====================================================
-- إضافة فهارس لتحسين الأداء
-- =====================================================
CREATE INDEX idx_threats_source_ip ON threats(source_ip);
CREATE INDEX idx_threats_severity ON threats(severity);
CREATE INDEX idx_threats_created ON threats(created_at);
CREATE INDEX idx_threats_status ON threats(status);
CREATE INDEX idx_blocked_ips_ip ON blocked_ips(ip_address);
CREATE INDEX idx_payload_logs_type ON payload_logs(payload_type);
CREATE INDEX idx_soc_incidents_status ON soc_incidents(status);
CREATE INDEX idx_soc_incidents_severity ON soc_incidents(severity);
CREATE INDEX idx_network_monitor_logs_created ON network_monitor_logs(created_at);
CREATE INDEX idx_network_monitor_logs_ip ON network_monitor_logs(source_ip);

-- =====================================================
-- إدخال بيانات تجريبية للتهديدات
-- =====================================================
INSERT INTO threats (source_ip, destination_ip, source_port, destination_port, protocol, attack_type_id, severity, confidence, description, status, detected_by) VALUES
('192.168.1.105', '10.0.0.1', 54321, 80, 'TCP', 1, 'critical', 95.50, 'DDoS attack detected - SYN flood from multiple sources', 'blocked', 'xgboost'),
('10.0.0.50', '10.0.0.1', 43210, 3306, 'TCP', 2, 'critical', 98.20, 'SQL Injection attempt: UNION SELECT on login form', 'blocked', 'rule_based'),
('172.16.0.22', '10.0.0.1', 0, 0, 'TCP', 3, 'medium', 72.30, 'Sequential port scan detected on ports 1-1024', 'resolved', 'isolation_forest'),
('192.168.1.200', '10.0.0.1', 38901, 443, 'HTTPS', 4, 'high', 88.70, 'Phishing URL detected in HTTP request payload', 'active', 'xgboost'),
('10.0.0.75', '10.0.0.1', 55123, 80, 'TCP', 5, 'high', 91.40, 'XSS payload detected in form submission', 'blocked', 'rule_based'),
('192.168.1.150', '10.0.0.1', 0, 22, 'TCP', 6, 'high', 85.60, 'Brute force SSH login - 500+ attempts in 10 minutes', 'blocked', 'xgboost'),
('172.16.0.45', '10.0.0.1', 49876, 80, 'TCP', 7, 'critical', 94.10, 'Malware signature detected in uploaded file', 'investigating', 'isolation_forest'),
('10.0.0.90', '10.0.0.1', 41234, 80, 'TCP', 8, 'critical', 96.80, 'OS command injection via web application parameter', 'blocked', 'rule_based');

-- =====================================================
-- إدخال بيانات SOC تجريبية
-- =====================================================
INSERT INTO soc_incidents (incident_title, incident_description, severity, status, assigned_to, assigned_role, threat_id, response_actions) VALUES
('هجوم DDoS على الخادم الرئيسي', 'تم اكتشاف هجوم حجب خدمة من عناوين متعددة', 'critical', 'contained', 'محمد أحمد', 'manager', 1, 'تم حظر العناوين المصدرية وتفعيل حماية DDoS'),
('محاولة حقن SQL', 'محاولة حقن SQL في صفحة تسجيل الدخول', 'critical', 'resolved', 'سارة خالد', 'advanced_analyst', 2, 'تم حظر IP وتحديث قواعد WAF'),
('مسح منافذ مشبوه', 'تم اكتشاف مسح منافذ متسلسل', 'medium', 'closed', 'أحمد علي', 'operations_monitor', 3, 'تم مراقبة المصدر وإضافته لقائمة المراقبة');
