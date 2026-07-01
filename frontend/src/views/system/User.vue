<template>
  <div>
    <el-card shadow="never">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="关键词"><el-input v-model="searchForm.keyword" placeholder="用户名/姓名" clearable /></el-form-item>
        <el-form-item><el-button type="primary" @click="loadData">查询</el-button><el-button type="success" @click="openDialog()">新建用户</el-button></el-form-item>
      </el-form>
      <el-table :data="list" v-loading="loading" border empty-text="暂无数据">
        <el-table-column prop="username" label="用户名" width="120" />
        <el-table-column prop="real_name" label="姓名" width="120" />
        <el-table-column prop="phone" label="手机" width="130" />
        <el-table-column prop="email" label="邮箱" min-width="160" />
        <el-table-column prop="role.name" label="角色" width="110" />
        <el-table-column prop="is_active" label="状态" width="80">
          <template #default="{row}"><el-tag :type="row.is_active?'success':'info'">{{ row.is_active?'正常':'禁用' }}</el-tag></template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="160" />
        <el-table-column label="操作" width="140" fixed="right">
          <template #default="{row}">
            <el-button link type="primary" @click="openDialog(row)">编辑</el-button>
            <el-button link type="danger" @click="handleDelete(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="form.id?'编辑用户':'新建用户'" width="500px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="80px">
        <el-form-item label="用户名" prop="username"><el-input v-model="form.username" :disabled="!!form.id" /></el-form-item>
        <el-form-item label="姓名" prop="real_name"><el-input v-model="form.real_name" /></el-form-item>
        <el-form-item label="手机" prop="phone"><el-input v-model="form.phone" /></el-form-item>
        <el-form-item label="邮箱"><el-input v-model="form.email" /></el-form-item>
        <el-form-item label="角色" prop="role_id">
          <el-select v-model="form.role_id" style="width:100%">
            <el-option v-for="r in roles" :key="r.id" :label="r.name" :value="r.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="密码" prop="password" v-if="!form.id"><el-input v-model="form.password" type="password" show-password /></el-form-item>
        <el-form-item label="状态">
          <el-switch v-model="form.is_active" active-text="正常" inactive-text="禁用" />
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
import { getUsers, createUser, updateUser, deleteUser, getRoles } from '../../api/user'

const loading = ref(false)
const list = ref([])
const roles = ref([])
const searchForm = reactive({ keyword: '' })
const dialogVisible = ref(false)
const formRef = ref()
const form = reactive({ id: null, username: '', real_name: '', phone: '', email: '', role_id: 2, password: '', is_active: true })
const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  real_name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  phone: [{ required: true, message: '请输入手机', trigger: 'blur' }],
  role_id: [{ required: true, message: '请选择角色', trigger: 'change' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
}
const saveLoading = ref(false)

const loadData = async () => {
  loading.value = true
  try {
    list.value = await getUsers(searchForm) || []
  } catch (e) {
    ElMessage.error('加载用户数据失败：' + (e.response?.data?.detail || e.message))
    list.value = []
  } finally {
    loading.value = false
  }
}
const loadRoles = async () => { roles.value = await getRoles() }

const openDialog = (row) => {
  if (row) Object.assign(form, JSON.parse(JSON.stringify(row)), { password: '' })
  else Object.assign(form, { id: null, username: '', real_name: '', phone: '', email: '', role_id: 2, password: '', is_active: true })
  dialogVisible.value = true
}

const handleSave = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  saveLoading.value = true
  try {
    if (form.id) {
      await updateUser(form.id, form)
      ElMessage.success('更新成功')
    } else {
      await createUser(form)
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
const handleDelete = async (id) => { await deleteUser(id); ElMessage.success('删除成功'); loadData() }

onMounted(() => { loadRoles(); loadData() })
</script>
