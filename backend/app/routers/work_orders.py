from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from typing import List
from datetime import datetime
from app.database import get_db
from app.models.work_order import WorkOrder, WorkOrderRecord
from app.models.user import User
from app.schemas.work_order import WorkOrderCreate, WorkOrderUpdate, WorkOrderOut
from app.utils.dependencies import get_current_active_user, get_user_project_ids
import random

router = APIRouter(prefix="/api/v1/work-orders", tags=["工单管理"])


def generate_order_no() -> str:
    """生成工单编号：WO + 年月日时分秒 + 2位随机数"""
    return f"WO{datetime.now().strftime('%Y%m%d%H%M%S')}{random.randint(10, 99)}"


@router.get("", response_model=List[WorkOrderOut])
def list_work_orders(
    project_id: int = Query(None),
    status: str = Query(None),
    wo_type: str = Query(None),
    keyword: str = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    分页查询工单列表
    
    参数:
        project_id: 按项目筛选
        status: 按状态筛选
        wo_type: 按工单类型筛选
        keyword: 标题或编号关键字
        page: 页码
        page_size: 每页数量
        
    返回:
        工单列表（已排除已删除工单）
    """
    try:
        allowed_ids = get_user_project_ids(current_user, db)
        query = db.query(WorkOrder).filter(WorkOrder.is_deleted == 0)
        if current_user.role_id != 1:
            query = query.filter(WorkOrder.project_id.in_(allowed_ids))
        if project_id:
            query = query.filter(WorkOrder.project_id == project_id)
        if status:
            # 支持逗号分隔的多个状态，如 "待分配,进行中"
            status_list = [s.strip() for s in status.split(',') if s.strip()]
            if len(status_list) == 1:
                query = query.filter(WorkOrder.status == status_list[0])
            elif len(status_list) > 1:
                query = query.filter(WorkOrder.status.in_(status_list))
        if wo_type:
            query = query.filter(WorkOrder.wo_type == wo_type)
        if keyword:
            query = query.filter(WorkOrder.title.contains(keyword) | WorkOrder.order_no.contains(keyword))
        total = query.count()
        items = query.order_by(WorkOrder.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"查询工单列表失败: {str(e)}")
    
    return items


@router.post("", response_model=WorkOrderOut)
def create_work_order(
    data: WorkOrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    创建新工单
    
    参数:
        data: 工单创建信息
        
    返回:
        创建成功的工单信息
    """
    allowed_ids = get_user_project_ids(current_user, db)
    if data.project_id not in allowed_ids:
        raise HTTPException(status_code=403, detail="无权在该项目下创建工单")
    
    wo = WorkOrder(
        **data.model_dump(),
        order_no=generate_order_no(),
        creator_id=current_user.id,
        status="待分配"
    )
    
    try:
        db.add(wo)
        db.commit()
        db.refresh(wo)
        # 创建操作记录
        db.add(WorkOrderRecord(
            work_order_id=wo.id,
            operator_id=current_user.id,
            action="创建工单",
            content=data.description or "",
            created_at=datetime.now()
        ))
        db.commit()
        db.refresh(wo)
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"创建工单失败: {str(e)}")
    
    return wo


@router.get("/{wo_id}", response_model=WorkOrderOut)
def get_work_order(
    wo_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    查询单个工单详情
    
    参数:
        wo_id: 工单ID
        
    返回:
        工单详情（包含处理记录）
    """
    try:
        wo = db.query(WorkOrder).filter(WorkOrder.id == wo_id, WorkOrder.is_deleted == 0).first()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    if not wo:
        raise HTTPException(status_code=404, detail="工单不存在")
    
    allowed_ids = get_user_project_ids(current_user, db)
    if wo.project_id not in allowed_ids:
        raise HTTPException(status_code=403, detail="无权访问")
    
    return wo


@router.put("/{wo_id}", response_model=WorkOrderOut)
def update_work_order(
    wo_id: int,
    data: WorkOrderUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    更新工单信息
    
    参数:
        wo_id: 工单ID
        data: 工单更新信息
        
    返回:
        更新后的工单信息
    """
    try:
        wo = db.query(WorkOrder).filter(WorkOrder.id == wo_id, WorkOrder.is_deleted == 0).first()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    if not wo:
        raise HTTPException(status_code=404, detail="工单不存在")
    
    old_status = wo.status
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(wo, field, value)
    
    if data.status and data.status != old_status:
        if data.status == "已完成":
            wo.completed_at = datetime.now()
        db.add(WorkOrderRecord(
            work_order_id=wo.id,
            operator_id=current_user.id,
            action=f"状态变更:{old_status}->{data.status}",
            created_at=datetime.now()
        ))
    
    try:
        db.commit()
        db.refresh(wo)
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"更新工单失败: {str(e)}")
    
    return wo


@router.delete("/{wo_id}")
def delete_work_order(
    wo_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    软删除工单
    
    参数:
        wo_id: 工单ID
        
    返回:
        删除成功提示
    """
    try:
        wo = db.query(WorkOrder).filter(WorkOrder.id == wo_id, WorkOrder.is_deleted == 0).first()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    if not wo:
        raise HTTPException(status_code=404, detail="工单不存在")
    
    wo.is_deleted = 1
    
    try:
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"删除工单失败: {str(e)}")
    
    return {"msg": "删除成功"}
