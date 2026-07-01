<template>
  <div>
    <el-tabs v-model="activeTab" type="border-card" @tab-change="handleTabChange">
      <el-tab-pane label="消防设施" name="facility">
        <el-card shadow="never">
          <el-form :inline="true" :model="facilitySearch">
            <el-form-item label="关键词"><el-input v-model="facilitySearch.keyword" placeholder="名称/位置" clearable /></el-form-item>
            <el-form-item label="状态">
              <el-select v-model="facilitySearch.status" placeholder="全部" clearable style="width:120px">
                <el-option label="正常" value="正常" />
                <el-option label="异常" value="异常" />
                <el-option label="维修中" value="维修中" />
              </el-select>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="loadFacilities">查询</el-button>
              <el-button type="success" @click="openFacilityDialog()">新增设施</el-button>
            </el-form-item>
          </el-form>

          <el-table :data="facilityList" v-loading="facilityLoading" border empty-text="暂无数据">
            <el-table-column prop="name" label="设施名称" min-width="150" />
            <el-table-column prop="type" label="类型" width="120" />
            <el-table-column prop="location" label="位置" min-width="150" show-overflow-tooltip />
            <el-table-column prop="last_check" label="最近检查" width="120" />
            <el-table-column prop="next_check" label="下次检查" width="120" />
            <el-table-column prop="status" label="状态" width="90">
              <template #default="{row}">
                <el-tag size="small" :type="row.status==='正常'?'success':row.status==='异常'?'danger':'warning'">{{ row.status }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="manager" label="负责人" width="120" />
            <el-table-column label="操作" width="140" fixed="right">
              <template #default="{row}">
                <el-button link type="primary" @click="openFacilityDialog(row)">编辑</el-button>
                <el-button link type="danger" @click="handleFacilityDelete(row.id)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-tab-pane>

      <el-tab-pane label="消防演习" name="drill">
        <el-card shadow="never">
          <el-form :inline="true" :model="drillSearch">
            <el-form-item label="关键词"><el-input v-model="drillSearch.keyword" placeholder="标题" clearable /></el-form-item>
            <el-form-item label="年份">
              <el-date-picker v-model="drillSearch.year" type="year" value-format="YYYY" placeholder="全部" clearable style="width:120px" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="loadDrills">查询</el-button>
              <el-button type="success" @click="openDrillDialog()">新增演习</el-button>
            </el-form-item>
          </el-form>

          <el-table :data="drillList" v-loading="drillLoading" border empty-text="暂无数据">
            <el-table-column prop="title" label="标题" min-width="180" show-overflow-tooltip />
            <el-table-column prop="drill_date" label="演习日期" width="120" />
            <el-table-column prop="participants" label="参与人数" width="100" />
            <el-table-column prop="location" label="演习地点" min-width="150" show-overflow-tooltip />
            <el-table-column prop="summary" label="内容摘要" min-width="200" show-overflow-tooltip />
            <el-table-column prop="organizer" label="组织者" width="120" />
            <el-table-column label="操作" width="140" fixed="right">
              <template #default="{row}">
                <el-button link type="primary" @click="openDrillDialog(row)">编辑</el-button>
                <el-button link type="danger" @click="handleDrillDelete(row.id)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-tab-pane>
    </el-tabs>

    <el-dialog v-model="facilityDialog" :title="facilityForm.id?'编辑设施':'新增设施'" width="560px">
      <el-form :model="facilityForm" :rules="facilityRules" ref="facilityFormRef" label-width="100px">
        <el-form-item label="设施名称" prop="name"><el-input v-model="facilityForm.name" /></el-form-item>
        <el-form-item label="类型" prop="type">
          <el-select v-model="facilityForm.type" style="width:100%">
            <el-option label="灭火器" value="灭火器" />
            <el-option label="消防栓" value="消防栓" />
            <el-option label="喷淋系统" value="喷淋系统" />
            <el-option label="烟感探测器" value="烟感探测器" />
            <el-option label="应急照明" value="应急照明" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
        <el-form-item label="位置" prop="location"><el-input v-model="facilityForm.location" /></el-form-item>
        <el-form-item label="最近检查" prop="last_check"><el-date-picker v-model="facilityForm.last_check" type="date" value-format="YYYY-MM-DD" style="width:100%" /></el-form-item>
        <el-form-item label="下次检查" prop="next_check"><el-date-picker v-model="facilityForm.next_check" type="date" value-format="YYYY-MM-DD" style="width:100%" /></el-form-item>
        <el-form-item label="状态" prop="status">
          <el-select v-model="facilityForm.status" style="width:100%">
            <el-option label="正常" value="正常" />
            <el-option label="异常" value="异常" />
            <el-option label="维修中" value="维修中" />
          </el-select>
        </el-form-item>
        <el-form-item label="负责人" prop="manager"><el-input v-model="facilityForm.manager" /></el-form-item>
        <el-form-item label="备注"><el-input v-model="facilityForm.remark" type="textarea" :rows="2" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="facilityDialog=false">取消</el-button>
        <el-button type="primary" @click="handleFacilitySave" :loading="saveLoading">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="drillDialog" :title="drillForm.id?'编辑演习':'新增演习'" width="560px">
      <el-form :model="drillForm" :rules="drillRules" ref="drillFormRef" label-width="100px">
        <el-form-item label="标题" prop="title"><el-input v-model="drillForm.title" /></el-form-item>
        <el-form-item label="演习日期" prop="drill_date"><el-date-picker v-model="drillForm.drill_date" type="date" value-format="YYYY-MM-DD" style="width:100%" /></el-form-item>
        <el-form-item label="参与人数" prop="participants"><el-input-number v-model="drillForm.participants" :min="0" style="width:100%" /></el-form-item>
        <el-form-item label="演习地点" prop="location"><el-input v-model="drillForm.location" /></el-form-item>
        <el-form-item label="内容摘要" prop="summary"><el-input v-model="drillForm.summary" type="textarea" :rows="3" /></el-form-item>
        <el-form-item label="组织者" prop="organizer"><el-input v-model="drillForm.organizer" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="drillDialog=false">取消</el-button>
        <el-button type="primary" @click="handleDrillSave" :loading="saveLoading">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getFireFacilities, createFireFacility, updateFireFacility, deleteFireFacility, getFireDrills, createFireDrill, updateFireDrill, deleteFireDrill } from '../../api/fire'

const activeTab = ref('facility')

const facilityLoading = ref(false)
const facilityList = ref([])
const facilitySearch = reactive({ keyword: '', status: '' })
const facilityDialog = ref(false)
const facilityFormRef = ref()
const facilityForm = reactive({ id: null, name: '', type: '灭火器', location: '', last_check: '', next_check: '', status: '正常', manager: '', remark: '' })
const facilityRules = {
  name: [{ required: true, message: '请输入设施名称', trigger: 'blur' }],
  type: [{ required: true, message: '请选择类型', trigger: 'change' }],
  location: [{ required: true, message: '请输入位置', trigger: 'blur' }],
}

const drillLoading = ref(false)
const drillList = ref([])
const drillSearch = reactive({ keyword: '', year: '' })
const drillDialog = ref(false)
const drillFormRef = ref()
const drillForm = reactive({ id: null, title: '', drill_date: '', participants: 0, location: '', summary: '', organizer: '' })
const drillRules = {
  title: [{ required: true, message: '请输入标题', trigger: 'blur' }],
  drill_date: [{ required: true, message: '请选择演习日期', trigger: 'change' }],
  location: [{ required: true, message: '请输入演习地点', trigger: 'blur' }],
}

const saveLoading = ref(false)

const loadFacilities = async () => {
  facilityLoading.value = true
  try {
    const res = await getFireFacilities(facilitySearch)
    facilityList.value = res || []
  } catch (e) {
    ElMessage.error('加载消防设施数据失败：' + (e.response?.data?.detail || e.message))
    facilityList.value = []
  } finally {
    facilityLoading.value = false
  }
}

const loadDrills = async () => {
  drillLoading.value = true
  try {
    const res = await getFireDrills(drillSearch)
    drillList.value = res || []
  } catch (e) {
    ElMessage.error('加载消防演习数据失败：' + (e.response?.data?.detail || e.message))
    drillList.value = []
  } finally {
    drillLoading.value = false
  }
}

const handleTabChange = (tab) => {
  if (tab === 'facility') loadFacilities()
  else loadDrills()
}

const openFacilityDialog = (row) => {
  if (row) Object.assign(facilityForm, JSON.parse(JSON.stringify(row)))
  else Object.assign(facilityForm, { id: null, name: '', type: '灭火器', location: '', last_check: '', next_check: '', status: '正常', manager: '', remark: '' })
  facilityDialog.value = true
}

const openDrillDialog = (row) => {
  if (row) Object.assign(drillForm, JSON.parse(JSON.stringify(row)))
  else Object.assign(drillForm, { id: null, title: '', drill_date: '', participants: 0, location: '', summary: '', organizer: '' })
  drillDialog.value = true
}

const handleFacilitySave = async () => {
  const valid = await facilityFormRef.value.validate().catch(() => false)
  if (!valid) return
  saveLoading.value = true
  try {
    if (facilityForm.id) {
      await updateFireFacility(facilityForm.id, facilityForm)
      ElMessage.success('更新成功')
    } else {
      await createFireFacility(facilityForm)
      ElMessage.success('创建成功')
    }
    facilityDialog.value = false
    loadFacilities()
  } catch (e) {
    ElMessage.error('保存失败：' + (e.response?.data?.detail || e.message))
  } finally {
    saveLoading.value = false
  }
}

const handleDrillSave = async () => {
  const valid = await drillFormRef.value.validate().catch(() => false)
  if (!valid) return
  saveLoading.value = true
  try {
    if (drillForm.id) {
      await updateFireDrill(drillForm.id, drillForm)
      ElMessage.success('更新成功')
    } else {
      await createFireDrill(drillForm)
      ElMessage.success('创建成功')
    }
    drillDialog.value = false
    loadDrills()
  } catch (e) {
    ElMessage.error('保存失败：' + (e.response?.data?.detail || e.message))
  } finally {
    saveLoading.value = false
  }
}

const handleFacilityDelete = async (id) => {
  try {
    await deleteFireFacility(id)
    ElMessage.success('删除成功')
    loadFacilities()
  } catch (e) {
    ElMessage.error('删除失败：' + (e.response?.data?.detail || e.message))
  }
}

const handleDrillDelete = async (id) => {
  try {
    await deleteFireDrill(id)
    ElMessage.success('删除成功')
    loadDrills()
  } catch (e) {
    ElMessage.error('删除失败：' + (e.response?.data?.detail || e.message))
  }
}

onMounted(loadFacilities)
</script>
