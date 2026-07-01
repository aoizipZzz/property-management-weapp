"""
文件上传路由模块
公建物业多项目管理应用系统 - 后端服务

功能说明：
提供统一的文件上传接口，支持图片、文档等多媒体文件上传，
适用于微信小程序拍照上传、PC端附件上传等场景。

作者：软件开发团队
版本：1.0.0
"""

import os
import uuid
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from app.config import get_settings
from app.utils.dependencies import get_current_active_user
from app.models.user import User

router = APIRouter(prefix="/api/v1/upload", tags=["文件上传"])


@router.post("")
async def upload_file(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user)
):
    """
    通用文件上传接口
    
    参数:
        file: 上传的文件对象
        
    返回:
        文件访问URL及原始文件名
    """
    settings = get_settings()
    upload_dir = settings.UPLOAD_DIR
    
    # 确保上传目录存在
    os.makedirs(upload_dir, exist_ok=True)
    
    # 按日期创建子目录
    date_dir = datetime.now().strftime("%Y%m")
    save_dir = os.path.join(upload_dir, date_dir)
    os.makedirs(save_dir, exist_ok=True)
    
    # 生成唯一文件名，保留原始扩展名
    ext = os.path.splitext(file.filename)[1].lower()
    unique_name = f"{uuid.uuid4().hex}{ext}"
    save_path = os.path.join(save_dir, unique_name)
    
    # 校验文件大小（后端二次校验）
    contents = await file.read()
    if len(contents) > settings.MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail=f"文件大小超过限制（最大{settings.MAX_FILE_SIZE // 1024 // 1024}MB）")
    
    # 保存文件
    with open(save_path, "wb") as f:
        f.write(contents)
    
    # 返回访问URL（相对路径）
    file_url = f"/uploads/{date_dir}/{unique_name}"
    
    return {
        "url": file_url,
        "filename": file.filename,
        "size": len(contents),
        "message": "上传成功"
    }
