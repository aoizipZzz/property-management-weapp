<template>
  <div>
    <el-card shadow="never">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="项目名称">
          <el-input v-model="searchForm.keyword" placeholder="搜索项目" clearable />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="全部" clearable>
            <el-option label="运营中" value="运营中" />
            <el-option label="即将到期" value="即将到期" />
            <el-option label="已归档" value="已归档" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">查询</el-button>
          <el-button type="success" @click="openDialog()">新建项目</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="list" v-loading="loading" border empty-text="暂无数据">
        <el-table-column prop="name" label="项目名称" min-width="150" />
        <el-table-column prop="project_type" label="类型" width="100" />
        <el-table-column prop="address" label="地址" min-width="180" show-overflow-tooltip />
        <el-table-column prop="contract_start" label="合同开始" width="110" />
        <el-table-column prop="contract_end" label="合同结束" width="110" />
        <el-table-column prop="status" label="状态" width="90">
          <template #default="{row}">
            <el-tag :type="row.status==='运营中'?'success':row.status==='即将到期'?'warning':'info'">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="area_size" label="建筑面积" width="100">
          <template #default="{row}">{{ row.area_size }}㎡</template>
        </el-table-column>
        <el-table-column label="操作" width="160" fixed="right">
          <template #default="{row}">
            <el-button link type="primary" @click="openDialog(row)">编辑</el-button>
            <el-popconfirm title="确认删除？" @confirm="handleDelete(row.id)">
              <template #reference><el-button link type="danger">删除</el-button></template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑项目' : '新建项目'" width="600px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="项目名称" prop="name"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="项目类型" prop="project_type">
          <el-select v-model="form.project_type" style="width:100%">
            <el-option label="行政中心" value="行政中心" />
            <el-option label="文化场馆" value="文化场馆" />
            <el-option label="学校" value="学校" />
            <el-option label="医院" value="医院" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
        <el-form-item label="地址" prop="address"><el-input v-model="form.address" /></el-form-item>
        <el-form-item label="合同开始"><el-date-picker v-model="form.contract_start" type="date" value-format="YYYY-MM-DD" style="width:100%" /></el-form-item>
        <el-form-item label="合同结束"><el-date-picker v-model="form.contract_end" type="date" value-format="YYYY-MM-DD" style="width:100%" /></el-form-item>
        <el-form-item label="建筑面积"><el-input-number v-model="form.area_size" :min="0" style="width:100%" /></el-form-item>
        <el-form-item label="启用模块">
          <el-checkbox-group v-model="form.func_modules">
            <el-checkbox label="维修" />
            <el-checkbox label="保洁" />
            <el-checkbox label="安保" />
            <el-checkbox label="消防" />
            <el-checkbox label="设备" />
            <el-checkbox label="绿化" />
          </el-checkbox-group>
        </el-form-item>
        <el-form-item label="备注"><el-input v-model="form.description" type="textarea" :rows="3" /></el-form-item>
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
import { getProjects, createProject, updateProject, deleteProject } from '../../api/project'

const loading = ref(false)
const list = ref([])
const searchForm = reactive({ keyword: '', status: '' })
const dialogVisible = ref(false)
const formRef = ref()
const form = reactive({ id: null, name: '', project_type: '行政中心', address: '', contract_start: '', contract_end: '', area_size: 0, func_modules: ['维修','保洁','安保','消防','设备'], description: '' })
const rules = {
  name: [{ required: true, message: '请输入项目名称', trigger: 'blur' }],
  project_type: [{ required: true, message: '请选择项目类型', trigger: 'change' }],
  address: [{ required: true, message: '请输入地址', trigger: 'blur' }],
}
const saveLoading = ref(false)

const loadData = async () => {
  loading.value = true
  try {
    const res = await getProjects(searchForm)
    list.value = res || []
  } catch (e) {
    ElMessage.error('加载项目数据失败：' + (e.response?.data?.detail || e.message))
    list.value = []
  } finally {
    loading.value = false
  }
}

const openDialog = (row) => {
  if (row) {
    Object.assign(form, JSON.parse(JSON.stringify(row)))
  } else {
    Object.assign(form, { id: null, name: '', project_type: '行政中心', address: '', contract_start: '', contract_end: '', area_size: 0, func_modules: ['维修','保洁','安保','消防','设备'], description: '' })
  }
  dialogVisible.value = true
}

const handleSave = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  saveLoading.value = true
  try {
    if (form.id) {
      await updateProject(form.id, form)
      ElMessage.success('更新成功')
    } else {
      await createProject(form)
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
  await deleteProject(id)
  ElMessage.success('删除成功')
  loadData()
}

onMounted(loadData)
</script>
