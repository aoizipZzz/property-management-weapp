from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    APP_NAME: str = "公建物业多项目管理系统"
    DEBUG: bool = True
    
    # 数据库: SQLite单机版，切换PostgreSQL只需改此URL
    DATABASE_URL: str = "sqlite:///./property_mgmt.db"
    # 日后扩展服务器用: postgresql://user:password@localhost/dbname
    
    SECRET_KEY: str = "your-secret-key-change-in-production-32chars"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 1天
    
    # 文件上传
    UPLOAD_DIR: str = "./uploads"
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    
    # 微信小程序
    WECHAT_APPID: str = ""
    WECHAT_SECRET: str = ""
    
    class Config:
        env_file = ".env"

@lru_cache()
def get_settings() -> Settings:
    return Settings()
