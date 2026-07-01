<template>
  <el-container class="layout">
    <el-aside width="220px" class="aside">
      <div class="logo">
        <el-icon size="28" color="#fff"><OfficeBuilding /></el-icon>
        <span>物业管理系统</span>
      </div>
      <el-menu :default-active="route.path" router class="menu" background-color="#001529" text-color="#bfcbd9" active-text-color="#409EFF">
        <el-menu-item index="/dashboard">
          <el-icon><DataLine /></el-icon>
          <span>驾驶舱</span>
        </el-menu-item>
        <el-menu-item index="/projects">
          <el-icon><OfficeBuilding /></el-icon>
          <span>项目管理</span>
        </el-menu-item>
        <el-menu-item index="/work-orders">
          <el-icon><Tickets /></el-icon>
          <span>工单管理</span>
        </el-menu-item>
        <el-menu-item index="/equipment">
          <el-icon><Tools /></el-icon>
          <span>设备设施</span>
        </el-menu-item>
        <el-menu-item index="/users">
          <el-icon><UserFilled /></el-icon>
          <span>用户管理</span>
        </el-menu-item>
        <el-menu-item index="/security">
          <el-icon><Shield /></el-icon>
          <span>安保管理</span>
        </el-menu-item>
        <el-menu-item index="/fire">
          <el-icon><FirstAidKit /></el-icon>
          <span>消防管理</span>
        </el-menu-item>
        <el-menu-item index="/patrol">
          <el-icon><MapLocation /></el-icon>
          <span>巡更管理</span>
        </el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="header">
        <div class="breadcrumb">
          <span style="font-size:18px;font-weight:bold">{{ route.meta.title || '驾驶舱' }}</span>
        </div>
        <div class="user">
          <el-dropdown @command="handleCommand">
            <span class="el-dropdown-link">
              {{ userStore.userInfo.real_name || userStore.userInfo.username }}
              <el-icon class="el-icon--right"><arrow-down /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>
      <el-main class="main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const handleCommand = (cmd) => {
  if (cmd === 'logout') {
    userStore.logout()
    router.push('/login')
  }
}
</script>

<style scoped>
.layout { height: 100vh; }
.aside { background: #001529; color: #fff; }
.logo { height: 60px; display: flex; align-items: center; justify-content: center; gap: 10px; font-size: 18px; font-weight: bold; border-bottom: 1px solid rgba(255,255,255,0.1); }
.menu { border-right: none; }
.header { background: #fff; display: flex; align-items: center; justify-content: space-between; box-shadow: 0 1px 4px rgba(0,0,0,0.08); z-index: 10; }
.user { cursor: pointer; color: #606266; }
.main { background: #f0f2f5; padding: 20px; overflow-y: auto; }
</style>
