import { createRouter, createWebHistory } from 'vue-router'
import LandingPage from './components/landing/LandingPage.vue'
import Login from './components/auth/Login.vue'
import Register from './components/auth/Register.vue'
import AdminDashboard from './components/admin/AdminDashboard.vue'
import StaffDashboard from './components/staff/StaffDashboard.vue'
import UserDashboard from './components/user/UserDashboard.vue'

const routes = [
  { path: '/', component: LandingPage },
  { path: '/signin', component: Login },
  { path: '/login', redirect: '/signin' },
  { path: '/register', component: Register },
  { path: '/staff', component: StaffDashboard, meta: { requiresAuth: true, role: 'Staff' } },
  { path: '/admin', component: AdminDashboard, meta: { requiresAuth: true, role: 'Admin' } },
  { path: '/user', component: UserDashboard, meta: { requiresAuth: true, role: 'Trekker' } },
  { path: '/:pathMatch(.*)*', redirect: '/' }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior(to, from) {
    if (to.hash) {
      return { el: to.hash, behavior: 'smooth' }
    }
    if (to.path === from.path) {
      return { top: 0, behavior: 'smooth' }
    }
    // App.vue resets scroll in @after-leave so exiting pages don't jump mid-transition
    return false
  }
})

router.beforeEach((to) => {
  const token = localStorage.getItem('token')
  const userRole = localStorage.getItem('role')

  if (to.path === '/signin' || to.path === '/register') {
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
