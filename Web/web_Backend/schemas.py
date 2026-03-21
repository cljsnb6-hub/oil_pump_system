from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from models import DeviceStatus, AlarmLevel, AlarmStatus, RunMode

# 设备相关模式
class DeviceBase(BaseModel):
    device_id: str = Field(..., description="设备唯一标识")
    device_name: str = Field(..., description="设备名称")
    location: Optional[str] = Field(None, description="设备位置")

class DeviceCreate(DeviceBase):
    pass

class DeviceUpdate(BaseModel):
    device_name: Optional[str] = None
    location: Optional[str] = None
    status: Optional[str] = None

class DeviceResponse(DeviceBase):
    id: int
    status: str
    create_time: datetime
    update_time: datetime
    
    class Config:
        from_attributes = True

# 报警相关模式
class AlarmBase(BaseModel):
    device_id: str = Field(..., description="关联设备ID")
    alarm_content: str = Field(..., description="报警内容")
    level: AlarmLevel = Field(AlarmLevel.WARNING, description="报警级别")

class AlarmCreate(AlarmBase):
    pass

class AlarmUpdate(BaseModel):
    status: Optional[AlarmStatus] = None
    processor: Optional[str] = None
    process_action: Optional[str] = None
    process_time: Optional[datetime] = None

class AlarmResponse(AlarmBase):
    id: int
    status: AlarmStatus
    alarm_time: datetime
    processor: Optional[str] = None
    process_action: Optional[str] = None
    process_time: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# 用户参数相关模式
class UserParamBase(BaseModel):
    device_id: str = Field(..., description="关联设备ID")
    stroke_freq: int = Field(3, description="冲次设定(次/分钟)")
    stroke_length: float = Field(4.0, description="冲程设定(米)")
    stroke_midpoint: float = Field(3.0, description="冲程中点(米)")
    run_mode: RunMode = Field(RunMode.STANDARD, description="运行模式")
    work_condition: str = Field("condition1", description="工况模式")

class UserParamCreate(UserParamBase):
    pass

class UserParamUpdate(BaseModel):
    stroke_freq: Optional[int] = None
    stroke_length: Optional[float] = None
    stroke_midpoint: Optional[float] = None
    run_mode: Optional[RunMode] = None
    work_condition: Optional[str] = None

class UserParamResponse(UserParamBase):
    id: int
    updated_at: datetime
    
    class Config:
        from_attributes = True

# 操作日志相关模式
class OperationLogBase(BaseModel):
    device_id: Optional[str] = Field(None, description="关联设备ID")
    operator: str = Field(..., description="操作人")
    action: str = Field(..., description="操作类型")
    detail: Optional[str] = Field(None, description="操作详情")

class OperationLogCreate(OperationLogBase):
    pass

class OperationLogResponse(OperationLogBase):
    id: int
    operation_time: datetime
    
    class Config:
        from_attributes = True
