-- 为 operation_logs 表添加日志保留策略：仅保留最近7天数据
-- 1. 确保事件调度器已开启
SET GLOBAL event_scheduler = ON;

-- 2. 创建每日自动清理事件
CREATE EVENT IF NOT EXISTS cleanup_old_operation_logs
ON SCHEDULE EVERY 1 DAY
STARTS CURRENT_TIMESTAMP
DO
    -- 删除 operation_time 早于7天前的记录
    DELETE FROM operation_logs WHERE operation_time < DATE_SUB(NOW(), INTERVAL 7 DAY);

-- 3. （可选）立即执行一次初始清理
-- DELETE FROM operation_logs WHERE operation_time < DATE_SUB(NOW(), INTERVAL 7 DAY);
