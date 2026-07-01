from pydantic import BaseModel

class LoginRequest(BaseModel):
    username: str
    password: str

class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict

class WxLoginRequest(BaseModel):
    """微信小程序登录请求"""
    code: str  # 微信登录临时凭证，由前端调用 wx.login() 获取


class WxLoginResponse(BaseModel):
    """微信小程序登录响应"""
    access_token: str  # JWT 访问令牌
    token_type: str = "bearer"  # 令牌类型，固定为 bearer
    is_new_user: bool  # 标识该用户是否为本次登录自动创建的新用户
    user: dict  # 用户基本信息摘要


class PasswordChange(BaseModel):
    old_password: str
    new_password: str
