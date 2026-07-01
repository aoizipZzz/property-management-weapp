<template>
  <div>
    <el-tabs v-model="activeTab" type="border-card" @tab-change="handleTabChange">
      <el-tab-pane label="访客管理" name="visitor">
        <el-card shadow="never">
          <el-form :inline="true" :model="visitorSearch">
            <el-form-item label="关键词"><el-input v-model="visitorSearch.keyword" placeholder="姓名/电话" clearable /></el-form-item>
            <el-form-item label="状态">
              <el-select v-model="visitorSearch.status" placeholder="全部" clearable style="width:120px">
                <el-option label="待审核" value="待审核" />
                <el-option label="已通过" value="已通过" />
                <el-option label="已离开" value="已离开" />
              </el-select>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="loadVisitors">查询</el-button>
              <el-button type="success" @click="openVisitorDialog()">新增访客</el-button>
            </el-form-item>
          </el-form>

          <el-table :data="visitorList" v-loading="visitorLoading" border empty-text="暂无数据">
            <el-table-column prop="name" label="姓名" width="120" />
            <el-table-column prop="phone" label="电话" width="130" />
            <el-table-column prop="id_card" label="身份证号" width="180" />
            <el-table-column prop="purpose" label="来访事由" min-width="150" show-overflow-tooltip />
            <el-table-column prop="status" label="状态" width="90">
              <template #default="{row}">
                <el-tag size="small" :type="row.status==='已通过'?'success':row.status==='待审核'?'warning':'info'">{{ row.status }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="receptionist" label="接待人" width="120" />
            <el-table-column prop="visit_time" label="来访时间" width="160" />
            <el-table-column label="操作" width="140" fixed="right">
              <template #default="{row}">
                <el-button link type="primary" @click="openVisitorDialog(row)">编辑</el-button>
                <el-button link type="danger" @click="handleVisitorDelete(row.id)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-tab-pane>

      <el-tab-pane label="车辆管理" name="vehicle">
        <el-card shadow="never">
          <el-form :inline="true" :model="vehicleSearch">
            <el-form-item label="关键词"><el-input v-model="vehicleSearch.keyword" placeholder="车牌号/车主" clearable /></el-form-item>
            <el-form-item label="状态">
              <el-select v-model="vehicleSearch.status" placeholder="全部" clearable style="width:120px">
                <el-option label="有效" value="有效" />
                <el-option label="过期" value="过期" />
                <el-option label="禁用" value="禁用" />
              </el-select>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="loadVehicles">查询</el-button>
              <el-button type="success" @click="openVehicleDialog()">新增车辆</el-button>
            </el-form-item>
          </el-form>

          <el-table :data="vehicleList" v-loading="vehicleLoading" border empty-text="暂无数据">
            <el-table-column prop="plate_no" label="车牌号" width="130" />
            <el-table-column prop="owner" label="车主" width="120" />
            <el-table-column prop="type" label="类型" width="100">
              <template #default="{row}">
                <el-tag size="small">{{ row.type }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="valid_start" label="有效期开始" width="120" />
            <el-table-column prop="valid_end" label="有效期结束" width="120" />
            <el-table-column prop="status" label="状态" width="90">
              <template #default="{row}">
                <el-tag size="small" :type="row.status==='有效'?'success':row.status==='过期'?'warning':'danger'">{{ row.status }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="contact" label="联系电话" width="130" />
            <el-table-column label="操作" width="140" fixed="right">
              <template #default="{row}">
                <el-button link type="primary" @click="openVehicleDialog(row)">编辑</el-button>
                <el-button link type="danger" @click="handleVehicleDelete(row.id)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-tab-pane>
    </el-tabs>

    <el-dialog v-model="visitorDialog" :title="visitorForm.id?'编辑访客':'新增访客'" width="560px">
      <el-form :model="visitorForm" :rules="visitorRules" ref="visitorFormRef" label-width="100px">
        <el-form-item label="姓名" prop="name"><el-input v-model="visitorForm.name" /></el-form-item>
        <el-form-item label="电话" prop="phone"><el-input v-model="visitorForm.phone" /></el-form-item>
        <el-form-item label="身份证号" prop="id_card"><el-input v-model="visitorForm.id_card" /></el-form-item>
        <el-form-item label="来访事由" prop="purpose"><el-input v-model="visitorForm.purpose" type="textarea" :rows="2" /></el-form-item>
        <el-form-item label="状态" prop="status">
          <el-select v-model="visitorForm.status" style="width:100%">
            <el-option label="待审核" value="待审核" />
            <el-option label="已通过" value="已通过" />
            <el-option label="已离开" value="已离开" />
          </el-select>
        </el-form-item>
        <el-form-item label="接待人" prop="receptionist"><el-input v-model="visitorForm.receptionist" /></el-form-item>
        <el-form-item label="来访时间" prop="visit_time"><el-date-picker v-model="visitorForm.visit_time" type="datetime" value-format="YYYY-MM-DD HH:mm:ss" style="width:100%" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="visitorDialog=false">取消</el-button>
        <el-button type="primary" @click="handleVisitorSave" :loading="saveLoading">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="vehicleDialog" :title="vehicleForm.id?'编辑车辆':'新增车辆'" width="560px">
      <el-form :model="vehicleForm" :rules="vehicleRules" ref="vehicleFormRef" label-width="100px">
        <el-form-item label="车牌号" prop="plate_no"><el-input v-model="vehicleForm.plate_no" /></el-form-item>
        <el-form-item label="车主" prop="owner"><el-input v-model="vehicleForm.owner" /></el-form-item>
        <el-form-item label="类型" prop="type">
          <el-select v-model="vehicleForm.type" style="width:100%">
            <el-option label="业主车辆" value="业主车辆" />
            <el-option label="访客车辆" value="访客车辆" />
            <el-option label="员工车辆" value="员工车辆" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
        <el-form-item label="有效期开始" prop="valid_start"><el-date-picker v-model="vehicleForm.valid_start" type="date" value-format="YYYY-MM-DD" style="width:100%" /></el-form-item>
        <el-form-item label="有效期结束" prop="valid_end"><el-date-picker v-model="vehicleForm.valid_end" type="date" value-format="YYYY-MM-DD" style="width:100%" /></el-form-item>
        <el-form-item label="状态" prop="status">
          <el-select v-model="vehicleForm.status" style="width:100%">
            <el-option label="有效" value="有效" />
            <el-option label="过期" value="过期" />
            <el-option label="禁用" value="禁用" />
          </el-select>
        </el-form-item>
        <el-form-item label="联系电话" prop="contact"><el-input v-model="vehicleForm.contact" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="vehicleDialog=false">取消</el-button>
        <el-button type="primary" @click="handleVehicleSave" :loading="saveLoading">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getVisitors, createVisitor, updateVisitor, deleteVisitor, getVehicles, createVehicle, updateVehicle, deleteVehicle } from '../../api/security'

const activeTab = ref('visitor')

const visitorLoading = ref(false)
const visitorList = ref([])
const visitorSearch = reactive({ keyword: '', status: '' })
const visitorDialog = ref(false)
const visitorFormRef = ref()
const visitorForm = reactive({ id: null, name: '', phone: '', id_card: '', purpose: '', status: '待审核', receptionist: '', visit_time: '' })
const visitorRules = {
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  phone: [{ required: true, message: '请输入电话', trigger: 'blur' }],
  id_card: [{ required: true, message: '请输入身份证号', trigger: 'blur' }],
  purpose: [{ required: true, message: '请输入来访事由', trigger: 'blur' }],
}

const vehicleLoading = ref(false)
const vehicleList = ref([])
const vehicleSearch = reactive({ keyword: '', status: '' })
const vehicleDialog = ref(false)
const vehicleFormRef = ref()
const vehicleForm = reactive({ id: null, plate_no: '', owner: '', type: '业主车辆', valid_start: '', valid_end: '', status: '有效', contact: '' })
const vehicleRules = {
  plate_no: [{ required: true, message: '请输入车牌号', trigger: 'blur' }],
  owner: [{ required: true, message: '请输入车主', trigger: 'blur' }],
  type: [{ required: true, message: '请选择类型', trigger: 'change' }],
}

const saveLoading = ref(false)

const loadVisitors = async () => {
  visitorLoading.value = true
  try {
    const res = await getVisitors(visitorSearch)
    visitorList.value = res || []
  } catch (e) {
    ElMessage.error('加载访客数据失败：' + (e.response?.data?.detail || e.message))
    visitorList.value = []
  } finally {
    visitorLoading.value = false
  }
}

const loadVehicles = async () => {
  vehicleLoading.value = true
  try {
    const res = await getVehicles(vehicleSearch)
    vehicleList.value = res || []
  } catch (e) {
    ElMessage.error('加载车辆数据失败：' + (e.response?.data?.detail || e.message))
    vehicleList.value = []
  } finally {
    vehicleLoading.value = false
  }
}

const handleTabChange = (tab) => {
  if (tab === 'visitor') loadVisitors()
  else loadVehicles()
}

const openVisitorDialog = (row) => {
  if (row) Object.assign(visitorForm, JSON.parse(JSON.stringify(row)))
  else Object.assign(visitorForm, { id: null, name: '', phone: '', id_card: '', purpose: '', status: '待审核', receptionist: '', visit_time: '' })
  visitorDialog.value = true
}

const openVehicleDialog = (row) => {
  if (row) Object.assign(vehicleForm, JSON.parse(JSON.stringify(row)))
  else Object.assign(vehicleForm, { id: null, plate_no: '', owner: '', type: '业主车辆', valid_start: '', valid_end: '', status: '有效', contact: '' })
  vehicleDialog.value = true
}

const handleVisitorSave = async () => {
  const valid = await visitorFormRef.value.validate().catch(() => false)
  if (!valid) return
  saveLoading.value = true
  try {
    if (visitorForm.id) {
      await updateVisitor(visitorForm.id, visitorForm)
      ElMessage.success('更新成功')
    } else {
      await createVisitor(visitorForm)
      ElMessage.success('创建成功')
    }
    visitorDialog.value = false
    loadVisitors()
  } catch (e) {
    ElMessage.error('保存失败：' + (e.response?.data?.detail || e.message))
  } finally {
    saveLoading.value = false
  }
}

const handleVehicleSave = async () => {
  const valid = await vehicleFormRef.value.validate().catch(() => false)
  if (!valid) return
  saveLoading.value = true
  try {
    if (vehicleForm.id) {
      await updateVehicle(vehicleForm.id, vehicleForm)
      ElMessage.success('更新成功')
    } else {
      await createVehicle(vehicleForm)
      ElMessage.success('创建成功')
    }
    vehicleDialog.value = false
    loadVehicles()
  } catch (e) {
    ElMessage.error('保存失败：' + (e.response?.data?.detail || e.message))
  } finally {
    saveLoading.value = false
  }
}

const handleVisitorDelete = async (id) => {
  try {
    await deleteVisitor(id)
    ElMessage.success('删除成功')
    loadVisitors()
  } catch (e) {
    ElMessage.error('删除失败：' + (e.response?.data?.detail || e.message))
  }
}

const handleVehicleDelete = async (id) => {
  try {
    await deleteVehicle(id)
    ElMessage.success('删除成功')
    loadVehicles()
  } catch (e) {
    ElMessage.error('删除失败：' + (e.response?.data?.detail || e.message))
  }
}

onMounted(loadVisitors)
</script>
