
<template>
  <div>
    
    <div class="row g-4 mb-5" v-if="!loading && !error">
      <div class="col-md-4">
        <div class="card h-100 border-0 shadow-sm bg-primary text-white rounded-3">
          <div class="card-body p-4 d-flex align-items-center justify-content-between">
            <div>
              <h2 class="display-5 fw-bold mb-0">{{ treks.length }}</h2>
              <p class="mb-0 mt-1 small text-uppercase fw-semibold text-white-50">Assigned Treks</p>
            </div>
            <i class="bi bi-map opacity-50 display-4"></i>
          </div>
        </div>
      </div>

      <div class="col-md-4">
        <div class="card h-100 border-0 shadow-sm bg-success text-white rounded-3">
          <div class="card-body p-4 d-flex align-items-center justify-content-between">
            <div>
              <h2 class="display-5 fw-bold mb-0">{{ totalParticipants }}</h2>
              <p class="mb-0 mt-1 small text-uppercase fw-semibold text-white-50">Total Participants</p>
            </div>
            <i class="bi bi-people opacity-50 display-4"></i>
          </div>
        </div>
      </div>

      <div class="col-md-4">
        <div class="card h-100 border-0 shadow-sm bg-warning text-dark rounded-3">
          <div class="card-body p-4 d-flex align-items-center justify-content-between">
            <div>
              <h2 class="display-5 fw-bold mb-0">{{ activeTreksCount }}</h2>
              <p class="mb-0 mt-1 small text-uppercase fw-semibold text-black-50">Ongoing Treks</p>
            </div>
            <i class="bi bi-compass opacity-50 display-4"></i>
          </div>
        </div>
      </div>
    </div>

    
    <div class="d-flex justify-content-between align-items-center mb-3 border-bottom pb-2">
      <h5 class="fw-bold text-secondary m-0">My Assigned Routes</h5>
      <div class="input-group input-group-sm w-auto shadow-sm">
        <span class="input-group-text bg-white"><i class="bi bi-search text-muted"></i></span>
        <input type="text" class="form-control" placeholder="Search routes..." v-model="searchQuery">
      </div>
    </div>

    
    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-primary" role="status"></div>
    </div>
    <div v-else-if="error" class="alert alert-danger shadow-sm border-0">
      <i class="bi bi-exclamation-triangle-fill me-2"></i>{{ error }}
    </div>

    
    <div v-else class="table-responsive">
      <table class="table table-hover align-middle border">
        <thead class="table-light">
          <tr>
            <th class="ps-3">Trek Name</th>
            <th>Location</th>
            <th>Difficulty</th>
            <th>Timeline</th>
            <th class="text-center">Slots</th>
            <th class="text-center">Status</th>
            <th class="text-end pe-3">Action</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="filteredTreks.length === 0">
            <td colspan="7" class="text-center py-4 text-muted">No matching routes found.</td>
          </tr>
          <tr v-for="trek in filteredTreks" :key="trek.id">
            <td class="ps-3">
              <span class="fw-bold d-block text-dark">{{ trek.name }}</span>
              <small class="text-muted font-monospace">ID: #{{ trek.id }}</small>
            </td>
            <td>{{ trek.location }}</td>
            <td>
              <span class="badge" :class="getDifficultyBadge(trek.difficulty)">{{ trek.difficulty }}</span>
            </td>
            <td>
              <small class="d-block text-muted">{{ trek.start_date }} to {{ trek.end_date }}</small>
              <small class="text-dark">{{ trek.duration }} Days</small>
            </td>
            <td class="text-center fw-medium">{{ trek.slots_left }}</td>
            <td class="text-center">
              <span class="badge border py-1 px-2" :class="getStatusBadge(trek.status)">{{ trek.status }}</span>
            </td>
            <td class="text-end pe-3">
              <button @click="$emit('manage-trek', trek.id)" class="btn btn-sm btn-primary fw-bold px-3">
                Manage
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';

defineEmits(['manage-trek']);

const treks = ref([]);
const loading = ref(true);
const error = ref('');
const searchQuery = ref('');

const totalParticipants = computed(() => {
  return treks.value.reduce((sum, item) => sum + (item.registered_participants_count || 0), 0);
});

const activeTreksCount = computed(() => {
  return treks.value.filter(t => t.status === 'Open' || t.status === 'Started').length;
});

const filteredTreks = computed(() => {
  if (!searchQuery.value) return treks.value;
  const q = searchQuery.value.toLowerCase();
  return treks.value.filter(t => t.name.toLowerCase().includes(q) || t.location.toLowerCase().includes(q));
});

const fetchDashboard = async () => {
  try {
    const response = await fetch('/api/staff/dashboard', {
      headers: { 'Authentication-Token': localStorage.getItem('token') }
    });
    if (response.ok) {
      treks.value = await response.json();
    } else {
      error.value = 'Failed to load assigned treks.';
    }
  } catch (err) {
    error.value = 'Server connection error.';
  } finally {
    loading.value = false;
  }
};

const getDifficultyBadge = (diff) => {
  if (diff === 'Easy') return 'bg-success text-white';
  if (diff === 'Moderate') return 'bg-warning text-dark';
  return 'bg-danger text-white';
};

const getStatusBadge = (status) => {
  if (status === 'Open') return 'text-success border-success';
  if (status === 'Started') return 'text-primary border-primary';
  if (status === 'Completed') return 'text-muted border-secondary bg-light';
  return 'text-secondary border-secondary';
};

onMounted(fetchDashboard);
</script>