import { createRouter, createWebHistory } from 'vue-router'
import Dashboard from '../views/Dashboard.vue'
import EmailConfig from '../views/EmailConfig.vue'
import ImageConfig from '../views/ImageConfig.vue'
import StaffList from '../views/StaffList.vue'
import Login from '../views/Login.vue'
import { checkLogin } from '@/api'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: Login
  },
  {
    path: '/',
    redirect: '/dashboard'
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: Dashboard,
    meta: { requiresAuth: true }
  },
  {
    path: '/email-config',
    name: 'EmailConfig',
    component: EmailConfig,
    meta: { requiresAuth: true }
  },
  {
    path: '/image-config',
    name: 'ImageConfig',
    component: ImageConfig,
    meta: { requiresAuth: true }
  },
  {
    path: '/staff-list',
    name: 'StaffList',
    component: StaffList,
    meta: { requiresAuth: true }
  }
]

const router = createRouter({
  history: createWebHistory('/birth-email/'),
  routes
})

// 路由守卫
router.beforeEach(async (to, from, next) => {
  // 如果访问登录页，直接放行
  if (to.path === '/login') {
    next()
    return
  }
  
  // 检查是否需要登录
  if (to.meta.requiresAuth) {
    try {
      const res = await checkLogin()
      if (res.data && res.data.logged_in) {
        // 已登录，放行
        next()
      } else {
        // 未登录，跳转到登录页
        next('/login')
      }
    } catch (error) {
      // 检查失败，跳转到登录页
      next('/login')
    }
  } else {
    next()
  }
})

export default router

