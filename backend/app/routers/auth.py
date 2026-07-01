from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from datetime import timedelta
from app.database import get_db
from app.models.user import User
from app.schemas.auth import LoginRequest, LoginResponse, PasswordChange
from app.utils.auth import verify_password, create_access_token, get_password_hash
from app.utils.dependencies import get_current_active_user
from app.config import get_settings

router = APIRouter(prefix="/api/v1/auth", tags=["认证"])

settings = get_settings()


@router.post("/login", response_model=LoginResponse)
def login(req: LoginRequest, db: Session = Depends(get_db)):
    """
    用户登录接口
    
    参数:
        req: 包含用户名和密码的登录请求
        
    返回:
        包含 access_token 和用户信息的对象
    """
    try:
        user = db.query(User).filter(User.username == req.username, User.is_deleted == 0).first()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    if not user or not verify_password(req.password, user.password_hash):
        raise HTTPException(status_code=400, detail="用户名或密码错误")
    if not user.is_active:
        raise HTTPException(status_code=400, detail="用户已被禁用")
    
    access_token = create_access_token(data={"sub": str(user.id)})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username,
            "real_name": user.real_name,
            "role_id": user.role_id,
            "avatar": user.avatar,
        }
    }


@router.get("/me")
def me(current_user: User = Depends(get_current_active_user)):
    """
    获取当前登录用户信息
    
    返回:
        当前用户的基本信息
    """
    return {
        "id": current_user.id,
        "username": current_user.username,
        "real_name": current_user.real_name,
        "phone": current_user.phone,
        "email": current_user.email,
        "role_id": current_user.role_id,
        "avatar": current_user.avatar,
    }


@router.post("/change-password")
def change_password(
    req: PasswordChange,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    修改当前用户密码
    
    参数:
        req: 包含旧密码和新密码的请求
        
    返回:
        修改成功提示
    """
    if not verify_password(req.old_password, current_user.password_hash):
        raise HTTPException(status_code=400, detail="原密码错误")
    
    try:
        current_user.password_hash = get_password_hash(req.new_password)
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"密码修改失败: {str(e)}")
    
    return {"msg": "密码修改成功"}
