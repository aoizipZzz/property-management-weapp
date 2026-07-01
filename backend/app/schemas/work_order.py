from pydantic import BaseModel, ConfigDict, field_validator
from typing import Optional, List
from datetime import datetime

class WorkOrderRecordOut(BaseModel):
    id: int
    operator_id: Optional[int]
    action: str
    content: Optional[str]
    images: Optional[List[str]] = []
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class WorkOrderBase(BaseModel):
    project_id: int
    wo_type: str
    category: Optional[str] = None
    title: str
    description: Optional[str] = None
    priority: Optional[str] = "中"
    source: Optional[str] = "网页"
    location: Optional[str] = None
    images: Optional[List[str]] = []
    deadline: Optional[datetime] = None

class WorkOrderCreate(WorkOrderBase):
    pass

class WorkOrderUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    assignee_id: Optional[int] = None
    location: Optional[str] = None
    images: Optional[List[str]] = None
    deadline: Optional[datetime] = None
    rating: Optional[int] = None
    rating_comment: Optional[str] = None

class WorkOrderOut(WorkOrderBase):
    id: int
    order_no: str
    status: str
    creator_id: Optional[int]
    assignee_id: Optional[int]
    completed_at: Optional[datetime]
    rating: Optional[int]
    rating_comment: Optional[str]
    created_at: datetime
    updated_at: datetime
    records: List[WorkOrderRecordOut] = []
    creator: Optional[dict] = None
    assignee: Optional[dict] = None
    model_config = ConfigDict(from_attributes=True)

    @field_validator('creator', 'assignee', mode='before')
    @classmethod
    def serialize_user(cls, v):
        """将User ORM对象序列化为安全字典（排除密码等敏感字段）"""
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
