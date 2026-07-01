from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.base import TimestampMixin, SoftDeleteMixin

class WorkOrder(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "work_orders"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    order_no = Column(String(50), unique=True, nullable=False)
    wo_type = Column(String(30), nullable=False)  # 维修/保洁/绿化/安保/消防/设备/其他
    category = Column(String(50))  # 细分类型：弱电/强电/水电/土建...
    title = Column(String(200), nullable=False)
    description = Column(Text)
    status = Column(String(20), default="待分配")  # 待分配/进行中/待验收/已完成/已关闭
    priority = Column(String(10), default="中")  # 紧急/高/中/低
    creator_id = Column(Integer, ForeignKey("users.id"))
    assignee_id = Column(Integer, ForeignKey("users.id"))
    source = Column(String(20), default="网页")  # 电话/扫码/网页/巡检/计划生成
    location = Column(String(255))
    images = Column(JSON, default=list)
    completed_at = Column(DateTime)
    rating = Column(Integer)  # 客户评价 1-5
    rating_comment = Column(Text)
    deadline = Column(DateTime)

    project = relationship("Project", backref="work_orders")
    creator = relationship("User", foreign_keys=[creator_id])
    assignee = relationship("User", foreign_keys=[assignee_id])

class WorkOrderRecord(Base):
    __tablename__ = "work_order_records"
    id = Column(Integer, primary_key=True, index=True)
    work_order_id = Column(Integer, ForeignKey("work_orders.id"), nullable=False)
    operator_id = Column(Integer, ForeignKey("users.id"))
    action = Column(String(50), nullable=False)  # 创建/派单/开始处理/完成/验收/关闭
    content = Column(Text)
    images = Column(JSON, default=list)
    created_at = Column(DateTime, nullable=False)

    work_order = relationship("WorkOrder", backref="records")
    operator = relationship("User")
