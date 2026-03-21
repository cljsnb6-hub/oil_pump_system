from sqlalchemy import Column, Integer, String, Float, DateTime, Enum, ForeignKey, Text
from sqlalchemy.sql import func
from database import Base
import enum

# 设备状态枚举
class DeviceStatus(str, enum.Enum):
    RUNNING = "running"
    STOPPED = "stopped"
    FAULT = "fault"

# 报警级别枚举
class AlarmLevel(str, enum.Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"

# 报警状态枚举
class AlarmStatus(str, enum.Enum):
    UNPROCESSED = "unprocessed"
    PROCESSED = "processed"

# 运行模式枚举
class RunMode(str, enum.Enum):
    EMPTY = "empty"
    STANDARD = "standard"
    SMART = "smart"

# 设备模型
class Device(Base):
    __tablename__ = "devices"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    device_id = Column(String(50), unique=True, nullable=False, index=True)
    device_name = Column(String(100), nullable=False)
    location = Column(String(200), nullable=True)
    status = Column(String(20), default="offline")
    create_time = Column(DateTime(timezone=True), server_default=func.now())
    update_time = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

# 报警模型
class Alarm(Base):
    __tablename__ = "alarms"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    device_id = Column(String(50), ForeignKey("devices.device_id", ondelete="CASCADE"), nullable=False, index=True)
    alarm_content = Column(String(500), nullable=False)
    level = Column(Enum(AlarmLevel), default=AlarmLevel.WARNING)
    status = Column(Enum(AlarmStatus), default=AlarmStatus.UNPROCESSED)
    alarm_time = Column(DateTime(timezone=True), server_default=func.now())
    processor = Column(String(100))
    process_action = Column(Text)
    process_time = Column(DateTime)

# 用户参数模型
class UserParam(Base):
    __tablename__ = "user_params"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    device_id = Column(String(50), ForeignKey("devices.device_id", ondelete="CASCADE"), nullable=False, index=True)
    stroke_freq = Column(Integer, default=3)
    stroke_length = Column(Float, default=4.0)
    stroke_midpoint = Column(Float, default=3.0)
    run_mode = Column(Enum(RunMode), default=RunMode.STANDARD)
    work_condition = Column(String(50), default="condition1")
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

# 操作日志模型
class OperationLog(Base):
    __tablename__ = "operation_logs"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    device_id = Column(String(50), nullable=True, index=True, comment='记录操作时的设备ID，即使设备被删除，此记录仍保留')
    operator = Column(String(100), nullable=False)
    action = Column(String(100), nullable=False)
    detail = Column(Text)
    operation_time = Column(DateTime(timezone=True), server_default=func.now())
