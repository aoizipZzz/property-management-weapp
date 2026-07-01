from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from typing import List
from app.database import get_db
from app.models.visitor import Visitor
from app.models.user import User
from app.schemas.visitor import VisitorCreate, VisitorUpdate, VisitorOut
from app.utils.dependencies import get_current_active_user, get_user_project_ids

router = APIRouter(prefix="/api/v1/visitors", tags=["访客车辆"])


@router.get("", response_model=List[VisitorOut])
def list_visitors(
    project_id: int = Query(None),
    status: str = Query(None),
    keyword: str = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    分页查询访客列表
    
    参数:
        project_id: 按项目筛选
        status: 按访客状态筛选（预约/在访/已离开/已取消）
        keyword: 姓名或手机号关键字
        page: 页码
        page_size: 每页数量
        
    返回:
        访客列表（已排除已删除记录）
    """
    try:
        allowed_ids = get_user_project_ids(current_user, db)
        query = db.query(Visitor).filter(Visitor.is_deleted == 0, Visitor.project_id.in_(allowed_ids))
        if project_id:
            query = query.filter(Visitor.project_id == project_id)
        if status:
            query = query.filter(Visitor.status == status)
        if keyword:
            query = query.filter(Visitor.name.contains(keyword) | Visitor.phone.contains(keyword))
        total = query.count()
        items = query.order_by(Visitor.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"查询访客列表失败: {str(e)}")
    
    return items


@router.post("", response_model=VisitorOut)
def create_visitor(
    data: VisitorCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    创建访客记录
    
    参数:
        data: 访客创建信息
        
    返回:
        创建成功的访客信息
    """
    allowed_ids = get_user_project_ids(current_user, db)
    if data.project_id not in allowed_ids:
        raise HTTPException(status_code=403, detail="无权在该项目下创建访客")
    
    visitor = Visitor(**data.model_dump())
    
    try:
        db.add(visitor)
        db.commit()
        db.refresh(visitor)
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"创建访客失败: {str(e)}")
    
    return visitor


@router.get("/{visitor_id}", response_model=VisitorOut)
def get_visitor(
    visitor_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    查询访客详情
    
    参数:
        visitor_id: 访客ID
        
    返回:
        访客详情（包含接待人信息）
    """
    try:
        visitor = db.query(Visitor).filter(Visitor.id == visitor_id, Visitor.is_deleted == 0).first()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    if not visitor:
        raise HTTPException(status_code=404, detail="访客不存在")
    
    allowed_ids = get_user_project_ids(current_user, db)
    if visitor.project_id not in allowed_ids:
        raise HTTPException(status_code=403, detail="无权访问")
    
    return visitor


@router.put("/{visitor_id}", response_model=VisitorOut)
def update_visitor(
    visitor_id: int,
    data: VisitorUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    更新访客信息
    
    参数:
        visitor_id: 访客ID
        data: 访客更新信息
        
    返回:
        更新后的访客信息
    """
    try:
        visitor = db.query(Visitor).filter(Visitor.id == visitor_id, Visitor.is_deleted == 0).first()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    if not visitor:
        raise HTTPException(status_code=404, detail="访客不存在")
    
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(visitor, field, value)
    
    try:
        db.commit()
        db.refresh(visitor)
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"更新访客失败: {str(e)}")
    
    return visitor


@router.delete("/{visitor_id}")
def delete_visitor(
    visitor_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    软删除访客记录
    
    参数:
        visitor_id: 访客ID
        
    返回:
        删除成功提示
    """
    try:
        visitor = db.query(Visitor).filter(Visitor.id == visitor_id, Visitor.is_deleted == 0).first()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    if not visitor:
        raise HTTPException(status_code=404, detail="访客不存在")
    
    visitor.is_deleted = 1
    
    try:
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"删除访客失败: {str(e)}")
    
    return {"msg": "删除成功"}
