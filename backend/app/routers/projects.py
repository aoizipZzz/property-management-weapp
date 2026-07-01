from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from typing import List
from app.database import get_db
from app.models.project import Project, UserProject, Company
from app.models.user import User
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectOut, UserProjectAssign
from app.utils.dependencies import get_current_active_user, get_user_project_ids, require_admin
from datetime import datetime

router = APIRouter(prefix="/api/v1/projects", tags=["项目管理"])


@router.get("", response_model=List[ProjectOut])
def list_projects(
    keyword: str = Query(None),
    status: str = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    查询当前用户有权限的项目列表
    
    参数:
        keyword: 项目名称关键字
        status: 项目状态筛选
        
    返回:
        项目列表（已排除已删除和已归档项目）
    """
    try:
        allowed_ids = get_user_project_ids(current_user, db)
        query = db.query(Project).filter(Project.is_deleted == 0, Project.id.in_(allowed_ids))
        if keyword:
            query = query.filter(Project.name.contains(keyword))
        if status:
            query = query.filter(Project.status == status)
        projects = query.order_by(Project.created_at.desc()).all()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"查询项目列表失败: {str(e)}")
    
    return projects


@router.post("", response_model=ProjectOut)
def create_project(
    data: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    创建新项目（管理员权限）
    
    参数:
        data: 项目创建信息
        
    返回:
        创建成功的项目信息
    """
    project = Project(**data.model_dump())
    
    try:
        db.add(project)
        db.commit()
        db.refresh(project)
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"创建项目失败: {str(e)}")
    
    return project


@router.get("/{project_id}", response_model=ProjectOut)
def get_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    查询单个项目详情
    
    参数:
        project_id: 项目ID
        
    返回:
        项目详情
    """
    allowed_ids = get_user_project_ids(current_user, db)
    if project_id not in allowed_ids:
        raise HTTPException(status_code=403, detail="无权访问该项目")
    
    try:
        project = db.query(Project).filter(Project.id == project_id, Project.is_deleted == 0).first()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    
    return project


@router.put("/{project_id}", response_model=ProjectOut)
def update_project(
    project_id: int,
    data: ProjectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    更新项目信息（管理员权限）
    
    参数:
        project_id: 项目ID
        data: 项目更新信息
        
    返回:
        更新后的项目信息
    """
    try:
        project = db.query(Project).filter(Project.id == project_id, Project.is_deleted == 0).first()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(project, field, value)
    
    try:
        db.commit()
        db.refresh(project)
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"更新项目失败: {str(e)}")
    
    return project


@router.delete("/{project_id}")
def delete_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    软删除项目（管理员权限）
    
    参数:
        project_id: 项目ID
        
    返回:
        删除成功提示
    """
    try:
        project = db.query(Project).filter(Project.id == project_id, Project.is_deleted == 0).first()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"数据库查询失败: {str(e)}")
    
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    
    project.is_deleted = 1
    
    try:
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"删除项目失败: {str(e)}")
    
    return {"msg": "删除成功"}


@router.post("/assign-user")
def assign_user_to_project(
    data: UserProjectAssign,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    分配用户到项目（管理员权限）
    
    参数:
        data: 包含用户ID、项目ID和项目内角色的分配信息
        
    返回:
        分配成功提示
    """
    try:
        exist = db.query(UserProject).filter_by(user_id=data.user_id, project_id=data.project_id).first()
        if exist:
            exist.role_in_project = data.role_in_project
        else:
            db.add(UserProject(**data.model_dump(), joined_at=datetime.now()))
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"分配用户失败: {str(e)}")
    
    return {"msg": "分配成功"}


@router.get("/{project_id}/members")
def project_members(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    查询项目成员列表
    
    参数:
        project_id: 项目ID
        
    返回:
        项目成员列表（包含用户基本信息和项目内角色）
    """
    allowed_ids = get_user_project_ids(current_user, db)
    if project_id not in allowed_ids:
        raise HTTPException(status_code=403, detail="无权访问该项目")
    
    try:
        ups = db.query(UserProject).filter_by(project_id=project_id).all()
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"查询成员列表失败: {str(e)}")
    
    result = []
    for up in ups:
        user = db.query(User).filter_by(id=up.user_id, is_deleted=0).first()
        if user:
            result.append({
                "user_id": user.id,
                "real_name": user.real_name,
                "username": user.username,
                "role": up.role_in_project
            })
    
    return result
