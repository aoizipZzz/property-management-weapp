from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import datetime

class PermissionOut(BaseModel):
    id: int
    name: str
    code: str
    module: str
    model_config = ConfigDict(from_attributes=True)

class RoleOut(BaseModel):
    id: int
    name: str
    code: str
    description: Optional[str] = None
    permissions: List[PermissionOut] = []
    model_config = ConfigDict(from_attributes=True)

class UserBase(BaseModel):
    username: str
    real_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    role_id: int = 2
    is_active: bool = True

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    real_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    role_id: Optional[int] = None
    is_active: Optional[bool] = None

class UserOut(UserBase):
    id: int
    avatar: Optional[str] = None
    last_login: Optional[datetime] = None
    created_at: datetime
    role: Optional[RoleOut] = None
    model_config = ConfigDict(from_attributes=True)

class OperationLogOut(BaseModel):
    id: int
    user_id: Optional[int]
    action: str
    module: str
    detail: Optional[str]
    ip_address: Optional[str]
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
