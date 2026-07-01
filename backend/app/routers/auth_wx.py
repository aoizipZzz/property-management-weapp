from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime
import requests
import secrets
from app.database import get_db
from app.models.user import User
from app.schemas.auth import WxLoginRequest, WxLoginResponse
from app.utils.auth import create_access_token, get_password_hash
from app.utils.dependencies import get_current_active_user
from app.config import get_settings

router = APIRouter(prefix="/api/v1/auth", tags=["微信小程序认证"])

settings = get_settings()


@router.post("/wx-login", response_model=WxLoginResponse)
def wx_login(req: WxLoginRequest, db: Session = Depends(get_db)):
    """
    微信小程序登录接口

    前端调用 wx.login() 获取 code 后传入本接口，
    后端调用微信 code2Session 接口换取 openid，
    根据 openid 查找或自动创建用户，返回 JWT token。

    参数:
        req: 包含微信登录临时凭证 code 的请求对象

    返回:
        包含 access_token、token 类型、是否为新用户及用户信息的响应对象
    """
    # 校验微信小程序配置是否已设置
    if not settings.WECHAT_APPID or not settings.WECHAT_SECRET:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="微信小程序配置未设置，请联系管理员配置 WECHAT_APPID 和 WECHAT_SECRET"
        )

    # 构造微信 code2Session 请求地址
    url = (
        f"https://api.weixin.qq.com/sns/jscode2session"
        f"?appid={settings.WECHAT_APPID}"
        f"&secret={settings.WECHAT_SECRET}"
        f"&js_code={req.code}"
        f"&grant_type=authorization_code"
    )

    # 调用微信接口获取 openid 和 unionid
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        wx_data = resp.json()
    except requests.RequestException as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"请求微信接口失败: {str(e)}"
        )

    # 处理微信接口返回的业务错误
    if "errcode" in wx_data and wx_data["errcode"] != 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"微信接口错误: {wx_data.get('errmsg', '未知错误')}"
        )

    openid = wx_data.get("openid")
    if not openid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="微信接口未返回 openid，请检查 code 是否有效"
        )

    unionid = wx_data.get("unionid")

    # 根据 openid 查询用户（排除已软删除的用户）
    user = db.query(User).filter(
        User.wx_openid == openid,
        User.is_deleted == 0
    ).first()

    is_new_user = False

    if user:
        # 已有用户：可选更新 unionid（如果之前未绑定）
        if unionid and not user.wx_unionid:
            user.wx_unionid = unionid
            try:
                db.commit()
            except SQLAlchemyError:
                db.rollback()
                # unionid 更新失败不影响登录，继续执行
                pass
    else:
        # 新用户：自动生成用户名和密码
        is_new_user = True

        # 生成默认用户名：wx_ + openid 前 8 位
        username = "wx_" + openid[:8]

        # 检查用户名是否已存在（理论上概率极低，但需做冲突处理）
        existing = db.query(User).filter(
            User.username == username,
            User.is_deleted == 0
        ).first()
        if existing:
            # 若发生冲突，使用 openid 前 12 位再次尝试
            username = "wx_" + openid[:12]
            existing2 = db.query(User).filter(
                User.username == username,
                User.is_deleted == 0
            ).first()
            if existing2:
                # 仍冲突则追加随机后缀，确保唯一性
                username = f"wx_{openid[:8]}_{secrets.token_hex(4)}"

        # 随机生成密码并进行哈希存储（满足数据库非空约束）
        random_password = secrets.token_urlsafe(16)
        password_hash = get_password_hash(random_password)

        # 创建用户，默认角色为 3（作业人员角色）
        user = User(
            username=username,
            password_hash=password_hash,
            wx_openid=openid,
            wx_unionid=unionid,
            role_id=3,
            is_active=True,
        )
        try:
            db.add(user)
            db.commit()
            db.refresh(user)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"用户创建失败: {str(e)}"
            )

    # 更新最后登录时间
    user.last_login = datetime.utcnow()
    try:
        db.commit()
    except SQLAlchemyError:
        db.rollback()

    # 生成 JWT access token
    access_token = create_access_token(data={"sub": str(user.id)})

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "is_new_user": is_new_user,
        "user": {
            "id": user.id,
            "username": user.username,
            "real_name": user.real_name,
            "role_id": user.role_id,
            "avatar": user.avatar,
            "wx_openid": user.wx_openid,
        }
    }


@router.post("/wx-bind")
def wx_bind(
    req: WxLoginRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    已有账户绑定微信小程序

    已登录用户调用本接口传入微信 code，
    后端获取 openid 后绑定到当前用户账号。

    参数:
        req: 包含微信登录临时凭证 code 的请求对象

    返回:
        绑定成功提示及当前用户的微信 openid
    """
    # 校验微信小程序配置是否已设置
    if not settings.WECHAT_APPID or not settings.WECHAT_SECRET:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="微信小程序配置未设置，请联系管理员配置 WECHAT_APPID 和 WECHAT_SECRET"
        )

    # 构造微信 code2Session 请求地址
    url = (
        f"https://api.weixin.qq.com/sns/jscode2session"
        f"?appid={settings.WECHAT_APPID}"
        f"&secret={settings.WECHAT_SECRET}"
        f"&js_code={req.code}"
        f"&grant_type=authorization_code"
    )

    # 调用微信接口获取 openid
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        wx_data = resp.json()
    except requests.RequestException as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"请求微信接口失败: {str(e)}"
        )

    # 处理微信接口返回的业务错误
    if "errcode" in wx_data and wx_data["errcode"] != 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"微信接口错误: {wx_data.get('errmsg', '未知错误')}"
        )

    openid = wx_data.get("openid")
    if not openid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="微信接口未返回 openid，请检查 code 是否有效"
        )

    unionid = wx_data.get("unionid")

    # 检查该 openid 是否已被其他用户绑定
    existing_user = db.query(User).filter(
        User.wx_openid == openid,
        User.is_deleted == 0,
        User.id != current_user.id
    ).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该微信账号已被其他用户绑定"
        )

    # 更新当前用户的微信绑定信息
    current_user.wx_openid = openid
    if unionid:
        current_user.wx_unionid = unionid

    try:
        db.commit()
        db.refresh(current_user)
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"微信绑定失败: {str(e)}"
        )

    return {
        "msg": "微信绑定成功",
        "wx_openid": current_user.wx_openid,
        "wx_unionid": current_user.wx_unionid,
    }
