from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from typing import List
from app.database import get_db
from app.models.user import User, Role, OperationLog
from app.schemas.user import UserCreate, UserUpdate, UserOut
from app.utils.dependencies import get_current_active_user, require_admin
from app.utils.auth import get_password_hash
from datetime import datetime

router = APIRouter(prefix="/api/v1/users", tags=["用户管理"])


@router.get("", response_model=List[UserOut])
def list_users(
    keyword: str = Query(None),
    role_id: int = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    分页查询用户列表（管理员权限）
    
    参数:
        keyword: 用户名或真实姓名关键字
        role_id: 按角色筛选
        page: 页码，从1开始
        page_size: 每页数量
        
    返回:
        用户列表（已排除已删除用户）
    """
    try:
        query = db.query(User).filter(User.is_deleted == 0)
        if keyword:
            query = query.filter(User.username.contains(keyword) | User.real_name.contains(keyword))
        if role_id:
            query = query.filter(User.role_id == role_id)
        total = query.count()
        users = query.offset((page - 1) * page_size).limit(page_size).all()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"查询用户列表失败: {str(e)}")
    
    return users


@router.post("", response_model=UserOut)
def create_user(
    data: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    创建新用户（管理员权限）
    
    参数:
        data: 用户创建信息
        
    返回:
        创建成功的用户信息
    """
    try:
        if db.query(User).filter(User.username == data.username, User.is_deleted == 0).first():
            raise HTTPException(status_code=400, detail="用户名已存在")
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    user = User(
        username=data.username,
        real_name=data.real_name,
        phone=data.phone,
        email=data.email,
        password_hash=get_password_hash(data.password),
        role_id=data.role_id,
        is_active=data.is_active,
    )
    
    try:
        db.add(user)
        db.commit()
        db.refresh(user)
        # 记录日志
        db.add(OperationLog(
            user_id=current_user.id,
            action="CREATE",
            module="用户管理",
            detail=f"创建用户:{data.username}",
            created_at=datetime.now()
        ))
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"创建用户失败: {str(e)}")
    
    return user


@router.put("/{user_id}", response_model=UserOut)
def update_user(
    user_id: int,
    data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    更新指定用户信息（管理员权限）
    
    参数:
        user_id: 用户ID
        data: 用户更新信息
        
    返回:
        更新后的用户信息
    """
    try:
        user = db.query(User).filter(User.id == user_id, User.is_deleted == 0).first()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(user, field, value)
    
    try:
        db.commit()
        db.refresh(user)
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"更新用户失败: {str(e)}")
    
    return user


@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    软删除指定用户（管理员权限）
    
    参数:
        user_id: 用户ID
        
    返回:
        删除成功提示
    """
    try:
        user = db.query(User).filter(User.id == user_id, User.is_deleted == 0).first()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    user.is_deleted = 1
    
    try:
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"删除用户失败: {str(e)}")
    
    return {"msg": "删除成功"}


@router.get("/roles/list")
def list_roles(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    查询所有角色列表
    
    返回:
        角色列表
    """
    try:
        return db.query(Role).all()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"查询角色列表失败: {str(e)}")
