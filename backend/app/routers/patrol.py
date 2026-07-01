from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from typing import List
from app.database import get_db
from app.models.patrol import PatrolRoute, PatrolPoint, PatrolRecord
from app.models.user import User
from app.schemas.patrol import (
    PatrolRouteCreate, PatrolRouteUpdate, PatrolRouteOut,
    PatrolPointCreate, PatrolPointUpdate, PatrolPointOut,
    PatrolRecordCreate, PatrolRecordUpdate, PatrolRecordOut,
)
from app.utils.dependencies import get_current_active_user, get_user_project_ids
from datetime import datetime

router = APIRouter(prefix="/api/v1/patrol", tags=["电子巡更"])


# ========== 巡更路线 ==========

@router.get("/routes", response_model=List[PatrolRouteOut])
def list_routes(
    project_id: int = Query(None),
    status: str = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    查询巡更路线列表
    
    参数:
        project_id: 按项目筛选
        status: 按状态筛选（启用/停用）
        
    返回:
        巡更路线列表（已排除已删除记录，包含点位信息）
    """
    try:
        allowed_ids = get_user_project_ids(current_user, db)
        query = db.query(PatrolRoute).filter(
            PatrolRoute.is_deleted == 0,
            PatrolRoute.project_id.in_(allowed_ids)
        )
        if project_id:
            query = query.filter(PatrolRoute.project_id == project_id)
        if status:
            query = query.filter(PatrolRoute.status == status)
        items = query.order_by(PatrolRoute.created_at.desc()).all()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"查询巡更路线失败: {str(e)}")
    
    return items


@router.post("/routes", response_model=PatrolRouteOut)
def create_route(
    data: PatrolRouteCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    创建巡更路线
    
    参数:
        data: 路线创建信息
        
    返回:
        创建成功的路线信息
    """
    allowed_ids = get_user_project_ids(current_user, db)
    if data.project_id not in allowed_ids:
        raise HTTPException(status_code=403, detail="无权在该项目下创建路线")
    
    route = PatrolRoute(**data.model_dump())
    
    try:
        db.add(route)
        db.commit()
        db.refresh(route)
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"创建巡更路线失败: {str(e)}")
    
    return route


@router.get("/routes/{route_id}", response_model=PatrolRouteOut)
def get_route(
    route_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    查询巡更路线详情
    
    参数:
        route_id: 路线ID
        
    返回:
        路线详情（包含所有点位）
    """
    try:
        route = db.query(PatrolRoute).filter(
            PatrolRoute.id == route_id,
            PatrolRoute.is_deleted == 0
        ).first()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    if not route:
        raise HTTPException(status_code=404, detail="巡更路线不存在")
    
    allowed_ids = get_user_project_ids(current_user, db)
    if route.project_id not in allowed_ids:
        raise HTTPException(status_code=403, detail="无权访问")
    
    return route


@router.put("/routes/{route_id}", response_model=PatrolRouteOut)
def update_route(
    route_id: int,
    data: PatrolRouteUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    更新巡更路线
    
    参数:
        route_id: 路线ID
        data: 路线更新信息
        
    返回:
        更新后的路线信息
    """
    try:
        route = db.query(PatrolRoute).filter(
            PatrolRoute.id == route_id,
            PatrolRoute.is_deleted == 0
        ).first()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    if not route:
        raise HTTPException(status_code=404, detail="巡更路线不存在")
    
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(route, field, value)
    
    try:
        db.commit()
        db.refresh(route)
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"更新巡更路线失败: {str(e)}")
    
    return route


@router.delete("/routes/{route_id}")
def delete_route(
    route_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    软删除巡更路线（关联点位同步删除）
    
    参数:
        route_id: 路线ID
        
    返回:
        删除成功提示
    """
    try:
        route = db.query(PatrolRoute).filter(
            PatrolRoute.id == route_id,
            PatrolRoute.is_deleted == 0
        ).first()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    if not route:
        raise HTTPException(status_code=404, detail="巡更路线不存在")
    
    route.is_deleted = 1
    # 同步软删除关联点位
    for point in route.points:
        point.is_deleted = 1
    
    try:
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"删除巡更路线失败: {str(e)}")
    
    return {"msg": "删除成功"}


# ========== 巡更点位 ==========

@router.get("/points", response_model=List[PatrolPointOut])
def list_points(
    route_id: int = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    查询巡更点位列表
    
    参数:
        route_id: 按路线筛选
        
    返回:
        巡更点位列表（已排除已删除记录）
    """
    try:
        query = db.query(PatrolPoint).filter(PatrolPoint.is_deleted == 0)
        if route_id:
            query = query.filter(PatrolPoint.route_id == route_id)
        items = query.order_by(PatrolPoint.sort_order.asc()).all()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"查询巡更点位失败: {str(e)}")
    
    return items


@router.post("/points", response_model=PatrolPointOut)
def create_point(
    data: PatrolPointCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    创建巡更点位
    
    参数:
        data: 点位创建信息
        
    返回:
        创建成功的点位信息
    """
    point = PatrolPoint(**data.model_dump())
    
    try:
        db.add(point)
        db.commit()
        db.refresh(point)
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"创建巡更点位失败: {str(e)}")
    
    return point


@router.get("/points/{point_id}", response_model=PatrolPointOut)
def get_point(
    point_id: int,
    db: Session = Depends(get_db)
):
    """
    查询巡更点位详情
    
    参数:
        point_id: 点位ID
        
    返回:
        点位详情
    """
    try:
        point = db.query(PatrolPoint).filter(
            PatrolPoint.id == point_id,
            PatrolPoint.is_deleted == 0
        ).first()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    if not point:
        raise HTTPException(status_code=404, detail="巡更点位不存在")
    
    return point


@router.put("/points/{point_id}", response_model=PatrolPointOut)
def update_point(
    point_id: int,
    data: PatrolPointUpdate,
    db: Session = Depends(get_db)
):
    """
    更新巡更点位
    
    参数:
        point_id: 点位ID
        data: 点位更新信息
        
    返回:
        更新后的点位信息
    """
    try:
        point = db.query(PatrolPoint).filter(
            PatrolPoint.id == point_id,
            PatrolPoint.is_deleted == 0
        ).first()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    if not point:
        raise HTTPException(status_code=404, detail="巡更点位不存在")
    
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(point, field, value)
    
    try:
        db.commit()
        db.refresh(point)
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"更新巡更点位失败: {str(e)}")
    
    return point


@router.delete("/points/{point_id}")
def delete_point(
    point_id: int,
    db: Session = Depends(get_db)
):
    """
    软删除巡更点位
    
    参数:
        point_id: 点位ID
        
    返回:
        删除成功提示
    """
    try:
        point = db.query(PatrolPoint).filter(
            PatrolPoint.id == point_id,
            PatrolPoint.is_deleted == 0
        ).first()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    if not point:
        raise HTTPException(status_code=404, detail="巡更点位不存在")
    
    point.is_deleted = 1
    
    try:
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"删除巡更点位失败: {str(e)}")
    
    return {"msg": "删除成功"}


# ========== 巡更记录 ==========

@router.get("/records", response_model=List[PatrolRecordOut])
def list_records(
    route_id: int = Query(None),
    point_id: int = Query(None),
    user_id: int = Query(None),
    status: str = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    分页查询巡更打卡记录
    
    参数:
        route_id: 按路线筛选
        point_id: 按点位筛选
        user_id: 按巡更人筛选
        status: 按状态筛选（正常/异常/漏检）
        page: 页码
        page_size: 每页数量
        
    返回:
        巡更记录列表（按时间倒序）
    """
    try:
        allowed_ids = get_user_project_ids(current_user, db)
        query = db.query(PatrolRecord).filter(PatrolRecord.route_id.in_(
            db.query(PatrolRoute.id).filter(
                PatrolRoute.project_id.in_(allowed_ids),
                PatrolRoute.is_deleted == 0
            )
        ))
        if route_id:
            query = query.filter(PatrolRecord.route_id == route_id)
        if point_id:
            query = query.filter(PatrolRecord.point_id == point_id)
        if user_id:
            query = query.filter(PatrolRecord.user_id == user_id)
        if status:
            query = query.filter(PatrolRecord.status == status)
        total = query.count()
        items = query.order_by(PatrolRecord.check_time.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"查询巡更记录失败: {str(e)}")
    
    return items


@router.post("/records", response_model=PatrolRecordOut)
def create_record(
    data: PatrolRecordCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    创建巡更打卡记录
    
    参数:
        data: 打卡记录信息
        
    返回:
        创建成功的打卡记录
    """
    record = PatrolRecord(
        **data.model_dump(),
        user_id=current_user.id,
    )
    
    try:
        db.add(record)
        db.commit()
        db.refresh(record)
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"创建巡更记录失败: {str(e)}")
    
    return record


@router.get("/records/{record_id}", response_model=PatrolRecordOut)
def get_record(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    查询巡更记录详情
    
    参数:
        record_id: 记录ID
        
    返回:
        巡更记录详情（包含路线、点位、巡更人信息）
    """
    try:
        record = db.query(PatrolRecord).filter(PatrolRecord.id == record_id).first()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    if not record:
        raise HTTPException(status_code=404, detail="巡更记录不存在")
    
    return record


@router.put("/records/{record_id}", response_model=PatrolRecordOut)
def update_record(
    record_id: int,
    data: PatrolRecordUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    更新巡更记录（通常用于补录或修正异常内容）
    
    参数:
        record_id: 记录ID
        data: 记录更新信息
        
    返回:
        更新后的巡更记录
    """
    try:
        record = db.query(PatrolRecord).filter(PatrolRecord.id == record_id).first()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    if not record:
        raise HTTPException(status_code=404, detail="巡更记录不存在")
    
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(record, field, value)
    
    try:
        db.commit()
        db.refresh(record)
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"更新巡更记录失败: {str(e)}")
    
    return record


@router.delete("/records/{record_id}")
def delete_record(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    删除巡更记录
    
    参数:
        record_id: 记录ID
        
    返回:
        删除成功提示
    """
    try:
        record = db.query(PatrolRecord).filter(PatrolRecord.id == record_id).first()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    if not record:
        raise HTTPException(status_code=404, detail="巡更记录不存在")
    
    try:
        db.delete(record)
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"删除巡更记录失败: {str(e)}")
    
    return {"msg": "删除成功"}
