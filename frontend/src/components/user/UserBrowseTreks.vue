
<template>
  <div>
    <h5 class="fw-bold text-secondary mb-4 border-bottom pb-2">Available Treks</h5>

    
    <div class="row g-3 mb-4 bg-light p-3 rounded-3 shadow-sm border">
      <div class="col-md-4">
        <div class="input-group">
          <span class="input-group-text bg-white"><i class="bi bi-search text-muted"></i></span>
          <input type="text" class="form-control border-start-0 ps-0" placeholder="Search by name..." v-model="filters.search" @input="fetchTreks">
        </div>
      </div>
      <div class="col-md-3">
        <div class="input-group">
          <span class="input-group-text bg-white"><i class="bi bi-geo-alt text-muted"></i></span>
          <input type="text" class="form-control border-start-0 ps-0" placeholder="Location..." v-model="filters.location" @input="fetchTreks">
        </div>
      </div>
      <div class="col-md-3">
        <select class="form-select" v-model="filters.difficulty" @change="fetchTreks">
          <option value="">All Difficulties</option>
          <option value="Easy">Easy</option>
          <option value="Moderate">Moderate</option>
          <option value="Hard">Hard</option>
        </select>
      </div>
      <div class="col-md-2">
        <input type="number" class="form-control" placeholder="Max Days" v-model="filters.duration" @input="fetchTreks" min="1">
      </div>
    </div>

    
    <div v-if="actionMsg" class="alert py-3 mb-4 border-0 shadow-sm" :class="actionSuccess ? 'alert-success' : 'alert-danger'">
      <i class="bi me-2" :class="actionSuccess ? 'bi-check-circle-fill' : 'bi-exclamation-triangle-fill'"></i>
      {{ actionMsg }}
    </div>

    
    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-success" role="status"></div>
    </div>
    
    <div v-else-if="treks.length === 0" class="text-center py-5 text-muted bg-light rounded-3">
      <i class="bi bi-tree fs-1 d-block mb-3 opacity-50"></i>
      <h5 class="fw-bold">No Routes Available</h5>
      <p class="mb-0">Try adjusting your search filters to find more treks.</p>
    </div>

    <div v-else class="row g-4">
      <div class="col-md-6 col-xl-4" v-for="trek in treks" :key="trek.id">
        <div class="card h-100 shadow-sm border-light rounded-3 overflow-hidden transition-hover">
          <div class="card-header border-0 text-white p-3" :class="getDiffBg(trek.difficulty)">
            <div class="d-flex justify-content-between align-items-center">
              <span class="badge bg-white text-dark shadow-sm">{{ trek.difficulty }}</span>
              <span class="fw-bold small"><i class="bi bi-clock-history me-1"></i> {{ trek.duration }} Days</span>
            </div>
          </div>
          <div class="card-body p-4 d-flex flex-column">
            <h5 class="card-title fw-bold text-dark mb-1">{{ trek.name }}</h5>
            <p class="text-muted small mb-3"><i class="bi bi-geo-alt-fill text-danger me-1"></i> {{ trek.location }}</p>
            
            <div class="d-flex justify-content-between text-muted small mb-4 border-bottom pb-3">
              <span><strong>Start:</strong> {{ trek.start_date }}</span>
              <span><strong>End:</strong> {{ trek.end_date }}</span>
            </div>
            
            <div class="d-flex justify-content-between align-items-center mt-auto pt-2">
              <div>
                <span class="d-block small text-muted text-uppercase fw-semibold">Availability</span>
                <span class="fw-bold fs-5" :class="trek.available_slots > 0 ? 'text-success' : 'text-danger'">
                  {{ trek.available_slots }} Slots
                </span>
              </div>
              <button 
                @click="bookTrek(trek.id)" 
                class="btn fw-bold px-4 shadow-sm"
                :class="trek.available_slots > 0 ? 'btn-success' : 'btn-secondary'"
                :disabled="trek.available_slots <= 0 || submitting"
              >
                {{ trek.available_slots > 0 ? 'Book Now' : 'Full' }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';

const treks = ref([]);
const loading = ref(true);
const submitting = ref(false);
const actionMsg = ref('');
const actionSuccess = ref(false);

const filters = ref({
  search: '', location: '', difficulty: '', duration: ''
});

const getHeaders = () => ({
  'Authentication-Token': localStorage.getItem('token'),
  'Content-Type': 'application/json'
});

const fetchTreks = async () => {
  loading.value = true;
  try {
    const queryParams = new URLSearchParams();
    if (filters.value.search) queryParams.append('search', filters.value.search);
    if (filters.value.location) queryParams.append('location', filters.value.location);
    if (filters.value.difficulty) queryParams.append('difficulty', filters.value.difficulty);
    if (filters.value.duration) queryParams.append('duration', filters.value.duration);

    const res = await fetch(`/api/treks?${queryParams.toString()}`, { headers: getHeaders() });
    if (res.ok) treks.value = await res.json();
  } catch (err) {
    console.error('Failed to load available treks.');
  } finally {
    loading.value = false;
  }
};

const bookTrek = async (trekId) => {
  if (!confirm('Are you sure you want to book this trek?')) return;
  submitting.value = true;
  actionMsg.value = '';
  
  try {
    const res = await fetch('/api/bookings', {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ trek_id: trekId })
    });
    const data = await res.json();
    
    actionSuccess.value = res.ok;
    actionMsg.value = data.message;
    
    if (res.ok) fetchTreks(); 
  } catch (err) {
    actionSuccess.value = false;
    actionMsg.value = 'Server connection failed while booking.';
  } finally {
    submitting.value = false;
    window.scrollTo({ top: 0, behavior: 'smooth' }); 
  }
};

const getDiffBg = (d) => d === 'Easy' ? 'bg-success' : d === 'Moderate' ? 'bg-warning text-dark' : 'bg-danger';

onMounted(fetchTreks);
</script>

<style scoped>
.transition-hover {
  transition: transform 0.2s ease-in-out, box-shadow 0.2s ease-in-out;
}
.transition-hover:hover {
  transform: translateY(-3px);
  box-shadow: 0 .5rem 1rem rgba(0,0,0,.15)!important;
}
</style>