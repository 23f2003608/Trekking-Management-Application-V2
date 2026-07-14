
<template>
  <div class="container d-flex align-items-center justify-content-center min-vh-100">
    <div class="card shadow border-0 rounded-3 p-4 w-100" style="max-width: 480px;">
      
      <div class="text-center mb-4">
        <i class="bi bi-person-plus text-primary display-4"></i>
        <h4 class="fw-bold text-dark mt-2">Trekker Registration</h4>
        <p class="text-muted small">Sign up to browse routes and book slots</p>
      </div>

      
      <div class="alert alert-info py-2 small d-flex align-items-start mb-3">
        <i class="bi bi-info-circle-fill me-2 mt-1"></i>
        <span>Public registration is explicitly for trekkers. Staff accounts are provisioned internally by administrators.</span>
      </div>

      
      <div v-if="successMsg" class="alert alert-success py-2 small fw-medium mb-0">
        <i class="bi bi-check-circle-fill me-2"></i>
        <span>{{ successMsg }} <router-link to="/signin" class="alert-link text-decoration-underline">Click here to log in</router-link>.</span>
      </div>

      
      <div v-if="errorMsg" class="alert alert-danger py-2 small fw-medium mb-3">
        <i class="bi bi-exclamation-circle-fill me-2"></i>
        <span>{{ errorMsg }}</span>
      </div>

      <form @submit.prevent="handleRegister" v-if="!successMsg">
        
        <div class="mb-3">
          <label class="form-label small fw-bold text-secondary">Username</label>
          <div class="input-group">
            <span class="input-group-text bg-light text-muted"><i class="bi bi-person"></i></span>
            <input type="text" class="form-control" v-model="form.username" required placeholder="Choose an identification name">
          </div>
        </div>

        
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
            <input type="password" class="form-control" v-model="form.password" required placeholder="Minimum 8 characters" minlength="8">
          </div>
        </div>

        <button type="submit" class="btn btn-primary fw-bold w-100 py-2 shadow-sm mb-3" :disabled="loading">
          <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
          {{ loading ? 'Creating Account...' : 'Register Account' }}
        </button>
        
        <div class="text-center">
          <span class="text-muted small">Already have an account?</span>
          <router-link to="/signin" class="text-primary fw-bold text-decoration-none ms-1 small">Sign In</router-link>
        </div>
      </form>

    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';

const loading = ref(false);
const errorMsg = ref('');
const successMsg = ref('');
const form = ref({ username: '', email: '', password: '' });

const handleRegister = async () => {
  loading.value = true;
  errorMsg.value = '';
  successMsg.value = '';
  
  try {
    const res = await fetch('/api/register', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(form.value)
    });
    
    const data = await res.json();
    
    if (res.ok) {
      successMsg.value = data.message || 'Registration successful!';
      form.value = { username: '', email: '', password: '' };
    } else {
      errorMsg.value = data.message || 'Registration failed. Email might already be in use.';
    }
  } catch (err) {
    errorMsg.value = 'Failed to connect to the server.';
  } finally {
    loading.value = false;
  }
};
</script>