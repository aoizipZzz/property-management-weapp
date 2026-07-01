<template>
  <div>
    <el-card shadow="never">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="路线名称"><el-input v-model="searchForm.name" placeholder="路线名称" clearable /></el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="全部" clearable style="width:120px">
            <el-option label="启用" value="启用" />
            <el-option label="停用" value="停用" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">查询</el-button>
          <el-button type="success" @click="openDialog()">新增路线</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="list" v-loading="loading" border empty-text="暂无数据">
        <el-table-column prop="name" label="路线名称" min-width="150" />
        <el-table-column prop="description" label="描述" min-width="200" show-overflow-tooltip />
        <el-table-column prop="status" label="状态" width="90">
          <template #default="{row}">
            <el-tag size="small" :type="row.status==='启用'?'success':'info'">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="points" label="点位数" width="90">
          <template #default="{row}">
            {{ row.points ? row.points.length : 0 }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="140" fixed="right">
          <template #default="{row}">
            <el-button link type="primary" @click="openDialog(row)">编辑</el-button>
            <el-button link type="danger" @click="handleDelete(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="form.id?'编辑路线':'新增路线'" width="560px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="路线名称" prop="name"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="描述" prop="description"><el-input v-model="form.description" type="textarea" :rows="2" /></el-form-item>
        <el-form-item label="状态" prop="status">
          <el-select v-model="form.status" style="width:100%">
            <el-option label="启用" value="启用" />
            <el-option label="停用" value="停用" />
          </el-select>
        </el-form-item>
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
import { getPatrols, createPatrol, updatePatrol, deletePatrol } from '../../api/patrol'

const loading = ref(false)
const list = ref([])
const searchForm = reactive({ name: '', status: '' })
const dialogVisible = ref(false)
const formRef = ref()
const form = reactive({ id: null, name: '', description: '', status: '启用' })
const rules = {
  name: [{ required: true, message: '请输入路线名称', trigger: 'blur' }],
}
const saveLoading = ref(false)

const loadData = async () => {
  loading.value = true
  try {
    const res = await getPatrols(searchForm)
    list.value = res || []
  } catch (e) {
    ElMessage.error('加载巡更数据失败：' + (e.response?.data?.detail || e.message))
    list.value = []
  } finally {
    loading.value = false
  }
}

const openDialog = (row) => {
  if (row) Object.assign(form, JSON.parse(JSON.stringify(row)))
  else Object.assign(form, { id: null, name: '', description: '', status: '启用' })
  dialogVisible.value = true
}

const handleSave = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  saveLoading.value = true
  try {
    if (form.id) {
      await updatePatrol(form.id, form)
      ElMessage.success('更新成功')
    } else {
      await createPatrol(form)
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
  try {
    await deletePatrol(id)
    ElMessage.success('删除成功')
    loadData()
  } catch (e) {
    ElMessage.error('删除失败：' + (e.response?.data?.detail || e.message))
  }
}

onMounted(loadData)
</script>
