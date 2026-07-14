
<template>
  <div class="container d-flex align-items-center justify-content-center min-vh-100">
    <div class="card shadow border-0 rounded-3 w-100" style="max-width: 800px;">
      <div class="row g-0">
        
        <div class="col-md-5 bg-primary text-white p-4 d-flex flex-column justify-content-center align-items-center text-center rounded-start">
          <i class="bi bi-signpost-split display-3 mb-2"></i>
          <h3 class="fw-bold">Trekking Portal</h3>
          <p class="small text-white-50 px-2">Manage routes, slot allocations, and personal trek schedules seamlessly.</p>
        </div>

        
        <div class="col-md-7 p-4 bg-white rounded-end">
          <h4 class="fw-bold text-dark mb-1">Sign In</h4>
          <p class="text-muted small mb-4">Enter your credentials to access your dashboard.</p>

          
          <div v-if="errorMsg" class="alert alert-danger py-2 small d-flex align-items-center mb-3">
            <i class="bi bi-exclamation-circle-fill me-2"></i>
            <div>{{ errorMsg }}</div>
          </div>

          <form @submit.prevent="handleLogin">
            
            <div class="mb-3">
              <label class="form-label small fw-bold text-secondary">Email Address</label>
              <div class="input-group">
                <span class="input-group-text bg-light text-muted"><i class="bi bi-envelope"></i></span>
                <input type="email" class="form-control" v-model="form.email" required placeholder="name@example.com">
              </div>
            </div>

            
            <div class="mb-4">
              <label class="form-label small fw-bold text-secondary">Password</label>
              <div class="input-group">
                <span class="input-group-text bg-light text-muted"><i class="bi bi-lock"></i></span>
                <input type="password" class="form-control" v-model="form.password" required placeholder="••••••••">
              </div>
            </div>

            
            <button type="submit" class="btn btn-primary fw-bold w-100 py-2 shadow-sm" :disabled="loading">
              <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
              {{ loading ? 'Verifying...' : 'Sign In' }}
            </button>
            
            <div class="text-center mt-3">
              <span class="text-muted small">New trekker?</span>
              <router-link to="/register" class="text-primary fw-bold text-decoration-none ms-1 small">Create an Account</router-link>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter();
const loading = ref(false);
const errorMsg = ref('');
const form = ref({ email: '', password: '' });

const handleLogin = async () => {
  loading.value = true;
  errorMsg.value = '';
  
  try {
    const res = await fetch('/api/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: form.value.email, password: form.value.password })
    });
    
    const data = await res.json();
    
    if (res.ok && data.token) {
      const roles = data.user.roles || [];
      let assignedRole = 'Trekker'; 
      
      if (roles.includes('Admin')) assignedRole = 'Admin';
      else if (roles.includes('Staff')) assignedRole = 'Staff';

      
      localStorage.setItem('token', data.token);
      localStorage.setItem('role', assignedRole);
      localStorage.setItem('user_id', data.user.id);
      
      if (assignedRole === 'Admin') router.push('/admin');
      else if (assignedRole === 'Staff') router.push('/staff');
      else router.push('/user');
    } else {
      errorMsg.value = data.message || 'Invalid email or password.';
    }
  } catch (err) {
    errorMsg.value = 'Failed to connect to the backend server.';
  } finally {
    loading.value = false;
  }
};
</script>