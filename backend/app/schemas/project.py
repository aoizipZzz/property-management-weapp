from pydantic import BaseModel, ConfigDict, field_validator
from typing import Optional, List, Any
from datetime import date, datetime

class CompanyOut(BaseModel):
    id: int
    name: str
    address: Optional[str] = None
    contact_phone: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)

class ProjectBase(BaseModel):
    name: str
    address: Optional[str] = None
    project_type: Optional[str] = "行政中心"
    contract_start: Optional[date] = None
    contract_end: Optional[date] = None
    status: Optional[str] = "运营中"
    manager_id: Optional[int] = None
    func_modules: Optional[List[str]] = []
    area_size: Optional[int] = None
    description: Optional[str] = None

class ProjectCreate(ProjectBase):
    pass

class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    address: Optional[str] = None
    project_type: Optional[str] = None
    contract_start: Optional[date] = None
    contract_end: Optional[date] = None
    status: Optional[str] = None
    manager_id: Optional[int] = None
    func_modules: Optional[List[str]] = None
    area_size: Optional[int] = None
    description: Optional[str] = None

class ProjectOut(ProjectBase):
    id: int
    company_id: int
    created_at: datetime
    updated_at: datetime
    manager: Optional[dict] = None
    model_config = ConfigDict(from_attributes=True)

    @field_validator('manager', mode='before')
    @classmethod
    def serialize_manager(cls, v):
        """将User ORM对象序列化为安全字典"""
        if v is None:
            return None
        return {
            "id": v.id,
            "username": v.username,
            "real_name": v.real_name,
            "phone": v.phone,
            "email": v.email,
        }

class UserProjectAssign(BaseModel):
    user_id: int
    project_id: int
    role_in_project: str = "成员"
