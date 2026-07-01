import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.routers import auth, auth_wx, users, projects, work_orders, equipment, dashboard, visitors, fire, patrol, vehicles, upload
from app.database import engine, Base
from app.config import get_settings
from sqlalchemy import inspect, text

settings = get_settings()

# SQLite 启动时自动迁移：将旧字段 openid 重命名为 wx_openid 并添加 wx_unionid
# 注意：SQLite 3.25.0+ 支持 RENAME COLUMN，生产环境建议使用 Alembic 管理迁移
if settings.DATABASE_URL.startswith("sqlite"):
    inspector = inspect(engine)
    if "users" in inspector.get_table_names():
        columns = {col["name"] for col in inspector.get_columns("users")}
        with engine.connect() as conn:
            if "openid" in columns and "wx_openid" not in columns:
                conn.execute(text("ALTER TABLE users RENAME COLUMN openid TO wx_openid"))
            if "wx_unionid" not in columns:
                conn.execute(text("ALTER TABLE users ADD COLUMN wx_unionid VARCHAR"))
            conn.commit()

# 创建表（开发环境方便，生产建议用Alembic）
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    description="公建物业多项目管理应用系统API",
    version="1.0.0",
)

# CORS: 允许前端开发服务器访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应指定域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(auth.router)
app.include_router(auth_wx.router)
app.include_router(users.router)
app.include_router(projects.router)
app.include_router(work_orders.router)
app.include_router(equipment.router)
app.include_router(dashboard.router)
app.include_router(visitors.router)
app.include_router(fire.router)
app.include_router(patrol.router)
app.include_router(vehicles.router)
app.include_router(upload.router)

# 挂载上传文件静态目录
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

@app.get("/")
def root():
    return {"message": f"{settings.APP_NAME} API 运行中", "docs": "/docs"}
