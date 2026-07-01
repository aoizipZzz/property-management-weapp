from pydantic import BaseModel, ConfigDict, field_validator
from typing import Optional
from datetime import datetime

class VisitorBase(BaseModel):
    name: str
    phone: Optional[str] = None
    id_card: Optional[str] = None
    visit_reason: Optional[str] = None
    visit_time: Optional[datetime] = None
    leave_time: Optional[datetime] = None
    status: Optional[str] = "在访"
    host_user_id: Optional[int] = None
    qr_code: Optional[str] = None

class VisitorCreate(VisitorBase):
    project_id: int

class VisitorUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    id_card: Optional[str] = None
    visit_reason: Optional[str] = None
    visit_time: Optional[datetime] = None
    leave_time: Optional[datetime] = None
    status: Optional[str] = None
    host_user_id: Optional[int] = None
    qr_code: Optional[str] = None

class VisitorOut(VisitorBase):
    id: int
    project_id: int
    created_at: datetime
    updated_at: datetime
    host: Optional[dict] = None
    model_config = ConfigDict(from_attributes=True)

    @field_validator('host', mode='before')
    @classmethod
    def serialize_host(cls, v):
        """将User ORM对象序列化为安全字典"""
        if v is None:
            return None
        return {
            "id": v.id,
            "username": v.username,
            "real_name": v.real_name,
            "phone": v.phone,
            "email": v.email,
            "avatar": v.avatar,
        }
