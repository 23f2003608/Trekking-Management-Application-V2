
<template>
  <div>
    
    <div class="d-flex justify-content-between align-items-center mb-4 border-bottom pb-2">
      <div>
        <h5 class="fw-bold text-secondary m-0">Trek Configuration</h5>
        <small class="text-muted">ID: #{{ trekId }}</small>
      </div>
      <button @click="$emit('back')" class="btn btn-sm btn-outline-secondary fw-bold px-3">
        <i class="bi bi-arrow-left me-1"></i> Back to List
      </button>
    </div>

    
    <div class="card bg-light border-0 rounded-3 mb-4 p-3 shadow-sm">
      <div class="row align-items-center text-center text-md-start">
        <div class="col-md-3 mb-2 mb-md-0">
          <span class="text-uppercase text-muted small fw-bold d-block">Difficulty</span>
          <span class="fs-6 fw-bold text-dark">{{ trekDetails.difficulty || 'Loading...' }}</span>
        </div>
        <div class="col-md-2 mb-2 mb-md-0">
          <span class="text-uppercase text-muted small fw-bold d-block">Duration</span>
          <span class="fs-6 fw-bold text-dark">{{ trekDetails.duration }} Days</span>
        </div>
        <div class="col-md-4 mb-3 mb-md-0">
          <span class="text-uppercase text-muted small fw-bold d-block">Timeline</span>
          <span class="small fw-semibold d-block text-secondary">
            {{ trekDetails.start_date }} to {{ trekDetails.end_date }}
          </span>
        </div>
        <div class="col-md-3 text-md-end">
          <button 
            @click="markTrekCompleted" 
            class="btn btn-success btn-sm fw-bold w-100"
            :disabled="trekDetails.status === 'Completed' || submitting"
          >
            <i class="bi bi-check2-circle me-1"></i> 
            {{ trekDetails.status === 'Completed' ? 'Completed' : 'Mark as Completed' }}
          </button>
        </div>
      </div>
    </div>

    
    <div class="row g-4 mb-4">
      
      
      <div class="col-md-5 col-lg-4">
        <div class="border rounded-3 p-4 bg-white shadow-sm h-100">
          <h6 class="fw-bold text-dark mb-3"><i class="bi bi-sliders me-2"></i>Update Status</h6>
          
          <form @submit.prevent="updateTrek">
            <div class="mb-3">
              <label class="form-label small fw-bold text-muted">Available Slots</label>
              <input type="number" class="form-control form-control-sm" v-model="form.available_slots" required min="0">
            </div>
            
            <div class="mb-4">
              <label class="form-label small fw-bold text-muted">Current Status</label>
              <select class="form-select form-select-sm" v-model="form.status">
                <option value="Open">Open</option>
                <option value="Closed">Closed</option>
                <option value="Started">Started</option>
                <option value="Completed">Completed</option>
              </select>
            </div>

            <div v-if="feedbackMsg" class="alert alert-success py-2 small border-0">{{ feedbackMsg }}</div>
            <div v-if="feedbackErr" class="alert alert-danger py-2 small border-0">{{ feedbackErr }}</div>

            <button type="submit" class="btn btn-primary btn-sm w-100 fw-bold" :disabled="submitting">
              <span v-if="submitting" class="spinner-border spinner-border-sm me-1"></span> Apply Changes
            </button>
          </form>
        </div>
      </div>

      
      <div class="col-md-7 col-lg-8">
        <div class="border rounded-3 p-4 bg-white shadow-sm h-100">
          <div class="d-flex justify-content-between align-items-center mb-3">
            <h6 class="fw-bold text-dark m-0">
              <i class="bi bi-people me-2"></i>Participant Roster ({{ participants.length }})
            </h6>
          </div>

          <div class="table-responsive" style="max-height: 300px; overflow-y: auto;">
            <table class="table table-hover align-middle table-sm border">
              <thead class="table-light sticky-top" style="top: 0; z-index: 1;">
                <tr>
                  <th class="ps-2">User ID</th>
                  <th>Username</th>
                  <th>Email</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                <tr v-if="rosterLoading">
                  <td colspan="4" class="text-center py-4 text-muted small">Loading participants...</td>
                </tr>
                <tr v-else-if="participants.length === 0">
                  <td colspan="4" class="text-center py-4 text-muted small">No bookings for this route yet.</td>
                </tr>
                <tr v-for="p in participants" :key="p.booking_id">
                  <td class="ps-2 text-muted small">#{{ p.user_id }}</td>
                  <td class="fw-medium text-dark">{{ p.username }}</td>
                  <td class="small">{{ p.email }}</td>
                  <td>
                    <span class="badge" :class="p.status === 'Booked' ? 'bg-success' : p.status === 'Completed' ? 'bg-info text-dark' : 'bg-secondary'">
                      {{ p.status }}
                    </span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';

const props = defineProps({
  trekId: { type: Number, required: true }
});

const emit = defineEmits(['back']);

const trekDetails = ref({});
const participants = ref([]);
const rosterLoading = ref(true);
const submitting = ref(false);
const feedbackMsg = ref('');
const feedbackErr = ref('');

const form = ref({
  available_slots: 0,
  status: 'Open'
});

const getHeaders = () => ({
  'Authentication-Token': localStorage.getItem('token'),
  'Content-Type': 'application/json'
});

const fetchTrekDetails = async () => {
  try {
    
    const res = await fetch('/api/staff/dashboard', { headers: getHeaders() });
    if (res.ok) {
      const data = await res.json();
      const match = data.find(t => t.id === props.trekId);
      if (match) {
        trekDetails.value = match;
        form.value.available_slots = match.slots_left;
        form.value.status = match.status;
      }
    }
    
    
    const rosterRes = await fetch(`/api/staff/treks/${props.trekId}/participants`, { headers: getHeaders() });
    if (rosterRes.ok) {
      participants.value = await rosterRes.json();
    }
  } catch (err) {
    feedbackErr.value = 'Failed to load trek details.';
  } finally {
    rosterLoading.value = false;
  }
};

const updateTrek = async () => {
  submitting.value = true;
  feedbackMsg.value = '';
  feedbackErr.value = '';
  try {
    const res = await fetch(`/api/staff/treks/${props.trekId}`, {
      method: 'PUT',
      headers: getHeaders(),
      body: JSON.stringify(form.value)
    });
    const data = await res.json();
    if (res.ok) {
      feedbackMsg.value = data.message || 'Trek updated successfully.';
      fetchTrekDetails();
    } else {
      feedbackErr.value = data.message || 'Update failed.';
    }
  } catch (err) {
    feedbackErr.value = 'Network error.';
  } finally {
    submitting.value = false;
  }
};

const markTrekCompleted = async () => {
  if (!confirm('Marking this trek as completed will automatically finalize participant statuses. Proceed?')) return;
  form.value.status = 'Completed';
  await updateTrek();
};

onMounted(fetchTrekDetails);
</script>