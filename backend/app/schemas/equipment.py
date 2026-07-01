from pydantic import BaseModel, ConfigDict
from typing import Optional, List, Dict, Any
from datetime import date, datetime

class EquipmentBase(BaseModel):
    project_id: int
    name: str
    code: str
    category: str
    brand: Optional[str] = None
    model: Optional[str] = None
    location: Optional[str] = None
    status: Optional[str] = "正常"
    purchase_date: Optional[date] = None
    warranty_end: Optional[date] = None
    supplier: Optional[str] = None
    qr_code: Optional[str] = None
    params: Optional[Dict[str, Any]] = {}
    install_date: Optional[date] = None

class EquipmentCreate(EquipmentBase):
    pass

class EquipmentUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    category: Optional[str] = None
    brand: Optional[str] = None
    model: Optional[str] = None
    location: Optional[str] = None
    status: Optional[str] = None
    purchase_date: Optional[date] = None
    warranty_end: Optional[date] = None
    supplier: Optional[str] = None
    params: Optional[Dict[str, Any]] = None
    install_date: Optional[date] = None

class EquipmentOut(EquipmentBase):
    id: int
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

class MaintenancePlanOut(BaseModel):
    id: int
    equipment_id: int
    plan_type: str
    frequency: str
    next_date: date
    last_date: Optional[date]
    standard_sop: Optional[str]
    status: str
    model_config = ConfigDict(from_attributes=True)

class MaintenanceRecordOut(BaseModel):
    id: int
    equipment_id: int
    operator_id: Optional[int]
    result: Optional[str]
    cost: Optional[int]
    content: Optional[str]
    images: Optional[List[str]] = []
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
