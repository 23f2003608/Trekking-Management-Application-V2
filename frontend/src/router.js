import { createRouter, createWebHistory } from 'vue-router'
import Login from './components/auth/Login.vue' 
import Register from './components/auth/Register.vue'
import AdminDashboard from './components/admin/AdminDashboard.vue'
import StaffDashboard from './components/staff/StaffDashboard.vue'
import UserDashboard from './components/user/UserDashboard.vue'

const routes = [
  { path: '/', redirect: '/signin' },
  { path: '/signin', component: Login },
  { path: '/login', component: Login, alias: '/signin' },
  { path: '/register', component: Register },
  { path: '/staff', component: StaffDashboard, meta: { requiresAuth: true, role: 'Staff' } },
  { path: '/admin', component: AdminDashboard, meta: { requiresAuth: true, role: 'Admin' } },
  { path: '/user', component: UserDashboard, meta: { requiresAuth: true, role: 'Trekker' } },
  
  { path: '/:pathMatch(.*)*', redirect: '/signin' }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})


router.beforeEach((to) => {
  const token = localStorage.getItem('token')
  const userRole = localStorage.getItem('role')

  if (to.path === '/signin' || to.path === '/login' || to.path === '/register') {
    if (token && userRole) {
      if (userRole === 'Admin') return '/admin'
      if (userRole === 'Staff') return '/staff'
      return '/user'
    }
    return true
  }

  if (to.meta.requiresAuth && !token) {
    return '/signin'
  }

  if (to.meta.role && to.meta.role !== userRole) {
    return '/signin'
  }

  return true
})

export default router