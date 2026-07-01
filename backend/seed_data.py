import requests, json, random
from datetime import datetime, timedelta

BASE = 'http://localhost:8000/api/v1'
TOKEN = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZXhwIjoxNzc3NDQyMjIyfQ.yK9g9DF-kt22FZCeFwwQQ57cOX2SD6igb3Rf68fgEEk'
headers = {'Authorization': f'Bearer {TOKEN}', 'Content-Type': 'application/json'}

# 1. 检查并创建项目
r = requests.get(f'{BASE}/projects', headers=headers)
projects = r.json()
print('Projects:', len(projects))
if not projects:
    requests.post(f'{BASE}/projects', headers=headers, json={
        'name': '行政中心物业项目', 'address': '北京市朝阳区行政大道1号',
        'project_type': '政府机关', 'contract_start': '2024-01-01',
        'contract_end': '2027-12-31', 'status': '运营中'
    })
    requests.post(f'{BASE}/projects', headers=headers, json={
        'name': '文化艺术中心', 'address': '上海市浦东新区文化路88号',
        'project_type': '文化场馆', 'contract_start': '2023-06-01',
        'contract_end': '2026-05-31', 'status': '运营中'
    })
    r = requests.get(f'{BASE}/projects', headers=headers)
    projects = r.json()

project_ids = [p['id'] for p in projects]
print('Project IDs:', project_ids)

# 2. 生成工单
wo_types = ['维修', '保洁', '安保', '消防', '绿化']
statuses = ['待分配', '进行中', '已完成']
priorities = ['高', '中', '低']
locations = ['主楼1层大堂', '主楼3层走廊', '负一层车库', '外围围墙', '楼顶天台', '食堂区域']
titles = [
    '走廊照明灯故障', '大厅地面清洁打蜡', '灭火器月度检查', '空调主机异常报警',
    '电梯轿厢灯不亮', '卫生间水龙头漏水', '绿化带修剪养护', '门禁系统刷卡无反应',
    '停车场道闸故障', '消防栓水压不足', '监控摄像头画面模糊', '配电房巡检',
    '玻璃幕墙清洗', '垃圾房异味处理', '楼梯间应急灯不亮'
]
for i in range(10):
    requests.post(f'{BASE}/work-orders', headers=headers, json={
        'project_id': random.choice(project_ids),
        'wo_type': random.choice(wo_types),
        'title': random.choice(titles),
        'description': f'工单详情描述-{i+1}',
        'status': random.choice(statuses),
        'priority': random.choice(priorities),
        'location': random.choice(locations)
    })
print('WorkOrders: 10 created')

# 3. 生成设备
equip_categories = ['暖通', '电梯', '给排水', '配电', '消防', '安防']
equip_names = ['中央空调主机', '客用电梯A', '生活水泵', '低压配电柜', '消防喷淋泵', '监控主机', '新风机组', '污水提升泵']
for i in range(8):
    requests.post(f'{BASE}/equipment', headers=headers, json={
        'project_id': random.choice(project_ids),
        'name': equip_names[i],
        'code': f'EQUIP{2026}{i+1:03d}',
        'category': random.choice(equip_categories),
        'location': random.choice(locations),
        'status': random.choice(['正常', '维修中', '待机']),
        'brand': random.choice(['格力', '三菱', '西门子', '施耐德', '霍尼韦尔'])
    })
print('Equipment: 8 created')

# 4. 生成访客
visitor_names = ['张三', '李四', '王五', '赵六', '陈七', '刘八']
for i in range(6):
    requests.post(f'{BASE}/visitors', headers=headers, json={
        'project_id': random.choice(project_ids),
        'name': visitor_names[i],
        'phone': f'138{i:04d}{i+1:04d}',
        'id_card': f'11010119900101{i+1:04d}',
        'visit_reason': random.choice(['商务洽谈', '设备维修', '参观考察', '会议参加']),
        'status': random.choice(['待审核', '已入场', '已离场'])
    })
print('Visitors: 6 created')

# 5. 生成车辆
plate_prefix = ['京A', '沪B', '粤C', '浙D']
for i in range(5):
    requests.post(f'{BASE}/vehicles', headers=headers, json={
        'project_id': random.choice(project_ids),
        'plate_number': f'{random.choice(plate_prefix)}{random.randint(10000,99999)}',
        'owner': f'车主{i+1}',
        'phone': f'139{i:04d}{i+2:04d}',
        'vehicle_type': random.choice(['内部', '临时', '访客']),
        'status': random.choice(['正常', '已过期'])
    })
print('Vehicles: 5 created')

# 6. 生成消防设施
fire_types = ['灭火器', '消防栓', '喷淋头', '烟感探测器', '应急照明', '消防主机']
for i in range(6):
    requests.post(f'{BASE}/fire/facilities', headers=headers, json={
        'project_id': random.choice(project_ids),
        'name': f'{fire_types[i]}-{i+1}',
        'facility_type': fire_types[i],
        'location': random.choice(locations),
        'status': random.choice(['正常', '待检修']),
        'last_check_date': (datetime.now() - timedelta(days=random.randint(1,30))).strftime('%Y-%m-%d')
    })
print('Fire Facilities: 6 created')

# 7. 生成消防演习
for i in range(3):
    requests.post(f'{BASE}/fire/drills', headers=headers, json={
        'project_id': random.choice(project_ids),
        'drill_name': f'2026年度消防应急演练-{i+1}',
        'drill_type': random.choice(['疏散演练', '灭火演练', '综合演练']),
        'location': random.choice(locations),
        'drill_date': (datetime.now() - timedelta(days=random.randint(1,60))).strftime('%Y-%m-%d'),
        'participants_count': random.randint(20, 100),
        'status': random.choice(['已完成', '计划中'])
    })
print('Fire Drills: 3 created')

# 8. 生成巡更路线
for i in range(3):
    requests.post(f'{BASE}/patrol/routes', headers=headers, json={
        'project_id': random.choice(project_ids),
        'name': f'夜间巡逻路线-{i+1}',
        'description': f'覆盖外围区域的巡逻路线',
        'status': '启用'
    })
print('Patrol Routes: 3 created')

# 9. 生成巡更点位
r = requests.get(f'{BASE}/patrol/routes', headers=headers)
routes = r.json()
point_locations = ['大门岗亭', '东侧围墙', '西侧停车场', '主楼后门', '配电房', '消防控制室', '楼顶天台', '地下泵房']
for route in routes:
    for j in range(3):
        requests.post(f'{BASE}/patrol/points', headers=headers, json={
            'route_id': route['id'],
            'name': f"{route['name']}-点位{j+1}",
            'location': random.choice(point_locations),
            'nfc_tag': f"NFC-{route['id']}-{j+1}"
        })
print('Patrol Points: created')

print('\n=== 所有模块测试数据生成完成 ===')
