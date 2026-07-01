<template>
  <div>
    <el-card shadow="never">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="设备类别">
          <el-select v-model="searchForm.category" placeholder="全部" clearable style="width:120px">
            <el-option label="暖通" value="暖通" />
            <el-option label="电梯" value="电梯" />
            <el-option label="给排水" value="给排水" />
            <el-option label="配电" value="配电" />
            <el-option label="消防" value="消防" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="全部" clearable style="width:120px">
            <el-option label="正常" value="正常" />
            <el-option label="故障" value="故障" />
            <el-option label="维修中" value="维修中" />
            <el-option label="报废" value="报废" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键词"><el-input v-model="searchForm.keyword" placeholder="名称/编号" clearable /></el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">查询</el-button>
          <el-button type="success" @click="openDialog()">登记设备</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="list" v-loading="loading" border empty-text="暂无数据">
        <el-table-column prop="code" label="设备编号" width="120" />
        <el-table-column prop="name" label="设备名称" min-width="150" />
        <el-table-column prop="category" label="类别" width="90" />
        <el-table-column prop="brand" label="品牌" width="100" />
        <el-table-column prop="model" label="型号" width="100" />
        <el-table-column prop="location" label="安装位置" min-width="140" />
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{row}">
            <el-tag size="small" :type="row.status==='正常'?'success':row.status==='故障'?'danger':'warning'">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="warranty_end" label="保修到期" width="110" />
        <el-table-column label="操作" width="140" fixed="right">
          <template #default="{row}">
            <el-button link type="primary" @click="openDialog(row)">编辑</el-button>
            <el-button link type="danger" @click="handleDelete(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="form.id?'编辑设备':'登记设备'" width="600px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="项目" prop="project_id">
          <el-select v-model="form.project_id" style="width:100%">
            <el-option v-for="p in projects" :key="p.id" :label="p.name" :value="p.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="设备名称" prop="name"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="设备编号" prop="code"><el-input v-model="form.code" /></el-form-item>
        <el-form-item label="类别" prop="category">
          <el-select v-model="form.category" style="width:100%">
            <el-option label="暖通" value="暖通" />
            <el-option label="电梯" value="电梯" />
            <el-option label="给排水" value="给排水" />
            <el-option label="配电" value="配电" />
            <el-option label="消防" value="消防" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
        <el-form-item label="品牌"><el-input v-model="form.brand" /></el-form-item>
        <el-form-item label="型号"><el-input v-model="form.model" /></el-form-item>
        <el-form-item label="安装位置"><el-input v-model="form.location" /></el-form-item>
        <el-form-item label="状态">
          <el-radio-group v-model="form.status">
            <el-radio-button label="正常" />
            <el-radio-button label="故障" />
            <el-radio-button label="维修中" />
            <el-radio-button label="报废" />
          </el-radio-group>
        </el-form-item>
        <el-form-item label="保修到期"><el-date-picker v-model="form.warranty_end" type="date" value-format="YYYY-MM-DD" style="width:100%" /></el-form-item>
        <el-form-item label="供应商"><el-input v-model="form.supplier" /></el-form-item>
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
import { getEquipment, createEquipment, updateEquipment, deleteEquipment } from '../../api/equipment'
import { getProjects } from '../../api/project'

const loading = ref(false)
const list = ref([])
const projects = ref([])
const searchForm = reactive({ category: '', status: '', keyword: '' })
const dialogVisible = ref(false)
const formRef = ref()
const form = reactive({ id: null, project_id: '', name: '', code: '', category: '暖通', brand: '', model: '', location: '', status: '正常', warranty_end: '', supplier: '' })
const rules = {
  project_id: [{ required: true, message: '请选择项目', trigger: 'change' }],
  name: [{ required: true, message: '请输入设备名称', trigger: 'blur' }],
  code: [{ required: true, message: '请输入设备编号', trigger: 'blur' }],
  category: [{ required: true, message: '请选择类别', trigger: 'change' }],
}
const saveLoading = ref(false)

const loadData = async () => {
  loading.value = true
  try {
    const res = await getEquipment(searchForm)
    list.value = res || []
  } catch (e) {
    ElMessage.error('加载设备数据失败：' + (e.response?.data?.detail || e.message))
    list.value = []
  } finally {
    loading.value = false
  }
}
const loadProjects = async () => { projects.value = await getProjects({}) }

const openDialog = (row) => {
  if (row) Object.assign(form, JSON.parse(JSON.stringify(row)))
  else Object.assign(form, { id: null, project_id: projects.value[0]?.id || '', name: '', code: '', category: '暖通', brand: '', model: '', location: '', status: '正常', warranty_end: '', supplier: '' })
  dialogVisible.value = true
}

const handleSave = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  saveLoading.value = true
  try {
    if (form.id) {
      await updateEquipment(form.id, form)
      ElMessage.success('更新成功')
    } else {
      await createEquipment(form)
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
const handleDelete = async (id) => { await deleteEquipment(id); ElMessage.success('删除成功'); loadData() }

onMounted(() => { loadProjects(); loadData() })
</script>
