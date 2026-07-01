<template>
  <div>
    <el-card shadow="never">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="工单类型">
          <el-select v-model="searchForm.wo_type" placeholder="全部" clearable style="width:120px">
            <el-option label="维修" value="维修" />
            <el-option label="保洁" value="保洁" />
            <el-option label="绿化" value="绿化" />
            <el-option label="安保" value="安保" />
            <el-option label="消防" value="消防" />
            <el-option label="设备" value="设备" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="全部" clearable style="width:120px">
            <el-option label="待分配" value="待分配" />
            <el-option label="进行中" value="进行中" />
            <el-option label="已完成" value="已完成" />
            <el-option label="已关闭" value="已关闭" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键词"><el-input v-model="searchForm.keyword" placeholder="标题/单号" clearable /></el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">查询</el-button>
          <el-button type="success" @click="openDialog()">新建工单</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="list" v-loading="loading" border empty-text="暂无数据">
        <el-table-column prop="order_no" label="工单编号" width="160" />
        <el-table-column prop="title" label="标题" min-width="180" show-overflow-tooltip />
        <el-table-column prop="wo_type" label="类型" width="80" />
        <el-table-column prop="category" label="分类" width="100" />
        <el-table-column prop="priority" label="优先级" width="80">
          <template #default="{row}">
            <el-tag size="small" :type="row.priority==='紧急'?'danger':row.priority==='高'?'warning':'info'">{{ row.priority }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="90">
          <template #default="{row}">
            <el-tag size="small" :type="statusType[row.status]">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="source" label="来源" width="80" />
        <el-table-column prop="created_at" label="创建时间" width="160" />
        <el-table-column label="操作" width="140" fixed="right">
          <template #default="{row}">
            <el-button link type="primary" @click="openDialog(row)">编辑</el-button>
            <el-button link type="danger" @click="handleDelete(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="form.id?'编辑工单':'新建工单'" width="600px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="项目" prop="project_id">
          <el-select v-model="form.project_id" style="width:100%">
            <el-option v-for="p in projects" :key="p.id" :label="p.name" :value="p.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="工单类型" prop="wo_type">
          <el-select v-model="form.wo_type" style="width:100%">
            <el-option label="维修" value="维修" />
            <el-option label="保洁" value="保洁" />
            <el-option label="绿化" value="绿化" />
            <el-option label="安保" value="安保" />
            <el-option label="消防" value="消防" />
            <el-option label="设备" value="设备" />
          </el-select>
        </el-form-item>
        <el-form-item label="分类"><el-input v-model="form.category" placeholder="如：强电/弱电/日常保洁" /></el-form-item>
        <el-form-item label="标题" prop="title"><el-input v-model="form.title" /></el-form-item>
        <el-form-item label="描述"><el-input v-model="form.description" type="textarea" :rows="3" /></el-form-item>
        <el-form-item label="优先级">
          <el-radio-group v-model="form.priority">
            <el-radio-button label="紧急" />
            <el-radio-button label="高" />
            <el-radio-button label="中" />
            <el-radio-button label="低" />
          </el-radio-group>
        </el-form-item>
        <el-form-item label="状态" v-if="form.id">
          <el-select v-model="form.status" style="width:100%">
            <el-option label="待分配" value="待分配" />
            <el-option label="进行中" value="进行中" />
            <el-option label="已完成" value="已完成" />
            <el-option label="已关闭" value="已关闭" />
          </el-select>
        </el-form-item>
        <el-form-item label="位置"><el-input v-model="form.location" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible=false">取消</el-button>
        <el-button type="primary" @click="handleSave" :loading="saveLoading">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getWorkOrders, createWorkOrder, updateWorkOrder, deleteWorkOrder } from '../../api/workorder'
import { getProjects } from '../../api/project'

const loading = ref(false)
const list = ref([])
const projects = ref([])
const searchForm = reactive({ wo_type: '', status: '', keyword: '' })
const dialogVisible = ref(false)
const formRef = ref()
const form = reactive({ id: null, project_id: '', wo_type: '维修', category: '', title: '', description: '', priority: '中', status: '待分配', location: '' })
const rules = {
  project_id: [{ required: true, message: '请选择项目', trigger: 'change' }],
  wo_type: [{ required: true, message: '请选择工单类型', trigger: 'change' }],
  title: [{ required: true, message: '请输入标题', trigger: 'blur' }],
}
const statusType = { '待分配': 'info', '进行中': 'primary', '待验收': 'warning', '已完成': 'success', '已关闭': '' }
const saveLoading = ref(false)

const loadData = async () => {
  loading.value = true
  try {
    const res = await getWorkOrders(searchForm)
    list.value = res || []
  } catch (e) {
    ElMessage.error('加载工单数据失败：' + (e.response?.data?.detail || e.message))
    list.value = []
  } finally {
    loading.value = false
  }
}

const loadProjects = async () => {
  projects.value = await getProjects({})
}

const openDialog = (row) => {
  if (row) {
    Object.assign(form, JSON.parse(JSON.stringify(row)))
  } else {
    Object.assign(form, { id: null, project_id: projects.value[0]?.id || '', wo_type: '维修', category: '', title: '', description: '', priority: '中', status: '待分配', location: '' })
  }
  dialogVisible.value = true
}

const handleSave = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  saveLoading.value = true
  try {
    if (form.id) {
      await updateWorkOrder(form.id, form)
      ElMessage.success('更新成功')
    } else {
      await createWorkOrder(form)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    loadData()
  } catch (e) {
    ElMessage.error('保存失败：' + (e.response?.data?.detail || e.message))
  } finally {
    saveLoading.value = false
  }
}

const handleDelete = async (id) => {
  await deleteWorkOrder(id)
  ElMessage.success('删除成功')
  loadData()
}

onMounted(() => { loadProjects(); loadData() })
</script>
