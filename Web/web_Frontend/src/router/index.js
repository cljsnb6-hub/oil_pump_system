import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { useDeviceStore } from '../stores/device'

// 路由配置
const routes = [
  {
    path: '/',
    redirect: '/login'
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/dashboard',
    component: () => import('../views/Layout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'Dashboard',
        component: () => import('../views/Dashboard.vue')
      },
      {
        path: 'device-manage',
        name: 'DeviceManage',
        component: () => import('../views/DeviceManage.vue')
      },
      {
        path: 'param-user',
        name: 'ParamUser',
        component: () => import('../views/ParamUser.vue')
      },

      {
        path: 'io-monitor',
        name: 'IOMonitor',
        component: () => import('../views/IOMonitor.vue')
      },
      {
        path: 'operation-log',
        name: 'OperationLog',
        component: () => import('../views/OperationLog.vue')
      },
      {
        path: 'alarm',
        name: 'Alarm',
        component: () => import('../views/Alarm.vue')
      },
      {
        path: 'test-api',
        name: 'TestApi',
        component: () => import('../views/TestApi.vue')
      },
      {
        path: 'test-all-api',
        name: 'TestAllAPI',
        component: () => import('../views/TestAllAPI.vue')
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  // 从localStorage直接获取登录状态，避免在路由守卫中使用组合式API
  const token = localStorage.getItem('token')
  const userStr = localStorage.getItem('user')
  const user = userStr ? JSON.parse(userStr) : null
  const isAuthenticated = !!token
  const userRole = user?.role || 'user'
  
  // 处理device_id参数
  const deviceId = to.query.device_id
  if (deviceId) {
    // 存储device_id到localStorage，以便组件加载时使用
    localStorage.setItem('currentDeviceId', deviceId)
  }
  
  // 不需要认证的页面
  if (!to.meta.requiresAuth) {
    next()
    return
  }
  
  // 需要认证的页面
  if (!isAuthenticated) {
    next('/login')
    return
  }
  
  // 需要管理员权限的页面
  if (to.meta.requiresAdmin && userRole !== 'admin') {
    next('/')
    return
  }
  
  next()
})

export default router