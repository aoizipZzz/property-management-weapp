import requests
TOKEN = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZXhwIjoxNzc3NDQyMjIyfQ.yK9g9DF-kt22FZCeFwwQQ57cOX2SD6igb3Rf68fgEEk'
headers = {'Authorization': f'Bearer {TOKEN}'}

# 测试1: 直接传参
url1 = 'http://localhost:8000/api/v1/work-orders?status=待分配,进行中'
print(f'URL: {url1}')
r = requests.get(url1, headers=headers)
print(f'status=待分配,进行中 => {len(r.json())} items')

# 测试2: 用params传参
r2 = requests.get('http://localhost:8000/api/v1/work-orders', headers=headers, params={'status': '待分配,进行中'})
print(f'params方式 => {len(r2.json())} items')
print(f'实际请求URL: {r2.url}')

# 测试3: 直接查询数据库
from app.database import SessionLocal
from app.models.work_order import WorkOrder
db = SessionLocal()
orders = db.query(WorkOrder).filter(WorkOrder.is_deleted == 0, WorkOrder.status.in_(['待分配', '进行中'])).all()
print(f'直接数据库查询 => {len(orders)} items')
for o in orders[:3]:
    print(f'  ID={o.id}, status={repr(o.status)}')
