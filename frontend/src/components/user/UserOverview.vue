
<template>
  <div>
    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-success" role="status"></div>
    </div>
    
    <div v-else>
      
      <div class="row align-items-center mb-5 bg-light p-4 rounded-3 border-start border-5 border-success shadow-sm">
        <div class="col-md-8">
          <h3 class="fw-bold text-dark mb-2">Welcome back, {{ userData.username }}!</h3>
          <p class="text-muted mb-0">Ready for your next adventure? Check out our latest open routes.</p>
        </div>
        <div class="col-md-4 text-md-end mt-3 mt-md-0">
          <button @click="$emit('navigate', 'browse')" class="btn btn-success fw-bold px-4 py-2 shadow-sm">
            <i class="bi bi-compass-fill me-2"></i> Find a Trek
          </button>
        </div>
      </div>

      <div class="row g-4">
        
        <div class="col-md-6">
          <div class="card border border-light shadow-sm h-100">
            <div class="card-header bg-white border-bottom-0 pt-4 pb-0 fw-bold fs-5">
              <i class="bi bi-gear-fill text-secondary me-2"></i> Profile Settings
            </div>
            <div class="card-body p-4">
              <form @submit.prevent="updateProfile">
                <div class="mb-3">
                  <label class="form-label small fw-bold text-muted">Email Address</label>
                  <input type="email" class="form-control bg-light" :value="userData.email" disabled>
                  <small class="text-muted d-block mt-1"><i class="bi bi-info-circle me-1"></i> Email cannot be changed.</small>
                </div>
                <div class="mb-4">
                  <label class="form-label small fw-bold text-muted">Display Username</label>
                  <input type="text" class="form-control" v-model="profileForm.username" required>
                </div>

                <div v-if="updateMsg" class="alert alert-success py-2 small border-0">{{ updateMsg }}</div>
                <div v-if="updateErr" class="alert alert-danger py-2 small border-0">{{ updateErr }}</div>

                <button type="submit" class="btn btn-outline-success fw-bold w-100" :disabled="submitting">
                  <span v-if="submitting" class="spinner-border spinner-border-sm me-2"></span>
                  {{ submitting ? 'Saving...' : 'Save Changes' }}
                </button>
              </form>
            </div>
          </div>
        </div>

        
        <div class="col-md-6">
          <div class="card border-0 shadow-sm h-100 bg-success text-white rounded-3">
            <div class="card-body p-4 d-flex flex-column justify-content-center">
              <h5 class="fw-bold mb-4 text-white-50 text-uppercase tracking-wide">Your Journey</h5>
              
              <div class="d-flex justify-content-between align-items-center border-bottom border-light border-opacity-25 pb-3 mb-3">
                <span class="fs-5">Total Bookings</span>
                <span class="display-6 fw-bold mb-0">{{ userData.history.length }}</span>
              </div>
              
              <div class="d-flex justify-content-between align-items-center border-bottom border-light border-opacity-25 pb-3 mb-4">
                <span class="fs-5">Active Treks</span>
                <span class="display-6 fw-bold mb-0">{{ activeBookings }}</span>
              </div>
              
              <button @click="$emit('navigate', 'history')" class="btn btn-light text-success fw-bold mt-auto py-2">
                View Full History <i class="bi bi-arrow-right ms-1"></i>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';

defineEmits(['navigate']);

const userData = ref({ username: '', email: '', history: [] });
const profileForm = ref({ username: '' });
const loading = ref(true);
const submitting = ref(false);
const updateMsg = ref('');
const updateErr = ref('');

const getHeaders = () => ({
  'Authentication-Token': localStorage.getItem('token'),
  'Content-Type': 'application/json'
});

const loadDashboard = async () => {
  try {
    const res = await fetch('/api/user/dashboard', { headers: getHeaders() });
    if (res.ok) {
      userData.value = await res.json();
      profileForm.value.username = userData.value.username;
    }
  } catch (err) {
    console.error('Failed to load user profile.');
  } finally {
    loading.value = false;
  }
};

const activeBookings = computed(() => {
  return userData.value.history.filter(b => b.booking_status === 'Booked' && b.trek_status !== 'Completed').length;
});

const updateProfile = async () => {
  submitting.value = true;
  updateMsg.value = '';
  updateErr.value = '';
  
  try {
    const res = await fetch('/api/user/profile', {
      method: 'PUT',
      headers: getHeaders(),
      body: JSON.stringify(profileForm.value)
    });
    const data = await res.json();
    if (res.ok) {
      updateMsg.value = data.message || 'Profile updated successfully.';
      userData.value.username = profileForm.value.username;
    } else {
      updateErr.value = data.message || 'Failed to update profile.';
    }
  } catch (err) {
    updateErr.value = 'Server connection error.';
  } finally {
    submitting.value = false;
  }
};

onMounted(loadDashboard);
</script>