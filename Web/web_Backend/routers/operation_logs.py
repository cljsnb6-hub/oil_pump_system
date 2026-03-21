from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from database import get_db
from models import OperationLog
from schemas import OperationLogCreate, OperationLogResponse

router = APIRouter(prefix="/operation-logs", tags=["operation_logs"])

# 获取操作日志
@router.get("", response_model=dict)
def get_operation_logs(
    device_id: Optional[str] = None,
    start_time: Optional[str] = None,
    end_time: Optional[str] = None,
    keyword: Optional[str] = None,
    page: int = 1,
    page_size: int = 10,
    db: Session = Depends(get_db)
):
    try:
        print("GET /operation-logs called")
        query = db.query(OperationLog)
        
        if device_id:
            query = query.filter(OperationLog.device_id == device_id)
        if start_time:
            from datetime import datetime
            try:
                query = query.filter(OperationLog.operation_time >= datetime.fromisoformat(start_time))
            except ValueError:
                pass
        if end_time:
            from datetime import datetime
            try:
                query = query.filter(OperationLog.operation_time <= datetime.fromisoformat(end_time))
            except ValueError:
                pass
        if keyword:
            query = query.filter(OperationLog.action.ilike(f"%{keyword}%"))
        
        # 计算总数
        total = query.count()
        
        # 分页
        offset = (page - 1) * page_size
        logs = query.offset(offset).limit(page_size).all()
        
        # 转换为字典列表，避免序列化问题
        log_items = []
        for log in logs:
            log_items.append({
                "id": log.id,
                "device_id": log.device_id,
                "operator": log.operator,
                "action": log.action,
                "detail": log.detail,
                "operation_time": log.operation_time.isoformat() if log.operation_time else None
            })
        
        print(f"Operation logs found: {len(log_items)}, total: {total}")
        return {"items": log_items, "total": total}
    except Exception as e:
        print(f"Error in get_operation_logs: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )

# 创建操作日志
@router.post("", response_model=OperationLogResponse, status_code=status.HTTP_201_CREATED)
def create_operation_log(log: OperationLogCreate, db: Session = Depends(get_db)):
    print("POST /api/operation-logs called")
    # 创建操作日志
    db_log = OperationLog(**log.model_dump())
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    return db_log

# 删除操作日志
@router.delete("/{log_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_operation_log(log_id: int, db: Session = Depends(get_db)):
    print("DELETE /api/operation-logs/{log_id} called")
    db_log = db.query(OperationLog).filter(OperationLog.id == log_id).first()
    if not db_log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Operation log with id {log_id} not found"
        )
    
    db.delete(db_log)
    db.commit()
    return None