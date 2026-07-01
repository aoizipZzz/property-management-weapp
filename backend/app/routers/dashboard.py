from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from sqlalchemy.exc import SQLAlchemyError
from app.database import get_db
from app.models.work_order import WorkOrder
from app.models.equipment import Equipment
from app.models.project import Project
from app.models.user import User
from app.utils.dependencies import get_current_active_user, get_user_project_ids
from datetime import datetime, timedelta

router = APIRouter(prefix="/api/v1/dashboard", tags=["驾驶舱"])


@router.get("/overview")
def dashboard_overview(
    project_id: int = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    驾驶舱总览数据
    
    参数:
        project_id: 可选，指定项目ID则只统计该项目
        
    返回:
        包含KPI卡片、工单趋势、类型分布、设备状态、项目健康度的综合数据
    """
    try:
        allowed_ids = get_user_project_ids(current_user, db)
        
        # 项目筛选条件
        project_filter = [Project.id.in_(allowed_ids)]
        wo_filter = [WorkOrder.is_deleted == 0, WorkOrder.project_id.in_(allowed_ids)]
        eq_filter = [Equipment.is_deleted == 0, Equipment.project_id.in_(allowed_ids)]
        if project_id:
            project_filter.append(Project.id == project_id)
            wo_filter.append(WorkOrder.project_id == project_id)
            eq_filter.append(Equipment.project_id == project_id)
        
        # KPI统计
        total_projects = db.query(Project).filter(*project_filter, Project.is_deleted == 0, Project.status != "已归档").count()
        total_wos = db.query(WorkOrder).filter(*wo_filter).count()
        pending_wos = db.query(WorkOrder).filter(*wo_filter, WorkOrder.status.in_(["待分配", "进行中"])).count()
        total_equipment = db.query(Equipment).filter(*eq_filter).count()
        fault_equipment = db.query(Equipment).filter(*eq_filter, Equipment.status.in_(["故障", "维修中"])).count()
        
        # 近7天工单趋势
        dates = [(datetime.now() - timedelta(days=i)).strftime("%m-%d") for i in range(6, -1, -1)]
        trend_data = []
        for i in range(6, -1, -1):
            day_start = datetime.now() - timedelta(days=i + 1)
            day_end = datetime.now() - timedelta(days=i)
            cnt = db.query(WorkOrder).filter(
                WorkOrder.is_deleted == 0,
                WorkOrder.project_id.in_(allowed_ids),
                WorkOrder.created_at >= day_start,
                WorkOrder.created_at < day_end
            ).count()
            trend_data.append(cnt)
        
        # 工单类型分布
        type_dist = db.query(WorkOrder.wo_type, func.count(WorkOrder.id)).filter(
            WorkOrder.is_deleted == 0, WorkOrder.project_id.in_(allowed_ids)
        ).group_by(WorkOrder.wo_type).all()
        
        # 设备状态分布
        eq_status = db.query(Equipment.status, func.count(Equipment.id)).filter(
            Equipment.is_deleted == 0, Equipment.project_id.in_(allowed_ids)
        ).group_by(Equipment.status).all()
        
        # 项目健康度（简单算法：完成率）
        health = []
        for pid in allowed_ids[:5]:
            p = db.query(Project).filter_by(id=pid, is_deleted=0).first()
            if not p:
                continue
            total = db.query(WorkOrder).filter_by(project_id=pid, is_deleted=0).count()
            done = db.query(WorkOrder).filter_by(project_id=pid, is_deleted=0, status="已完成").count()
            rate = round(done / total * 100, 1) if total else 100
            health.append({"name": p.name, "completion_rate": rate, "status": p.status})
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"查询驾驶舱数据失败: {str(e)}")
    
    return {
        "kpi_cards": [
            {"title": "在管项目", "value": total_projects, "unit": "个"},
            {"title": "工单总数", "value": total_wos, "unit": "张"},
            {"title": "待处理工单", "value": pending_wos, "unit": "张", "alert": pending_wos > 0},
            {"title": "设备总数", "value": total_equipment, "unit": "台"},
            {"title": "故障设备", "value": fault_equipment, "unit": "台", "alert": fault_equipment > 0},
        ],
        "work_order_trend": {"categories": dates, "data": trend_data},
        "work_order_by_type": [{"name": t[0], "value": t[1]} for t in type_dist],
        "equipment_status": [{"name": s[0], "value": s[1]} for s in eq_status],
        "project_health": health,
    }


@router.get("/project/{project_id}")
def project_dashboard(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    单个项目的驾驶舱数据
    
    参数:
        project_id: 项目ID
        
    返回:
        包含完成率、工单统计、设备统计的项目数据
    """
    allowed_ids = get_user_project_ids(current_user, db)
    if project_id not in allowed_ids:
        raise HTTPException(status_code=403, detail="无权访问")
    
    try:
        total_wo = db.query(WorkOrder).filter_by(project_id=project_id, is_deleted=0).count()
        done_wo = db.query(WorkOrder).filter_by(project_id=project_id, is_deleted=0, status="已完成").count()
        pending_wo = db.query(WorkOrder).filter(
            WorkOrder.project_id == project_id,
            WorkOrder.is_deleted == 0,
            WorkOrder.status.in_(["待分配", "进行中"])
        ).count()
        total_eq = db.query(Equipment).filter_by(project_id=project_id, is_deleted=0).count()
        fault_eq = db.query(Equipment).filter_by(project_id=project_id, is_deleted=0, status="故障").count()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"查询项目数据失败: {str(e)}")
    
    return {
        "project_id": project_id,
        "completion_rate": round(done_wo / total_wo * 100, 1) if total_wo else 100,
        "work_orders": {"total": total_wo, "done": done_wo, "pending": pending_wo},
        "equipment": {"total": total_eq, "fault": fault_eq},
    }
