from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List, Optional
from database import get_db
from models import Device, UserParam, Alarm
from schemas import DeviceCreate, DeviceUpdate, DeviceResponse

router = APIRouter(prefix="/devices", tags=["devices"])

# 获取所有设备或单个设备
@router.get("", response_model=List[DeviceResponse])
def get_devices(device_id: Optional[str] = None, db: Session = Depends(get_db)):
    print("GET /api/devices called")
    if device_id:
        device = db.query(Device).filter(Device.device_id == device_id).first()
        if not device:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Device with device_id {device_id} not found"
            )
        return [device]
    devices = db.query(Device).all()
    print(f"Devices found: {len(devices)}")
    return devices

# 创建新设备
@router.post("", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED)
def create_device(device: DeviceCreate, db: Session = Depends(get_db)):
    # 检查device_id是否已存在
    existing_device = db.query(Device).filter(Device.device_id == device.device_id).first()
    if existing_device:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Device with device_id {device.device_id} already exists"
        )
    
    # 创建设备
    db_device = Device(**device.model_dump())
    db.add(db_device)
    db.commit()
    db.refresh(db_device)
    
    # 为新设备创建默认用户参数
    default_user_param = UserParam(
        device_id=device.device_id
    )
    db.add(default_user_param)
    db.commit()
    
    return db_device

# 更新设备信息
@router.put("/{device_id}", response_model=DeviceResponse)
def update_device(device_id: str, device_update: DeviceUpdate, db: Session = Depends(get_db)):
    db_device = db.query(Device).filter(Device.device_id == device_id).first()
    if not db_device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device with device_id {device_id} not found"
        )
    
    # 记录更新前的设备信息
    old_device_name = db_device.device_name
    old_status = db_device.status
    
    # 更新设备信息（不允许修改device_id）
    update_data = device_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_device, field, value)
    
    db.commit()
    db.refresh(db_device)
    
    # 记录设备更新操作日志
    from models import OperationLog
    from datetime import datetime
    
    # 构建操作详情
    detail_parts = []
    if 'device_name' in update_data:
        detail_parts.append(f"设备名称从 '{old_device_name}' 更新为 '{update_data['device_name']}'")
    if 'status' in update_data:
        detail_parts.append(f"状态从 '{old_status}' 更新为 '{update_data['status']}'")
    
    detail = "，".join(detail_parts) if detail_parts else "设备信息无变化"
    
    # 创建设备更新日志
    update_log = OperationLog(
        device_id=device_id,
        operator="admin",
        action="更新设备信息",
        detail=detail,
        operation_time=datetime.now()
    )
    db.add(update_log)
    db.commit()
    
    return db_device

# 删除设备
@router.delete("/{device_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_device(device_id: str, db: Session = Depends(get_db)):
    db_device = db.query(Device).filter(Device.device_id == device_id).first()
    if not db_device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device with device_id {device_id} not found"
        )
    
    # 记录设备删除操作日志
    from models import OperationLog
    from datetime import datetime
    
    # 创建设备删除日志
    delete_log = OperationLog(
        device_id=device_id,
        operator="admin",  # 这里可以从认证信息中获取实际操作人
        action="删除设备",
        detail=f"删除设备: {db_device.device_name}",
        operation_time=datetime.now()
    )
    db.add(delete_log)
    
    # 删除设备
    db.delete(db_device)
    db.commit()
    return None
