from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime

class VehicleBase(BaseModel):
    plate_number: str
    owner: Optional[str] = None
    phone: Optional[str] = None
    vehicle_type: Optional[str] = "内部"
    valid_start: Optional[datetime] = None
    valid_end: Optional[datetime] = None
    status: Optional[str] = "正常"

class VehicleCreate(VehicleBase):
    project_id: int

class VehicleUpdate(BaseModel):
    plate_number: Optional[str] = None
    owner: Optional[str] = None
    phone: Optional[str] = None
    vehicle_type: Optional[str] = None
    valid_start: Optional[datetime] = None
    valid_end: Optional[datetime] = None
    status: Optional[str] = None

class VehicleOut(VehicleBase):
    id: int
    project_id: int
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)
