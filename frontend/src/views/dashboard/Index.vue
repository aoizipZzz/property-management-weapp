<template>
  <div class="dashboard">
    <el-row :gutter="16">
      <el-col :span="4" v-for="item in kpiCards" :key="item.title">
        <el-card shadow="hover" :body-style="{padding:'20px'}">
          <div class="kpi-title">{{ item.title }}</div>
          <div class="kpi-value" :style="{color: item.alert ? '#f56c6c' : '#303133'}">
            {{ item.value }}<span class="kpi-unit">{{ item.unit }}</span>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" style="margin-top:16px">
      <el-col :span="16">
        <el-card shadow="hover">
          <template #header><span>近7天工单趋势</span></template>
          <v-chart class="chart" :option="trendOption" autoresize />
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover">
          <template #header><span>工单类型分布</span></template>
          <v-chart class="chart" :option="typeOption" autoresize />
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" style="margin-top:16px">
      <el-col :span="8">
        <el-card shadow="hover">
          <template #header><span>设备状态分布</span></template>
          <v-chart class="chart" :option="eqOption" autoresize />
        </el-card>
      </el-col>
      <el-col :span="16">
        <el-card shadow="hover">
          <template #header><span>项目健康度（工单完成率）</span></template>
          <el-table :data="projectHealth" size="small" empty-text="暂无数据">
            <el-table-column prop="name" label="项目名称" />
            <el-table-column prop="completion_rate" label="完成率">
              <template #default="{row}">
                <el-progress :percentage="row.completion_rate" :color="getHealthColor(row.completion_rate)" />
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态">
              <template #default="{row}">
                <el-tag size="small" :type="row.status==='运营中'?'success':'warning'">{{ row.status }}</el-tag>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { LineChart, PieChart } from 'echarts/charts'
import { GridComponent, TooltipComponent, LegendComponent } from 'echarts/components'
import VChart from 'vue-echarts'
import { getOverview } from '../../api/dashboard'

use([CanvasRenderer, LineChart, PieChart, GridComponent, TooltipComponent, LegendComponent])

const kpiCards = ref([])
const projectHealth = ref([])
const trendOption = ref({})
const typeOption = ref({})
const eqOption = ref({})

const getHealthColor = (v) => {
  if (v >= 90) return '#67c23a'
  if (v >= 70) return '#e6a23c'
  return '#f56c6c'
}

const load = async () => {
  try {
    const data = await getOverview()
    kpiCards.value = data.kpi_cards || []
    projectHealth.value = data.project_health || []

    trendOption.value = {
      tooltip: { trigger: 'axis' },
      xAxis: { type: 'category', data: data.work_order_trend?.categories || [] },
      yAxis: { type: 'value' },
      series: [{
        data: data.work_order_trend?.data || [],
        type: 'line',
        smooth: true,
        areaStyle: { color: 'rgba(64,158,255,0.15)' },
        itemStyle: { color: '#409EFF' }
      }]
    }

    typeOption.value = {
      tooltip: { trigger: 'item' },
      legend: { bottom: 0, left: 'center' },
      series: [{
        type: 'pie',
        radius: ['40%', '70%'],
        avoidLabelOverlap: false,
        label: { show: false },
        data: data.work_order_by_type || []
      }]
    }

    eqOption.value = {
      tooltip: { trigger: 'item' },
      series: [{
        type: 'pie',
        radius: '65%',
        data: data.equipment_status || [],
        label: { formatter: '{b}: {c} ({d}%)' }
      }]
    }
  } catch (e) {
    ElMessage.error('加载驾驶舱数据失败：' + (e.response?.data?.detail || e.message))
  }
}

onMounted(load)
</script>

<style scoped>
.kpi-title { font-size: 14px; color: #909399; margin-bottom: 8px; }
.kpi-value { font-size: 28px; font-weight: bold; }
.kpi-unit { font-size: 14px; margin-left: 4px; color: #606266; }
.chart { height: 300px; }
</style>
