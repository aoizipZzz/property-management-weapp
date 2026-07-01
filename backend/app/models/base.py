from sqlalchemy import Column, Integer, DateTime, func
from app.database import Base

class TimestampMixin:
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

class SoftDeleteMixin:
    is_deleted = Column(Integer, default=0, nullable=False)  # 0=正常, 1=已删除
