-- 设备表
CREATE TABLE IF NOT EXISTS devices (
    id INT AUTO_INCREMENT PRIMARY KEY,
    device_id VARCHAR(50) UNIQUE NOT NULL COMMENT '设备唯一标识',
    device_name VARCHAR(100) NOT NULL COMMENT '设备名称',
    status VARCHAR(20) DEFAULT 'offline' COMMENT '运行状态',
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
);

-- 报警记录表
CREATE TABLE IF NOT EXISTS alarms (
    id INT AUTO_INCREMENT PRIMARY KEY,
    device_id VARCHAR(50) NOT NULL COMMENT '关联设备ID',
    alarm_content VARCHAR(500) NOT NULL COMMENT '报警内容',
    level ENUM('info', 'warning', 'error') DEFAULT 'warning' COMMENT '报警级别',
    status ENUM('unprocessed', 'processed') DEFAULT 'unprocessed' COMMENT '处理状态',
    alarm_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '报警时间',
    processor VARCHAR(100) COMMENT '处理人',
    process_action TEXT COMMENT '处理操作',
    process_time TIMESTAMP NULL COMMENT '处理时间',
    FOREIGN KEY (device_id) REFERENCES devices(device_id) ON DELETE CASCADE
);

-- 用户参数表
CREATE TABLE IF NOT EXISTS user_params (
    id INT AUTO_INCREMENT PRIMARY KEY,
    device_id VARCHAR(50) NOT NULL COMMENT '关联设备ID',
    stroke_freq INT DEFAULT 3 COMMENT '冲次设定(次/分钟)',
    stroke_length DECIMAL(5,2) DEFAULT 4.0 COMMENT '冲程设定(米)',
    stroke_midpoint DECIMAL(5,2) DEFAULT 3.0 COMMENT '冲程中点(米)',
    run_mode ENUM('empty', 'standard', 'smart') DEFAULT 'standard' COMMENT '运行模式',
    work_condition VARCHAR(50) DEFAULT 'condition1' COMMENT '工况模式',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (device_id) REFERENCES devices(device_id) ON DELETE CASCADE
);

-- 操作日志表
CREATE TABLE IF NOT EXISTS operation_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    device_id VARCHAR(50) NOT NULL COMMENT '关联设备ID',
    operator VARCHAR(100) NOT NULL COMMENT '操作人',
    action VARCHAR(100) NOT NULL COMMENT '操作类型',
    detail TEXT COMMENT '操作详情',
    operation_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '操作时间',
    FOREIGN KEY (device_id) REFERENCES devices(device_id) ON DELETE CASCADE
);
