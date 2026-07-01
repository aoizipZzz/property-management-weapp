from sqlalchemy import Column, Integer, String, Date, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.base import TimestampMixin, SoftDeleteMixin

class FireFacility(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "fire_facilities"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    name = Column(String(100), nullable=False)
    facility_type = Column(String(30), nullable=False)  # 灭火器/消防栓/喷淋/烟感/主机/其他
    location = Column(String(255))
    install_date = Column(Date)
    last_check = Column(Date)
    next_check = Column(Date)
    status = Column(String(20), default="正常")  # 正常/待检/过期/故障
    quantity = Column(Integer, default=1)

    project = relationship("Project", backref="fire_facilities")

class FireDrill(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "fire_drills"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    title = Column(String(200), nullable=False)
    drill_date = Column(Date, nullable=False)
    participants = Column(Integer, default=0)
    content = Column(Text)
    images = Column(JSON, default=list)
    summary = Column(Text)

    project = relationship("Project", backref="fire_drills")
