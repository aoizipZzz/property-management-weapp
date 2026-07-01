from pydantic import BaseModel
from typing import List, Optional, Union

class KPICard(BaseModel):
    title: str
    value: Union[int, float, str]
    unit: Optional[str] = None
    trend: Optional[float] = None  # 环比变化率

class ChartSeries(BaseModel):
    name: str
    data: List[Union[int, float]]

class DashboardOverview(BaseModel):
    kpi_cards: List[KPICard]
    work_order_trend: ChartSeries  # 近7天/30天工单趋势
    work_order_by_type: List[dict]  # 工单类型分布
    equipment_status: List[dict]  # 设备状态分布
    project_health: List[dict]  # 项目健康度
