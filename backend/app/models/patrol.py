from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.base import TimestampMixin, SoftDeleteMixin

class PatrolRoute(Base, TimestampMixin, SoftDeleteMixin):
    """电子巡更路线"""
    __tablename__ = "patrol_routes"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(String(500))
    status = Column(String(20), default="启用")  # 启用/停用

    project = relationship("Project", backref="patrol_routes")
    points = relationship("PatrolPoint", back_populates="route", cascade="all, delete-orphan")

class PatrolPoint(Base, TimestampMixin, SoftDeleteMixin):
    """巡更点位（NFC标签/二维码点位）"""
    __tablename__ = "patrol_points"
    id = Column(Integer, primary_key=True, index=True)
    route_id = Column(Integer, ForeignKey("patrol_routes.id"), nullable=False)
    name = Column(String(100), nullable=False)
    nfc_tag = Column(String(100))  # NFC标签编号
    location = Column(String(255))
    sort_order = Column(Integer, default=0)

    route = relationship("PatrolRoute", back_populates="points")

class PatrolRecord(Base, TimestampMixin):
    """巡更打卡记录"""
    __tablename__ = "patrol_records"
    id = Column(Integer, primary_key=True, index=True)
    route_id = Column(Integer, ForeignKey("patrol_routes.id"), nullable=False)
    point_id = Column(Integer, ForeignKey("patrol_points.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    check_time = Column(DateTime, nullable=False)
    status = Column(String(20), default="正常")  # 正常/异常/漏检
    abnormal_content = Column(Text)  # 异常上报内容
    images = Column(JSON, default=list)  # 现场照片
    remark = Column(Text)

    route = relationship("PatrolRoute", backref="records")
    point = relationship("PatrolPoint", backref="records")
    user = relationship("User", backref="patrol_records")
