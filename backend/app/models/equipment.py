from sqlalchemy import Column, Integer, String, Date, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.base import TimestampMixin, SoftDeleteMixin

class Equipment(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "equipments"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    name = Column(String(100), nullable=False)
    code = Column(String(50), nullable=False)
    category = Column(String(30), nullable=False)  # 暖通/电梯/给排水/配电/消防/其他
    brand = Column(String(50))
    model = Column(String(50))
    location = Column(String(255))
    status = Column(String(20), default="正常")  # 正常/故障/维修中/报废
    purchase_date = Column(Date)
    warranty_end = Column(Date)
    supplier = Column(String(100))
    qr_code = Column(String(255))
    params = Column(JSON, default=dict)  # 运行参数/规格
    install_date = Column(Date)

    project = relationship("Project", backref="equipments")

class MaintenancePlan(Base, TimestampMixin):
    __tablename__ = "maintenance_plans"
    id = Column(Integer, primary_key=True, index=True)
    equipment_id = Column(Integer, ForeignKey("equipments.id"), nullable=False)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    plan_type = Column(String(20), nullable=False)  # 保养/检测/维修
    frequency = Column(String(20), nullable=False)  # 每日/每周/每月/每季/每年
    next_date = Column(Date, nullable=False)
    last_date = Column(Date)
    standard_sop = Column(Text)  # 标准作业指导书
    status = Column(String(20), default="启用")  # 启用/暂停/完成

    equipment = relationship("Equipment", backref="maintenance_plans")

class MaintenanceRecord(Base):
    __tablename__ = "maintenance_records"
    id = Column(Integer, primary_key=True, index=True)
    maintenance_plan_id = Column(Integer, ForeignKey("maintenance_plans.id"))
    equipment_id = Column(Integer, ForeignKey("equipments.id"), nullable=False)
    operator_id = Column(Integer, ForeignKey("users.id"))
    result = Column(String(20))  # 正常/异常/已修复
    cost = Column(Integer)  # 费用(元)
    content = Column(Text)
    images = Column(JSON, default=list)
    created_at = Column(DateTime, nullable=False)

    plan = relationship("MaintenancePlan", backref="records")
    equipment = relationship("Equipment")
    operator = relationship("User")
