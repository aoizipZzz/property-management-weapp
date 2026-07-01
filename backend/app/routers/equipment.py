from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from typing import List
from app.database import get_db
from app.models.equipment import Equipment, MaintenancePlan, MaintenanceRecord
from app.models.user import User
from app.schemas.equipment import EquipmentCreate, EquipmentUpdate, EquipmentOut, MaintenanceRecordOut
from app.utils.dependencies import get_current_active_user, get_user_project_ids
from datetime import datetime

router = APIRouter(prefix="/api/v1/equipment", tags=["设备设施"])


@router.get("", response_model=List[EquipmentOut])
def list_equipment(
    project_id: int = Query(None),
    category: str = Query(None),
    status: str = Query(None),
    keyword: str = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    查询设备列表
    
    参数:
        project_id: 按项目筛选
        category: 按设备类别筛选
        status: 按状态筛选
        keyword: 设备名称或编码关键字
        
    返回:
        设备列表（已排除已删除设备）
    """
    try:
        allowed_ids = get_user_project_ids(current_user, db)
        query = db.query(Equipment).filter(Equipment.is_deleted == 0)
        if current_user.role_id != 1:
            query = query.filter(Equipment.project_id.in_(allowed_ids))
        if project_id:
            query = query.filter(Equipment.project_id == project_id)
        if category:
            query = query.filter(Equipment.category == category)
        if status:
            query = query.filter(Equipment.status == status)
        if keyword:
            query = query.filter(Equipment.name.contains(keyword) | Equipment.code.contains(keyword))
        items = query.order_by(Equipment.created_at.desc()).all()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"查询设备列表失败: {str(e)}")
    
    return items


@router.post("", response_model=EquipmentOut)
def create_equipment(
    data: EquipmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    创建设备
    
    参数:
        data: 设备创建信息
        
    返回:
        创建成功的设备信息
    """
    allowed_ids = get_user_project_ids(current_user, db)
    if data.project_id not in allowed_ids:
        raise HTTPException(status_code=403, detail="无权操作")
    
    eq = Equipment(**data.model_dump())
    
    try:
        db.add(eq)
        db.commit()
        db.refresh(eq)
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"创建设备失败: {str(e)}")
    
    return eq


@router.get("/{eq_id}", response_model=EquipmentOut)
def get_equipment(
    eq_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    查询单个设备详情
    
    参数:
        eq_id: 设备ID
        
    返回:
        设备详情
    """
    try:
        eq = db.query(Equipment).filter(Equipment.id == eq_id, Equipment.is_deleted == 0).first()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    if not eq:
        raise HTTPException(status_code=404, detail="设备不存在")
    
    return eq


@router.put("/{eq_id}", response_model=EquipmentOut)
def update_equipment(
    eq_id: int,
    data: EquipmentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    更新设备信息
    
    参数:
        eq_id: 设备ID
        data: 设备更新信息
        
    返回:
        更新后的设备信息
    """
    try:
        eq = db.query(Equipment).filter(Equipment.id == eq_id, Equipment.is_deleted == 0).first()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    if not eq:
        raise HTTPException(status_code=404, detail="设备不存在")
    
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(eq, field, value)
    
    try:
        db.commit()
        db.refresh(eq)
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"更新设备失败: {str(e)}")
    
    return eq


@router.delete("/{eq_id}")
def delete_equipment(
    eq_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    软删除设备
    
    参数:
        eq_id: 设备ID
        
    返回:
        删除成功提示
    """
    try:
        eq = db.query(Equipment).filter(Equipment.id == eq_id, Equipment.is_deleted == 0).first()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    if not eq:
        raise HTTPException(status_code=404, detail="设备不存在")
    
    eq.is_deleted = 1
    
    try:
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"删除设备失败: {str(e)}")
    
    return {"msg": "删除成功"}


@router.get("/{eq_id}/maintenance-records", response_model=List[MaintenanceRecordOut])
def get_maintenance_records(
    eq_id: int,
    db: Session = Depends(get_db)
):
    """
    查询设备的维保记录
    
    参数:
        eq_id: 设备ID
        
    返回:
        维保记录列表（按时间倒序）
    """
    try:
        records = db.query(MaintenanceRecord).filter(
            MaintenanceRecord.equipment_id == eq_id
        ).order_by(MaintenanceRecord.created_at.desc()).all()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"查询维保记录失败: {str(e)}")
    
    return records
