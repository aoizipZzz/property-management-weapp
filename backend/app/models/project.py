from sqlalchemy import Column, Integer, String, Date, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.base import TimestampMixin, SoftDeleteMixin

class Company(Base, TimestampMixin):
    __tablename__ = "companies"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    address = Column(String(255))
    contact_phone = Column(String(20))
    logo = Column(String(255))

class Project(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "projects"
    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), default=1)
    name = Column(String(100), nullable=False)
    address = Column(String(255))
    project_type = Column(String(50))  # 行政中心/文化场馆/学校/医院/其他
    contract_start = Column(Date)
    contract_end = Column(Date)
    status = Column(String(20), default="运营中")  # 运营中/即将到期/已归档
    manager_id = Column(Integer, ForeignKey("users.id"))
    func_modules = Column(JSON, default=list)  # 启用的功能模块
    area_size = Column(Integer)  # 建筑面积(平方米)
    description = Column(Text)

    manager = relationship("User", foreign_keys=[manager_id])

class UserProject(Base):
    __tablename__ = "user_projects"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    role_in_project = Column(String(50), default="成员")  # 项目经理/主管/成员
    joined_at = Column(DateTime)
