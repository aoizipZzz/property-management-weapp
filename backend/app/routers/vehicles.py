from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from typing import List
from app.database import get_db
from app.models.visitor import Vehicle
from app.models.user import User
from app.schemas.vehicle import VehicleCreate, VehicleUpdate, VehicleOut
from app.utils.dependencies import get_current_active_user

router = APIRouter(prefix="/api/v1/vehicles", tags=["车辆管理"])


@router.get("", response_model=List[VehicleOut])
def list_vehicles(
    project_id: int = Query(None),
    status: str = Query(None),
    keyword: str = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """分页查询车辆列表"""
    query = db.query(Vehicle).filter(Vehicle.is_deleted == 0)
    if project_id:
        query = query.filter(Vehicle.project_id == project_id)
    if status:
        query = query.filter(Vehicle.status == status)
    if keyword:
        query = query.filter(
            (Vehicle.plate_number.contains(keyword)) |
            (Vehicle.owner.contains(keyword))
        )
    offset = (page - 1) * page_size
    return query.order_by(Vehicle.id.desc()).offset(offset).limit(page_size).all()


@router.post("", response_model=VehicleOut)
def create_vehicle(
    data: VehicleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """新增车辆"""
    try:
        vehicle = Vehicle(**data.model_dump())
        db.add(vehicle)
        db.commit()
        db.refresh(vehicle)
        return vehicle
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"数据库错误: {str(e)}")


@router.get("/{vehicle_id}", response_model=VehicleOut)
def get_vehicle(
    vehicle_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """获取车辆详情"""
    vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id, Vehicle.is_deleted == 0).first()
    if not vehicle:
        raise HTTPException(status_code=404, detail="车辆不存在")
    return vehicle


@router.put("/{vehicle_id}", response_model=VehicleOut)
def update_vehicle(
    vehicle_id: int,
    data: VehicleUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """更新车辆信息"""
    vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id, Vehicle.is_deleted == 0).first()
    if not vehicle:
        raise HTTPException(status_code=404, detail="车辆不存在")
    try:
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(vehicle, field, value)
        db.commit()
        db.refresh(vehicle)
        return vehicle
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"数据库错误: {str(e)}")


@router.delete("/{vehicle_id}")
def delete_vehicle(
    vehicle_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """删除车辆（软删除）"""
    vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id, Vehicle.is_deleted == 0).first()
    if not vehicle:
        raise HTTPException(status_code=404, detail="车辆不存在")
    try:
        vehicle.is_deleted = 1
        db.commit()
        return {"message": "删除成功"}
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"数据库错误: {str(e)}")
