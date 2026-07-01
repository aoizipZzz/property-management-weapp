import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '../stores/user'

const routes = [
  { path: '/login', name: 'Login', component: () => import('../views/Login.vue') },
  {
    path: '/',
    component: () => import('../views/Layout.vue'),
    redirect: '/dashboard',
    children: [
      { path: 'dashboard', name: 'Dashboard', component: () => import('../views/dashboard/Index.vue'), meta: { title: '驾驶舱' } },
      { path: 'projects', name: 'Projects', component: () => import('../views/project/Index.vue'), meta: { title: '项目管理' } },
      { path: 'work-orders', name: 'WorkOrders', component: () => import('../views/workorder/Index.vue'), meta: { title: '工单管理' } },
      { path: 'equipment', name: 'Equipment', component: () => import('../views/equipment/Index.vue'), meta: { title: '设备设施' } },
      { path: 'users', name: 'Users', component: () => import('../views/system/User.vue'), meta: { title: '用户管理' } },
      { path: 'security', name: 'Security', component: () => import('../views/security/Index.vue'), meta: { title: '安保管理' } },
      { path: 'fire', name: 'Fire', component: () => import('../views/fire/Index.vue'), meta: { title: '消防管理' } },
      { path: 'patrol', name: 'Patrol', component: () => import('../views/patrol/Index.vue'), meta: { title: '巡更管理' } },
    ]
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  if (to.path !== '/login' && !userStore.token) {
    next('/login')
  } else {
    next()
  }
})

export default router
