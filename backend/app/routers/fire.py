from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from typing import List
from app.database import get_db
from app.models.fire import FireFacility, FireDrill
from app.models.user import User
from app.schemas.fire import (
    FireFacilityCreate, FireFacilityUpdate, FireFacilityOut,
    FireDrillCreate, FireDrillUpdate, FireDrillOut,
)
from app.utils.dependencies import get_current_active_user, get_user_project_ids

router = APIRouter(prefix="/api/v1/fire", tags=["消防管理"])


# ========== 消防设施 ==========

@router.get("/facilities", response_model=List[FireFacilityOut])
def list_facilities(
    project_id: int = Query(None),
    facility_type: str = Query(None),
    status: str = Query(None),
    keyword: str = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    查询消防设施列表
    
    参数:
        project_id: 按项目筛选
        facility_type: 按设施类型筛选
        status: 按状态筛选
        keyword: 设施名称关键字
        
    返回:
        消防设施列表（已排除已删除记录）
    """
    try:
        allowed_ids = get_user_project_ids(current_user, db)
        query = db.query(FireFacility).filter(
            FireFacility.is_deleted == 0,
            FireFacility.project_id.in_(allowed_ids)
        )
        if project_id:
            query = query.filter(FireFacility.project_id == project_id)
        if facility_type:
            query = query.filter(FireFacility.facility_type == facility_type)
        if status:
            query = query.filter(FireFacility.status == status)
        if keyword:
            query = query.filter(FireFacility.name.contains(keyword))
        items = query.order_by(FireFacility.created_at.desc()).all()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"查询消防设施列表失败: {str(e)}")
    
    return items


@router.post("/facilities", response_model=FireFacilityOut)
def create_facility(
    data: FireFacilityCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    创建消防设施
    
    参数:
        data: 消防设施创建信息
        
    返回:
        创建成功的消防设施信息
    """
    allowed_ids = get_user_project_ids(current_user, db)
    if data.project_id not in allowed_ids:
        raise HTTPException(status_code=403, detail="无权在该项目下创建设施")
    
    facility = FireFacility(**data.model_dump())
    
    try:
        db.add(facility)
        db.commit()
        db.refresh(facility)
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"创建消防设施失败: {str(e)}")
    
    return facility


@router.get("/facilities/{facility_id}", response_model=FireFacilityOut)
def get_facility(
    facility_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    查询消防设施详情
    
    参数:
        facility_id: 设施ID
        
    返回:
        消防设施详情
    """
    try:
        facility = db.query(FireFacility).filter(
            FireFacility.id == facility_id,
            FireFacility.is_deleted == 0
        ).first()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    if not facility:
        raise HTTPException(status_code=404, detail="消防设施不存在")
    
    allowed_ids = get_user_project_ids(current_user, db)
    if facility.project_id not in allowed_ids:
        raise HTTPException(status_code=403, detail="无权访问")
    
    return facility


@router.put("/facilities/{facility_id}", response_model=FireFacilityOut)
def update_facility(
    facility_id: int,
    data: FireFacilityUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    更新消防设施信息
    
    参数:
        facility_id: 设施ID
        data: 设施更新信息
        
    返回:
        更新后的消防设施信息
    """
    try:
        facility = db.query(FireFacility).filter(
            FireFacility.id == facility_id,
            FireFacility.is_deleted == 0
        ).first()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    if not facility:
        raise HTTPException(status_code=404, detail="消防设施不存在")
    
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(facility, field, value)
    
    try:
        db.commit()
        db.refresh(facility)
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"更新消防设施失败: {str(e)}")
    
    return facility


@router.delete("/facilities/{facility_id}")
def delete_facility(
    facility_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    软删除消防设施
    
    参数:
        facility_id: 设施ID
        
    返回:
        删除成功提示
    """
    try:
        facility = db.query(FireFacility).filter(
            FireFacility.id == facility_id,
            FireFacility.is_deleted == 0
        ).first()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    if not facility:
        raise HTTPException(status_code=404, detail="消防设施不存在")
    
    facility.is_deleted = 1
    
    try:
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"删除消防设施失败: {str(e)}")
    
    return {"msg": "删除成功"}


# ========== 消防演练 ==========

@router.get("/drills", response_model=List[FireDrillOut])
def list_drills(
    project_id: int = Query(None),
    keyword: str = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    查询消防演练记录列表
    
    参数:
        project_id: 按项目筛选
        keyword: 演练标题关键字
        
    返回:
        消防演练列表（已排除已删除记录）
    """
    try:
        allowed_ids = get_user_project_ids(current_user, db)
        query = db.query(FireDrill).filter(
            FireDrill.is_deleted == 0,
            FireDrill.project_id.in_(allowed_ids)
        )
        if project_id:
            query = query.filter(FireDrill.project_id == project_id)
        if keyword:
            query = query.filter(FireDrill.title.contains(keyword))
        items = query.order_by(FireDrill.drill_date.desc()).all()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"查询演练列表失败: {str(e)}")
    
    return items


@router.post("/drills", response_model=FireDrillOut)
def create_drill(
    data: FireDrillCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    创建消防演练记录
    
    参数:
        data: 演练创建信息
        
    返回:
        创建成功的演练信息
    """
    allowed_ids = get_user_project_ids(current_user, db)
    if data.project_id not in allowed_ids:
        raise HTTPException(status_code=403, detail="无权在该项目下创建演练记录")
    
    drill = FireDrill(**data.model_dump())
    
    try:
        db.add(drill)
        db.commit()
        db.refresh(drill)
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"创建演练记录失败: {str(e)}")
    
    return drill


@router.get("/drills/{drill_id}", response_model=FireDrillOut)
def get_drill(
    drill_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    查询消防演练详情
    
    参数:
        drill_id: 演练记录ID
        
    返回:
        消防演练详情
    """
    try:
        drill = db.query(FireDrill).filter(
            FireDrill.id == drill_id,
            FireDrill.is_deleted == 0
        ).first()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    if not drill:
        raise HTTPException(status_code=404, detail="演练记录不存在")
    
    allowed_ids = get_user_project_ids(current_user, db)
    if drill.project_id not in allowed_ids:
        raise HTTPException(status_code=403, detail="无权访问")
    
    return drill


@router.put("/drills/{drill_id}", response_model=FireDrillOut)
def update_drill(
    drill_id: int,
    data: FireDrillUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    更新消防演练记录
    
    参数:
        drill_id: 演练记录ID
        data: 演练更新信息
        
    返回:
        更新后的演练信息
    """
    try:
        drill = db.query(FireDrill).filter(
            FireDrill.id == drill_id,
            FireDrill.is_deleted == 0
        ).first()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    if not drill:
        raise HTTPException(status_code=404, detail="演练记录不存在")
    
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(drill, field, value)
    
    try:
        db.commit()
        db.refresh(drill)
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"更新演练记录失败: {str(e)}")
    
    return drill


@router.delete("/drills/{drill_id}")
def delete_drill(
    drill_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    软删除消防演练记录
    
    参数:
        drill_id: 演练记录ID
        
    返回:
        删除成功提示
    """
    try:
        drill = db.query(FireDrill).filter(
            FireDrill.id == drill_id,
            FireDrill.is_deleted == 0
        ).first()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    if not drill:
        raise HTTPException(status_code=404, detail="演练记录不存在")
    
    drill.is_deleted = 1
    
    try:
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"删除演练记录失败: {str(e)}")
    
    return {"msg": "删除成功"}
