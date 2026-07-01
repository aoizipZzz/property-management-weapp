from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import date, datetime

class FireFacilityBase(BaseModel):
    name: str
    facility_type: str
    location: Optional[str] = None
    install_date: Optional[date] = None
    last_check: Optional[date] = None
    next_check: Optional[date] = None
    status: Optional[str] = "正常"
    quantity: Optional[int] = 1

class FireFacilityCreate(FireFacilityBase):
    project_id: int

class FireFacilityUpdate(BaseModel):
    name: Optional[str] = None
    facility_type: Optional[str] = None
    location: Optional[str] = None
    install_date: Optional[date] = None
    last_check: Optional[date] = None
    next_check: Optional[date] = None
    status: Optional[str] = None
    quantity: Optional[int] = None

class FireFacilityOut(FireFacilityBase):
    id: int
    project_id: int
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

class FireDrillBase(BaseModel):
    title: str
    drill_date: date
    participants: Optional[int] = 0
    content: Optional[str] = None
    images: Optional[List[str]] = []
    summary: Optional[str] = None

class FireDrillCreate(FireDrillBase):
    project_id: int

class FireDrillUpdate(BaseModel):
    title: Optional[str] = None
    drill_date: Optional[date] = None
    participants: Optional[int] = None
    content: Optional[str] = None
    images: Optional[List[str]] = None
    summary: Optional[str] = None

class FireDrillOut(FireDrillBase):
    id: int
    project_id: int
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)
