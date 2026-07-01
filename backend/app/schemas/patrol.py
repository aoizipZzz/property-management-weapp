from pydantic import BaseModel, ConfigDict, field_validator
from typing import Optional, List
from datetime import datetime

class PatrolPointBase(BaseModel):
    name: str
    nfc_tag: Optional[str] = None
    location: Optional[str] = None
    sort_order: Optional[int] = 0

class PatrolPointCreate(PatrolPointBase):
    route_id: int

class PatrolPointUpdate(BaseModel):
    name: Optional[str] = None
    nfc_tag: Optional[str] = None
    location: Optional[str] = None
    sort_order: Optional[int] = None

class PatrolPointOut(PatrolPointBase):
    id: int
    route_id: int
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

class PatrolRouteBase(BaseModel):
    name: str
    description: Optional[str] = None
    status: Optional[str] = "启用"

class PatrolRouteCreate(PatrolRouteBase):
    project_id: int

class PatrolRouteUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None

class PatrolRouteOut(PatrolRouteBase):
    id: int
    project_id: int
    created_at: datetime
    updated_at: datetime
    points: List[PatrolPointOut] = []
    model_config = ConfigDict(from_attributes=True)

class PatrolRecordBase(BaseModel):
    route_id: int
    point_id: int
    check_time: datetime
    status: Optional[str] = "正常"
    abnormal_content: Optional[str] = None
    images: Optional[List[str]] = []
    remark: Optional[str] = None

class PatrolRecordCreate(PatrolRecordBase):
    pass

class PatrolRecordUpdate(BaseModel):
    check_time: Optional[datetime] = None
    status: Optional[str] = None
    abnormal_content: Optional[str] = None
    images: Optional[List[str]] = None
    remark: Optional[str] = None

class PatrolRecordOut(PatrolRecordBase):
    id: int
    user_id: int
    created_at: datetime
    route: Optional[dict] = None
    point: Optional[dict] = None
    user: Optional[dict] = None
    model_config = ConfigDict(from_attributes=True)

    @field_validator('route', mode='before')
    @classmethod
    def serialize_route(cls, v):
        """将PatrolRoute ORM对象序列化为字典"""
        if v is None:
            return None
        return {
            "id": v.id,
            "name": v.name,
            "description": v.description,
            "status": v.status,
        }

    @field_validator('point', mode='before')
    @classmethod
    def serialize_point(cls, v):
        """将PatrolPoint ORM对象序列化为字典"""
        if v is None:
            return None
        return {
            "id": v.id,
            "name": v.name,
            "nfc_tag": v.nfc_tag,
            "location": v.location,
        }

    @field_validator('user', mode='before')
    @classmethod
    def serialize_user(cls, v):
        """将User ORM对象序列化为安全字典"""
        if v is None:
            return None
        return {
            "id": v.id,
            "username": v.username,
            "real_name": v.real_name,
            "phone": v.phone,
            "avatar": v.avatar,
        }
