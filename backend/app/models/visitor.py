from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.base import TimestampMixin, SoftDeleteMixin

class Visitor(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "visitors"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    name = Column(String(50), nullable=False)
    phone = Column(String(20))
    id_card = Column(String(18))
    visit_reason = Column(String(200))
    visit_time = Column(DateTime)
    leave_time = Column(DateTime)
    status = Column(String(20), default="在访")  # 预约/在访/已离开/已取消
    qr_code = Column(String(255))
    host_user_id = Column(Integer, ForeignKey("users.id"))

    project = relationship("Project", backref="visitors")
    host = relationship("User")

class Vehicle(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "vehicles"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    plate_number = Column(String(20), nullable=False)
    owner = Column(String(50))
    phone = Column(String(20))
    vehicle_type = Column(String(20), default="内部")  # 内部/临时/访客
    valid_start = Column(DateTime)
    valid_end = Column(DateTime)
    status = Column(String(20), default="正常")  # 正常/过期/禁用

    project = relationship("Project", backref="vehicles")
