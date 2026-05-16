-- ============================================================
-- 宝贝家庭亲子展示平台 - 数据库初始化脚本
-- ============================================================

CREATE DATABASE IF NOT EXISTS homebaby DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE homebaby;

-- ----------------------------------------------------------
-- 1. 儿童档案
-- ----------------------------------------------------------
CREATE TABLE IF NOT EXISTS children (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(50) NOT NULL COMMENT '昵称',
    avatar      VARCHAR(255) DEFAULT NULL COMMENT '头像URL',
    gender      ENUM('boy','girl','other') DEFAULT 'other',
    birthday    DATE DEFAULT NULL,
    points      INT DEFAULT 0 COMMENT '累计积分',
    badge       VARCHAR(100) DEFAULT NULL COMMENT '当前称号',
    is_active   TINYINT(1) DEFAULT 1,
    sort_order  INT DEFAULT 0,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at  DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ----------------------------------------------------------
-- 2. 好习惯
-- ----------------------------------------------------------
CREATE TABLE IF NOT EXISTS good_habits (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    child_id        INT NOT NULL,
    title           VARCHAR(50) NOT NULL COMMENT '习惯名称(≤10字)',
    description     VARCHAR(200) DEFAULT NULL COMMENT '补充说明',
    icon_url        VARCHAR(255) DEFAULT NULL COMMENT '简笔画URL',
    emoji           VARCHAR(10) DEFAULT 'star' COMMENT '备用emoji',
    sort_order      INT DEFAULT 0,
    is_active       TINYINT(1) DEFAULT 1,
    -- 统计字段
    total_days      INT DEFAULT 0 COMMENT '累计完成天数',
    streak_days     INT DEFAULT 0 COMMENT '连续完成天数',
    max_streak      INT DEFAULT 0 COMMENT '最长连续',
    -- 完成状态（每日重置）
    completed_today TINYINT(1) DEFAULT 0,
    completed_at    DATETIME DEFAULT NULL,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (child_id) REFERENCES children(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ----------------------------------------------------------
-- 3. 坏习惯
-- ----------------------------------------------------------
CREATE TABLE IF NOT EXISTS bad_habits (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    child_id        INT NOT NULL,
    title           VARCHAR(50) NOT NULL COMMENT '习惯名称(≤10字)',
    description     VARCHAR(200) DEFAULT NULL,
    icon_url        VARCHAR(255) DEFAULT NULL,
    emoji           VARCHAR(10) DEFAULT 'sad',
    sort_order      INT DEFAULT 0,
    is_active       TINYINT(1) DEFAULT 1,
    -- 统计
    clean_days      INT DEFAULT 0 COMMENT '连续未出现天数',
    max_clean_days  INT DEFAULT 0 COMMENT '最长未出现天数',
    is_conquered    TINYINT(1) DEFAULT 0 COMMENT '已改正标记',
    conquered_at    DATETIME DEFAULT NULL,
    -- 每日检出
    occurred_today  TINYINT(1) DEFAULT 0 COMMENT '今天出现了吗',
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (child_id) REFERENCES children(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ----------------------------------------------------------
-- 4. 待办事项
-- ----------------------------------------------------------
CREATE TABLE IF NOT EXISTS todos (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    child_id        INT NOT NULL,
    title           VARCHAR(50) NOT NULL COMMENT '任务名(≤12字)',
    description     VARCHAR(200) DEFAULT NULL,
    icon_url        VARCHAR(255) DEFAULT NULL,
    emoji           VARCHAR(10) DEFAULT 'list',
    deadline_label  VARCHAR(50) DEFAULT NULL COMMENT '截止时间文字(如"饭前""睡前")',
    sort_order      INT DEFAULT 0,
    is_active       TINYINT(1) DEFAULT 1,
    -- 状态
    status          ENUM('pending','in_progress','completed') DEFAULT 'pending',
    completed_at    DATETIME DEFAULT NULL,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (child_id) REFERENCES children(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ----------------------------------------------------------
-- 5. 愿望清单
-- ----------------------------------------------------------
CREATE TABLE IF NOT EXISTS wishes (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    child_id        INT NOT NULL,
    title           VARCHAR(50) NOT NULL COMMENT '愿望名(≤10字)',
    description     VARCHAR(200) DEFAULT NULL,
    icon_url        VARCHAR(255) DEFAULT NULL,
    emoji           VARCHAR(10) DEFAULT 'gift',
    sort_order      INT DEFAULT 0,
    is_active       TINYINT(1) DEFAULT 1,
    -- 状态
    status          ENUM('pending','ready','fulfilled','expired') DEFAULT 'pending',
    fulfilled_at    DATETIME DEFAULT NULL,
    -- 进度
    requirement_desc VARCHAR(200) DEFAULT NULL COMMENT '前置要求说明(≤15字)',
    requirement_total INT DEFAULT 0 COMMENT '前置要求总数',
    requirement_done  INT DEFAULT 0 COMMENT '已完成前置数',
    -- 有效期
    valid_until     DATE DEFAULT NULL,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (child_id) REFERENCES children(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ----------------------------------------------------------
-- 6. 愿望前置要求详情
-- ----------------------------------------------------------
CREATE TABLE IF NOT EXISTS wish_requirements (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    wish_id         INT NOT NULL,
    type            ENUM('good_habit','bad_habit','todo','points','custom') NOT NULL,
    ref_id          INT DEFAULT NULL COMMENT '关联的好习惯/待办ID',
    target_count    INT DEFAULT 1 COMMENT '目标次数/天数',
    current_count   INT DEFAULT 0 COMMENT '当前完成数',
    description     VARCHAR(100) NOT NULL,
    is_done         TINYINT(1) DEFAULT 0,
    FOREIGN KEY (wish_id) REFERENCES wishes(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ----------------------------------------------------------
-- 7. 每日日志（习惯完成记录）
-- ----------------------------------------------------------
CREATE TABLE IF NOT EXISTS daily_logs (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    child_id    INT NOT NULL,
    log_date    DATE NOT NULL,
    habit_type  ENUM('good','bad','todo','wish') NOT NULL,
    ref_id      INT NOT NULL COMMENT '关联条目ID',
    action      VARCHAR(50) NOT NULL COMMENT '动作描述',
    points      INT DEFAULT 0,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_child_date (child_id, log_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ----------------------------------------------------------
-- 8. 积分奖励规则
-- ----------------------------------------------------------
CREATE TABLE IF NOT EXISTS reward_rules (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    points_cost INT NOT NULL COMMENT '所需积分',
    description VARCHAR(200) DEFAULT NULL,
    icon_url    VARCHAR(255) DEFAULT NULL,
    emoji       VARCHAR(10) DEFAULT 'gift',
    is_active   TINYINT(1) DEFAULT 1,
    sort_order  INT DEFAULT 0,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ----------------------------------------------------------
-- 9. 成就称号
-- ----------------------------------------------------------
CREATE TABLE IF NOT EXISTS achievements (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    child_id        INT NOT NULL,
    title           VARCHAR(100) NOT NULL COMMENT '称号名称',
    description     VARCHAR(200) DEFAULT NULL,
    achieved_at     DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (child_id) REFERENCES children(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ----------------------------------------------------------
-- 10. 简笔画素材库
-- ----------------------------------------------------------
CREATE TABLE IF NOT EXISTS illustrations (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    keyword     VARCHAR(100) NOT NULL COMMENT '搜索关键词',
    prompt      TEXT COMMENT 'AI生成时的提示词',
    image_url   VARCHAR(500) NOT NULL COMMENT '图片URL',
    source      ENUM('ai','manual','emoji') DEFAULT 'ai',
    width       INT DEFAULT NULL,
    height      INT DEFAULT NULL,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_keyword (keyword)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================
-- 初始化数据：默认儿童
-- ============================================================
INSERT INTO children (name, avatar, gender, sort_order) VALUES
('未未', NULL, 'girl', 1)
ON DUPLICATE KEY UPDATE name=name;

-- ============================================================
-- 积分规则（硬编码到应用层，这里备查）
-- 完成一个好习惯：+1分
-- 完成一个待办事项：+1分
-- 改正一个坏习惯（连续7天未出现）：+5分
-- ============================================================
