
<template>
  <nav class="navbar navbar-expand-lg navbar-dark bg-dark shadow-sm">
    <div class="container">
      
      
      <router-link class="navbar-brand fw-bold text-white d-flex align-items-center" to="/">
        <i class="bi bi-signpost-split-fill text-primary fs-4 me-2"></i>
        <span>TMA Portal</span>
      </router-link>

      
      <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarContent" aria-controls="navbarContent" aria-expanded="false" aria-label="Toggle navigation">
        <span class="navbar-toggler-icon"></span>
      </button>

      
      <div class="collapse navbar-collapse" id="navbarContent">
        
        
        <ul class="navbar-nav me-auto mb-2 mb-lg-0" v-if="isLoggedIn">
          <li class="nav-item" v-if="userRole === 'Admin'">
            <router-link class="nav-link" to="/admin" active-class="active fw-bold">Admin Console</router-link>
          </li>
          <li class="nav-item" v-if="userRole === 'Staff'">
            <router-link class="nav-link" to="/staff" active-class="active fw-bold">Staff Console</router-link>
          </li>
          <li class="nav-item" v-if="userRole === 'Trekker'">
            <router-link class="nav-link" to="/user" active-class="active fw-bold">My Panel</router-link>
          </li>
        </ul>

        
        <ul class="navbar-nav ms-auto align-items-center">
          
          
          <template v-if="!isLoggedIn">
            <li class="nav-item">
              <router-link class="nav-link" to="/signin">Sign In</router-link>
            </li>
            <li class="nav-item ms-lg-2 mt-2 mt-lg-0">
              <router-link class="btn btn-primary btn-sm px-3 fw-bold" to="/register">Register</router-link>
            </li>
          </template>
          
          
          <template v-else>
            <li class="nav-item me-3 text-white-50 small mb-2 mb-lg-0">
              <span class="badge bg-secondary px-2 py-1.5 font-monospace">
                <i class="bi bi-shield-lock me-1"></i> Mode: {{ userRole }}
              </span>
            </li>
            <li class="nav-item w-100 text-end">
              <button @click="logout" class="btn btn-outline-danger btn-sm fw-bold w-100 w-lg-auto">
                <i class="bi bi-box-arrow-right me-1"></i> Logout
              </button>
            </li>
          </template>
          
        </ul>
      </div>
    </div>
  </nav>
</template>

<script setup>
import { ref, watch, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'

const router = useRouter()
const route = useRoute()

const isLoggedIn = ref(false)
const userRole = ref('')

const checkAuth = () => {
  const token = localStorage.getItem('token')
  const role = localStorage.getItem('role')
  
  if (token && role) {
    isLoggedIn.value = true
    userRole.value = role
  } else {
    isLoggedIn.value = false
    userRole.value = ''
  }
}

onMounted(() => {
  checkAuth()
})


watch(
  () => route.path,
  () => {
    checkAuth()
  }
)

const logout = () => {
  localStorage.clear() 
  checkAuth()
  router.push('/signin')
}
</script>