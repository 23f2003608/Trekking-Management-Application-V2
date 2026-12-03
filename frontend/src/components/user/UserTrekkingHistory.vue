<template>
  <div>
    <DataTableShell
      title="Booking History"
      :count="history.length"
      :loading="loading"
      loading-text="Loading your booking history..."
      :empty="history.length === 0"
      empty-icon="bi-journal-bookmark"
      empty-title="No bookings found"
      empty-description="Reserve an open trek and your booking log will appear here."
    >
      <template #toolbar>
        <button
          @click="exportCSV"
          class="fl-btn fl-btn-secondary fl-btn-sm"
          :disabled="exporting || history.length === 0"
        >
          <span v-if="exporting" class="spinner-border spinner-border-sm"></span>
          <i v-else class="bi bi-file-earmark-arrow-down"></i>
          <span>{{ exporting ? 'Exporting...' : 'Export CSV' }}</span>
        </button>
      </template>

      <table class="fl-table">
        <thead>
          <tr>
            <th>Trek Name</th>
            <th>Location</th>
            <th>Dates</th>
            <th>Booked On</th>
            <th>Trek Status</th>
            <th>My Status</th>
            <th class="text-end">Action</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="log in history" :key="log.booking_id">
            <td>
              <div class="fw-semibold">{{ log.trek_name }}</div>
              <div class="small text-muted fl-num">Booking #{{ log.booking_id }}</div>
            </td>
            <td>{{ log.location }}</td>
            <td class="small fl-num">
              <div>{{ log.start_date }}</div>
              <div class="text-muted">to {{ log.end_date }}</div>
            </td>
            <td class="small text-muted fl-num">{{ log.booking_date }}</td>
            <td>
              <StatusBadge :label="log.trek_status" />
            </td>
            <td>
              <StatusBadge :label="log.booking_status" />
            </td>
            <td class="text-end">
              <button
                v-if="log.booking_status === 'Booked' && log.trek_status === 'Open'"
                @click="cancelBooking(log.booking_id)"
                class="fl-btn fl-btn-danger-soft fl-btn-sm"
                :disabled="cancellingId === log.booking_id"
              >
                <span v-if="cancellingId === log.booking_id" class="spinner-border spinner-border-sm"></span>
                <span>Cancel</span>
              </button>
              <span v-else class="text-muted small">&mdash;</span>
            </td>
          </tr>
        </tbody>
      </table>
    </DataTableShell>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { toast } from 'vue-sonner'
import DataTableShell from '../ui/DataTableShell.vue'
import StatusBadge from '../ui/StatusBadge.vue'
import { withSmoothDelay } from '../../composables/useSmoothLoad'

const history = ref([])
const loading = ref(true)
const exporting = ref(false)
const cancellingId = ref(null)

const getHeaders = () => ({
  'Authentication-Token': localStorage.getItem('token'),
  'Content-Type': 'application/json'
})

const loadHistoryLog = async () => {
  await withSmoothDelay(async () => {
    try {
      const res = await fetch('/api/user/dashboard', { headers: getHeaders() })
      if (res.ok) {
        const data = await res.json()
        history.value = data.history.sort((a, b) => new Date(b.booking_date) - new Date(a.booking_date))
      }
    } catch (err) {
      console.error('Failed to load booking history.')
    }
  })
  loading.value = false
}

const exportCSV = async () => {
  exporting.value = true
  try {
    const res = await fetch('/api/user/export-history', {
      method: 'POST',
      headers: getHeaders()
    })
    const data = await res.json().catch(() => ({}))
    if (res.ok) toast.success(data.message || 'CSV export initiated')
    else toast.error(data.message || 'Failed to request export.')
  } catch (err) {
    toast.error('Failed to request historical export.')
  } finally {
    exporting.value = false
  }
}

const cancelBooking = async (bookingId) => {
  if (!confirm('Are you sure you want to cancel this booking? This action is irreversible.')) return

  cancellingId.value = bookingId
  try {
    const res = await fetch(`/api/bookings/${bookingId}/cancel`, {
      method: 'POST',
      headers: getHeaders()
    })
    const data = await res.json().catch(() => ({}))
    if (res.ok) {
      toast.success(data.message || 'Booking cancelled')
      await loadHistoryLog()
    } else {
      toast.error(data.message || 'Unable to cancel booking.')
    }
  } catch (err) {
    toast.error('Network failure during cancellation.')
  } finally {
    cancellingId.value = null
  }
}

onMounted(loadHistoryLog)
</script>
