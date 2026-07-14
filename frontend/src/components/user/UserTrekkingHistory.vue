
<template>
  <div>
    
    <div class="d-flex justify-content-between align-items-center mb-4 border-bottom pb-2">
      <h5 class="fw-bold text-secondary m-0">My Booking History</h5>
      <button 
        @click="exportCSV" 
        class="btn btn-sm btn-outline-primary fw-bold"
        :disabled="exporting || history.length === 0"
      >
        <span v-if="exporting" class="spinner-border spinner-border-sm me-1"></span>
        <i v-else class="bi bi-file-earmark-spreadsheet me-1"></i> Export History CSV
      </button>
    </div>

    
    <div v-if="alertMsg" class="alert py-3 mb-4 border-0 shadow-sm" :class="alertSuccess ? 'alert-success' : 'alert-danger'">
      <i class="bi me-2" :class="alertSuccess ? 'bi-check-circle-fill' : 'bi-exclamation-triangle-fill'"></i>
      {{ alertMsg }}
    </div>

    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-success" role="status"></div>
    </div>

    <div v-else class="table-responsive shadow-sm rounded-3 bg-white">
      <table class="table table-hover align-middle mb-0 border">
        <thead class="table-light">
          <tr>
            <th class="ps-4">Trek Name</th>
            <th>Location</th>
            <th>Dates</th>
            <th>Booked On</th>
            <th>Trek Status</th>
            <th>My Status</th>
            <th class="pe-4 text-end">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="history.length === 0">
            <td colspan="7" class="text-center py-5 text-muted bg-light">
              <i class="bi bi-folder2-open fs-1 d-block mb-3 opacity-50"></i>
              No bookings found in your history.
            </td>
          </tr>
          <tr v-for="log in history" :key="log.booking_id">
            <td class="ps-4">
              <span class="fw-bold d-block text-dark">{{ log.trek_name }}</span>
              <small class="text-muted font-monospace">Booking ID: #{{ log.booking_id }}</small>
            </td>
            <td><i class="bi bi-geo-alt-fill text-danger me-1"></i> {{ log.location }}</td>
            <td>
              <small class="d-block text-muted">{{ log.start_date }}</small>
              <small class="d-block text-muted">to {{ log.end_date }}</small>
            </td>
            <td class="text-muted small">{{ log.booking_date }}</td>
            <td>
              <span class="badge border py-1" :class="getEventStatusClass(log.trek_status)">
                {{ log.trek_status }}
              </span>
            </td>
            <td>
              <span class="badge px-3 py-2 shadow-sm rounded-pill" :class="getRosterStatusClass(log.booking_status)">
                {{ log.booking_status }}
              </span>
            </td>
            <td class="pe-4 text-end">
              
              <button 
                v-if="log.booking_status === 'Booked' && log.trek_status === 'Open'"
                @click="cancelBooking(log.booking_id)"
                class="btn btn-sm btn-outline-danger fw-bold py-1 px-3"
                :disabled="cancellingId === log.booking_id"
              >
                <span v-if="cancellingId === log.booking_id" class="spinner-border spinner-border-sm me-1"></span>
                Cancel
              </button>
              <span v-else class="text-muted small">-</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';

const history = ref([]);
const loading = ref(true);
const exporting = ref(false);
const cancellingId = ref(null);

const alertMsg = ref('');
const alertSuccess = ref(true);

const getHeaders = () => ({
  'Authentication-Token': localStorage.getItem('token'),
  'Content-Type': 'application/json'
});

const loadHistoryLog = async () => {
  try {
    const res = await fetch('/api/user/dashboard', { headers: getHeaders() });
    if (res.ok) {
      const data = await res.json();
      history.value = data.history.sort((a, b) => new Date(b.booking_date) - new Date(a.booking_date));
    }
  } catch (err) {
    console.error('Failed to load booking history.');
  } finally {
    loading.value = false;
  }
};

const exportCSV = async () => {
  exporting.value = true;
  alertMsg.value = '';
  try {
    const res = await fetch('/api/user/export-history', {
      method: 'POST',
      headers: getHeaders()
    });
    const data = await res.json();
    alertSuccess.value = res.ok;
    alertMsg.value = data.message;
  } catch (err) {
    alertSuccess.value = false;
    alertMsg.value = 'Failed to request historical export.';
  } finally {
    exporting.value = false;
  }
};

const cancelBooking = async (bookingId) => {
  if (!confirm('Are you sure you want to cancel this booking? This action is irreversible.')) return;
  
  cancellingId.value = bookingId;
  alertMsg.value = '';
  try {
    const res = await fetch(`/api/bookings/${bookingId}/cancel`, {
      method: 'POST',
      headers: getHeaders()
    });
    const data = await res.json();
    alertSuccess.value = res.ok;
    alertMsg.value = data.message;
    
    if (res.ok) {
      await loadHistoryLog(); 
    }
  } catch (err) {
    alertSuccess.value = false;
    alertMsg.value = 'Network failure during cancellation process.';
  } finally {
    cancellingId.value = null;
  }
};

const getEventStatusClass = (s) => s === 'Open' ? 'text-success border-success bg-light' : s === 'Started' ? 'text-primary border-primary bg-light' : 'text-secondary border-secondary bg-light';
const getRosterStatusClass = (s) => s === 'Booked' ? 'bg-success' : s === 'Completed' ? 'bg-secondary' : 'bg-danger';

onMounted(loadHistoryLog);
</script>