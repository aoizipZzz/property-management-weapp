"""
数据库初始化脚本：创建默认角色、管理员账号、示例项目数据
运行: python init_db.py
"""
import sys
sys.path.insert(0, ".")

from app.database import SessionLocal, engine, Base
from app.models import *
from app.utils.auth import get_password_hash
from datetime import datetime, date, timedelta

def init():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    # 1. 创建权限
    permissions = [
        Permission(name="项目查看", code="project:view", module="project"),
        Permission(name="项目管理", code="project:manage", module="project"),
        Permission(name="工单查看", code="workorder:view", module="workorder"),
        Permission(name="工单管理", code="workorder:manage", module="workorder"),
        Permission(name="设备查看", code="equipment:view", module="equipment"),
        Permission(name="设备管理", code="equipment:manage", module="equipment"),
        Permission(name="用户管理", code="user:manage", module="system"),
        Permission(name="系统配置", code="system:config", module="system"),
    ]
    for p in permissions:
        if not db.query(Permission).filter_by(code=p.code).first():
            db.add(p)
    db.commit()
    
    # 2. 创建角色
    admin_role = db.query(Role).filter_by(code="admin").first()
    if not admin_role:
        admin_role = Role(name="超级管理员", code="admin", description="全部权限")
        db.add(admin_role)
        db.commit()
        db.refresh(admin_role)
        # 关联所有权限
        for p in db.query(Permission).all():
            admin_role.permissions.append(p)
        db.commit()
    
    manager_role = db.query(Role).filter_by(code="project_manager").first()
    if not manager_role:
        manager_role = Role(name="项目经理", code="project_manager", description="项目级管理权限")
        db.add(manager_role)
        db.commit()
        db.refresh(manager_role)
        for p in db.query(Permission).filter(Permission.code.in_([
            "project:view", "workorder:view", "workorder:manage", "equipment:view", "equipment:manage"
        ])).all():
            manager_role.permissions.append(p)
        db.commit()
    
    staff_role = db.query(Role).filter_by(code="staff").first()
    if not staff_role:
        staff_role = Role(name="普通员工", code="staff", description="查看和执行权限")
        db.add(staff_role)
        db.commit()
        db.refresh(staff_role)
        for p in db.query(Permission).filter(Permission.code.in_([
            "project:view", "workorder:view", "equipment:view"
        ])).all():
            staff_role.permissions.append(p)
        db.commit()
    
    # 3. 创建管理员
    if not db.query(User).filter_by(username="admin").first():
        admin = User(
            username="admin",
            real_name="系统管理员",
            phone="13800138000",
            password_hash=get_password_hash("admin123"),
            role_id=admin_role.id,
            is_active=True,
        )
        db.add(admin)
        db.commit()
        db.refresh(admin)
    
    # 4. 创建示例公司+项目
    if not db.query(Company).first():
        company = Company(name="示例物业集团", address="北京市朝阳区", contact_phone="010-12345678")
        db.add(company)
        db.commit()
        db.refresh(company)
        
        projects_data = [
            {"name": "市行政中心", "project_type": "行政中心", "address": "北京路1号", "status": "运营中", "area_size": 50000},
            {"name": "市文化馆", "project_type": "文化场馆", "address": "文化路88号", "status": "运营中", "area_size": 32000},
            {"name": "第一实验小学", "project_type": "学校", "address": "教育路66号", "status": "运营中", "area_size": 28000},
        ]
        for pd in projects_data:
            p = Project(company_id=company.id, contract_start=date(2023,1,1), contract_end=date(2026,12,31), func_modules=["维修","保洁","安保","消防","设备"], **pd)
            db.add(p)
        db.commit()
        print("[OK] 示例项目已创建")
    
    # 5. 创建示例设备
    if not db.query(Equipment).first():
        projects = db.query(Project).all()
        eqs = [
            {"project_id": projects[0].id, "name": "中央空调主机A", "code": "HVAC-001", "category": "暖通", "location": "地下室机房"},
            {"project_id": projects[0].id, "name": "客梯1#", "code": "ELV-001", "category": "电梯", "location": "主楼东侧"},
            {"project_id": projects[0].id, "name": "消防泵", "code": "FIRE-001", "category": "消防", "location": "消防泵房"},
            {"project_id": projects[1].id, "name": "配电柜", "code": "PWR-001", "category": "配电", "location": "配电室"},
        ]
        for e in eqs:
            db.add(Equipment(**e))
        db.commit()
        print("[OK] 示例设备已创建")
    
    # 6. 创建示例工单
    if not db.query(WorkOrder).first():
        projects = db.query(Project).all()
        wos = [
            {"project_id": projects[0].id, "wo_type": "维修", "category": "强电", "title": "3楼走廊照明故障", "status": "已完成", "priority": "中", "source": "巡检"},
            {"project_id": projects[0].id, "wo_type": "保洁", "category": "日常保洁", "title": "大厅地面打蜡", "status": "进行中", "priority": "低", "source": "计划"},
            {"project_id": projects[1].id, "wo_type": "安保", "category": "巡更", "title": "夜间巡逻异常上报", "status": "待分配", "priority": "高", "source": "扫码"},
            {"project_id": projects[2].id, "wo_type": "消防", "category": "设施检测", "title": "灭火器月度检查", "status": "进行中", "priority": "中", "source": "计划"},
        ]
        for i, w in enumerate(wos):
            wo = WorkOrder(order_no=f"WO202601010{i+1:03d}", creator_id=1, **w)
            db.add(wo)
        db.commit()
        print("[OK] 示例工单已创建")
    
    db.close()
    print("[OK] 数据库初始化完成")
    print("   默认管理员: admin / admin123")

if __name__ == "__main__":
    init()
