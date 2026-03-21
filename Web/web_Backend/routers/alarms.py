from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from database import get_db
from models import Alarm
from schemas import AlarmCreate, AlarmUpdate, AlarmResponse

router = APIRouter(prefix="/alarms", tags=["alarms"])

# 获取报警记录
@router.get("", response_model=List[AlarmResponse])
def get_alarms(device_id: Optional[str] = None, level: Optional[str] = None, status: Optional[str] = None, db: Session = Depends(get_db)):
    try:
        print("GET /alarms called")
        query = db.query(Alarm)
        
        if device_id:
            query = query.filter(Alarm.device_id == device_id)
        if level:
            query = query.filter(Alarm.level == level)
        if status:
            query = query.filter(Alarm.status == status)
        
        alarms = query.all()
        print(f"Alarms found: {len(alarms)}")
        return alarms
    except Exception as e:
        print(f"Error in get_alarms: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )

# 创建报警记录
@router.post("", response_model=AlarmResponse, status_code=status.HTTP_201_CREATED)
def create_alarm(alarm: AlarmCreate, db: Session = Depends(get_db)):
    print("POST /api/alarms called")
    # 创建设备
    db_alarm = Alarm(**alarm.model_dump())
    db.add(db_alarm)
    db.commit()
    db.refresh(db_alarm)
    return db_alarm

# 更新报警记录
@router.put("/{alarm_id}", response_model=AlarmResponse)
def update_alarm(alarm_id: int, alarm_update: AlarmUpdate, db: Session = Depends(get_db)):
    print("PUT /api/alarms/{alarm_id} called")
    db_alarm = db.query(Alarm).filter(Alarm.id == alarm_id).first()
    if not db_alarm:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Alarm with id {alarm_id} not found"
        )
    
    # 更新报警信息
    update_data = alarm_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_alarm, field, value)
    
    db.commit()
    db.refresh(db_alarm)
    return db_alarm

# 删除报警记录
@router.delete("/{alarm_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_alarm(alarm_id: int, db: Session = Depends(get_db)):
    print("DELETE /api/alarms/{alarm_id} called")
    db_alarm = db.query(Alarm).filter(Alarm.id == alarm_id).first()
    if not db_alarm:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Alarm with id {alarm_id} not found"
        )
    
    db.delete(db_alarm)
    db.commit()
    return None