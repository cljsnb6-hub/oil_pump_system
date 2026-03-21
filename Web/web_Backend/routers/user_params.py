from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from database import get_db
from models import UserParam
from schemas import UserParamCreate, UserParamUpdate, UserParamResponse

router = APIRouter(prefix="/user-params", tags=["user_params"])

# 获取用户参数
@router.get("", response_model=List[UserParamResponse])
def get_user_params(device_id: Optional[str] = None, db: Session = Depends(get_db)):
    print("GET /api/user-params called")
    if device_id:
        params = db.query(UserParam).filter(UserParam.device_id == device_id).all()
    else:
        params = db.query(UserParam).all()
    print(f"User params found: {len(params)}")
    return params

# 创建用户参数
@router.post("", response_model=UserParamResponse, status_code=status.HTTP_201_CREATED)
def create_user_param(param: UserParamCreate, db: Session = Depends(get_db)):
    print("POST /api/user-params called")
    # 检查是否已存在该设备的参数
    existing_param = db.query(UserParam).filter(UserParam.device_id == param.device_id).first()
    if existing_param:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"User param for device_id {param.device_id} already exists"
        )
    
    # 创建用户参数
    db_param = UserParam(**param.model_dump())
    db.add(db_param)
    db.commit()
    db.refresh(db_param)
    return db_param

# 更新用户参数
@router.put("", response_model=UserParamResponse)
def update_user_param(device_id: str, param_update: UserParamUpdate, db: Session = Depends(get_db)):
    print("PUT /api/user-params called")
    db_param = db.query(UserParam).filter(UserParam.device_id == device_id).first()
    if not db_param:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User param for device_id {device_id} not found"
        )
    
    # 更新用户参数
    update_data = param_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_param, field, value)
    
    db.commit()
    db.refresh(db_param)
    return db_param

# 删除用户参数
@router.delete("/{param_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user_param(param_id: int, db: Session = Depends(get_db)):
    print("DELETE /api/user-params/{param_id} called")
    db_param = db.query(UserParam).filter(UserParam.id == param_id).first()
    if not db_param:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User param with id {param_id} not found"
        )
    
    db.delete(db_param)
    db.commit()
    return None