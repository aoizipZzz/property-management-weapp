from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.database import get_db
from app.utils.auth import decode_token
from app.models.user import User
from app.models.project import UserProject

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无效的认证凭据",
        headers={"WWW-Authenticate": "Bearer"},
    )
    payload = decode_token(token)
    if payload is None:
        raise credentials_exception
    user_id: int = payload.get("sub")
    if user_id is None:
        raise credentials_exception
    user = db.query(User).filter(User.id == user_id, User.is_deleted == 0).first()
    if user is None:
        raise credentials_exception
    return user

def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="用户已被禁用")
    return current_user

def require_admin(current_user: User = Depends(get_current_active_user)) -> User:
    if current_user.role_id != 1:  # 1=超级管理员
        raise HTTPException(status_code=403, detail="需要管理员权限")
    return current_user

def get_user_project_ids(user: User, db: Session) -> list[int]:
    """获取用户有权限访问的项目ID列表"""
    if user.role_id == 1:  # 超级管理员可看全部
        from app.models.project import Project
        return [p.id for p in db.query(Project).filter(Project.is_deleted == 0).all()]
    return [up.project_id for up in db.query(UserProject).filter(UserProject.user_id == user.id).all()]
