from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, Table
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.base import TimestampMixin, SoftDeleteMixin

# 角色-权限关联表
role_permission = Table(
    "role_permissions",
    Base.metadata,
    Column("role_id", Integer, ForeignKey("roles.id"), primary_key=True),
    Column("permission_id", Integer, ForeignKey("permissions.id"), primary_key=True),
)

class Permission(Base, TimestampMixin):
    __tablename__ = "permissions"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)
    code = Column(String(50), unique=True, nullable=False)
    module = Column(String(50), nullable=False)  # project/workorder/equipment/system...

class Role(Base, TimestampMixin):
    __tablename__ = "roles"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)
    code = Column(String(50), unique=True, nullable=False)
    description = Column(String(200))
    permissions = relationship("Permission", secondary=role_permission, backref="roles")

class User(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    real_name = Column(String(50))
    phone = Column(String(20))
    email = Column(String(100))
    password_hash = Column(String(255), nullable=False)
    role_id = Column(Integer, ForeignKey("roles.id"), default=2)
    is_active = Column(Boolean, default=True)
    avatar = Column(String(255))
    wx_openid = Column(String(100), unique=True, nullable=True, index=True)  # 微信小程序用户唯一标识openid
    wx_unionid = Column(String(100), nullable=True)  # 微信开放平台统一标识unionid（同一主体下多个应用共用）
    last_login = Column(DateTime)

    role = relationship("Role", backref="users")

class OperationLog(Base):
    __tablename__ = "operation_logs"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    action = Column(String(50), nullable=False)  # CREATE/UPDATE/DELETE/LOGIN/EXPORT
    module = Column(String(50), nullable=False)
    detail = Column(Text)
    ip_address = Column(String(50))
    created_at = Column(DateTime, nullable=False)

    user = relationship("User", backref="logs")
