
<template>
  <div>
    <h5 class="mb-4 text-secondary fw-bold border-bottom pb-2">System Overview</h5>
    
    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-primary" role="status"></div>
    </div>
    
    <div v-else-if="error" class="alert alert-danger shadow-sm border-0">
      <i class="bi bi-exclamation-triangle-fill me-2"></i>{{ error }}
    </div>

    <div v-else>
      
      <div class="row g-4 mb-5">
        <div class="col-md-6 col-lg-3">
          <div class="card bg-primary text-white h-100 border-0 shadow-sm rounded-3">
            <div class="card-body text-center py-4">
              <h2 class="display-5 fw-bold mb-0">{{ stats.total_treks || 0 }}</h2>
              <p class="mb-0 mt-2 small text-uppercase fw-semibold text-white-50">Total Treks</p>
            </div>
          </div>
        </div>
        <div class="col-md-6 col-lg-3">
          <div class="card bg-success text-white h-100 border-0 shadow-sm rounded-3">
            <div class="card-body text-center py-4">
              <h2 class="display-5 fw-bold mb-0">{{ stats.total_users || 0 }}</h2>
              <p class="mb-0 mt-2 small text-uppercase fw-semibold text-white-50">Active Trekkers</p>
            </div>
          </div>
        </div>
        <div class="col-md-6 col-lg-3">
          <div class="card bg-warning text-dark h-100 border-0 shadow-sm rounded-3">
            <div class="card-body text-center py-4">
              <h2 class="display-5 fw-bold mb-0">{{ stats.total_staff || 0 }}</h2>
              <p class="mb-0 mt-2 small text-uppercase fw-semibold text-black-50">Staff Members</p>
            </div>
          </div>
        </div>
        <div class="col-md-6 col-lg-3">
          <div class="card bg-info text-dark h-100 border-0 shadow-sm rounded-3">
            <div class="card-body text-center py-4">
              <h2 class="display-5 fw-bold mb-0">{{ stats.total_bookings || 0 }}</h2>
              <p class="mb-0 mt-2 small text-uppercase fw-semibold text-black-50">Total Bookings</p>
            </div>
          </div>
        </div>
      </div>

      
      <h5 class="mb-3 text-secondary fw-bold">Recent Booking Ledger</h5>
      <div class="table-responsive shadow-sm rounded border">
        <table class="table table-hover align-middle mb-0">
          <thead class="table-light">
            <tr>
              <th class="ps-3">ID</th>
              <th>Trekker</th>
              <th>Trek Route</th>
              <th>Date & Time</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="bookings.length === 0">
              <td colspan="5" class="text-center py-4 text-muted">No bookings exist yet.</td>
            </tr>
            <tr v-for="b in bookings" :key="b.id">
              <td class="ps-3 text-muted small">#{{ b.id }}</td>
              <td>
                <span class="fw-bold d-block text-dark">{{ b.trekker_name }}</span>
                <small class="text-muted">{{ b.trekker_email }}</small>
              </td>
              <td class="fw-medium text-dark">{{ b.trek_name }}</td>
              <td class="small">{{ b.booking_date }}</td>
              <td>
                <span class="badge" :class="b.status === 'Booked' ? 'bg-success' : 'bg-secondary'">{{ b.status }}</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';

const stats = ref({});
const bookings = ref([]);
const loading = ref(true);
const error = ref('');

const getHeaders = () => ({
  'Authentication-Token': localStorage.getItem('token'),
  'Content-Type': 'application/json'
});

const fetchDashboardData = async () => {
  try {
    const statsRes = await fetch('/api/admin/dashboard', { headers: getHeaders() });
    const bookRes = await fetch('/api/admin/bookings', { headers: getHeaders() });
    
    if (statsRes.ok && bookRes.ok) {
      stats.value = await statsRes.json();
      bookings.value = await bookRes.json();
    } else {
      error.value = 'Failed to load dashboard metrics.';
    }
  } catch (err) {
    error.value = 'Unable to connect to the server.';
  } finally {
    loading.value = false;
  }
};

onMounted(fetchDashboardData);
</script>