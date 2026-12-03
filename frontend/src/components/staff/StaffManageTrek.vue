<template>
  <div>
    <!-- Route Summary Strip -->
    <section class="fl-route-summary fl-panel mb-4">
      <div class="fl-summary-grid">
        <div>
          <span class="fl-meta-label">Route</span>
          <div class="fl-summary-main">{{ trekDetails.name || `Trek #${trekId}` }}</div>
        </div>
        <div>
          <span class="fl-meta-label">Difficulty</span>
          <div class="mt-2">
            <StatusBadge v-if="trekDetails.difficulty" :label="trekDetails.difficulty" />
            <span v-else class="text-muted small">Loading...</span>
          </div>
        </div>
        <div>
          <span class="fl-meta-label">Timeline</span>
          <div class="fl-summary-sub fl-num">
            {{ trekDetails.start_date || '—' }} &rarr; {{ trekDetails.end_date || '—' }}
          </div>
          <div class="small text-muted fl-num">{{ trekDetails.duration || 0 }} Days</div>
        </div>
        <div class="fl-summary-action">
          <button
            @click="markTrekCompleted"
            class="fl-btn fl-btn-sage"
            :disabled="trekDetails.status === 'Completed' || submitting"
          >
            <i class="bi bi-check2-circle"></i>
            <span>{{ trekDetails.status === 'Completed' ? 'Completed' : 'Mark as Completed' }}</span>
          </button>
        </div>
      </div>
    </section>

    <div class="row g-4">
      <div class="col-lg-4">
        <section class="fl-panel p-4 h-100">
          <h5 class="fw-semibold mb-1">Update Live Controls</h5>
          <p class="small text-muted mb-4">Modify open slot allocation or transition route state.</p>

          <form @submit.prevent="updateTrek" class="d-flex flex-column gap-3">
            <div>
              <label class="fl-label">Available Slots</label>
              <input type="number" class="form-control" v-model="form.available_slots" required min="0" />
            </div>

            <div>
              <label class="fl-label">Current Status</label>
              <select class="form-select" v-model="form.status">
                <option value="Open">Open</option>
                <option value="Closed">Closed</option>
                <option value="Started">Started</option>
                <option value="Completed">Completed</option>
              </select>
            </div>

            <button type="submit" class="fl-btn fl-btn-dark w-100 mt-1" :disabled="submitting">
              <span v-if="submitting" class="spinner-border spinner-border-sm"></span>
              <span>Apply Changes</span>
            </button>
          </form>
        </section>
      </div>

      <div class="col-lg-8">
        <DataTableShell
          title="Participant Roster"
          :count="participants.length"
          :loading="rosterLoading"
          loading-text="Loading participants..."
          :empty="participants.length === 0"
          empty-icon="bi-people"
          empty-title="No bookings for this route yet"
          empty-description="Trekkers who reserve a spot on this route will appear here."
          max-height="380px"
        >
          <table class="fl-table">
            <thead>
              <tr>
                <th>User ID</th>
                <th>Participant</th>
                <th class="text-end">Status</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="p in participants" :key="p.booking_id">
                <td class="text-muted fl-num">#{{ p.user_id }}</td>
                <td>
                  <div class="d-flex align-items-center gap-3">
                    <span class="fl-avatar">{{ (p.username || 'T').slice(0, 2).toUpperCase() }}</span>
                    <div>
                      <div class="fw-semibold">{{ p.username }}</div>
                      <div class="small text-muted">{{ p.email }}</div>
                    </div>
                  </div>
                </td>
                <td class="text-end">
                  <StatusBadge :label="p.status" />
                </td>
              </tr>
            </tbody>
          </table>
        </DataTableShell>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { toast } from 'vue-sonner'
import StatusBadge from '../ui/StatusBadge.vue'
import DataTableShell from '../ui/DataTableShell.vue'
import { withSmoothDelay } from '../../composables/useSmoothLoad'

const props = defineProps({
  trekId: { type: Number, required: true }
})

defineEmits(['back'])

const trekDetails = ref({})
const participants = ref([])
const rosterLoading = ref(true)
const submitting = ref(false)

const form = ref({
  available_slots: 0,
  status: 'Open'
})

const getHeaders = () => ({
  'Authentication-Token': localStorage.getItem('token'),
  'Content-Type': 'application/json'
})

const fetchTrekDetails = async () => {
  await withSmoothDelay(async () => {
    try {
      const [res, rosterRes] = await Promise.all([
        fetch('/api/staff/dashboard', { headers: getHeaders() }),
        fetch(`/api/staff/treks/${props.trekId}/participants`, { headers: getHeaders() })
      ])
      if (res.ok) {
        const data = await res.json()
        const match = data.find((t) => t.id === props.trekId)
        if (match) {
          trekDetails.value = match
          form.value.available_slots = match.slots_left
          form.value.status = match.status
        }
      }
      if (rosterRes.ok) {
        participants.value = await rosterRes.json()
      }
    } catch (err) {
      toast.error('Failed to load trek details.')
    }
  })
  rosterLoading.value = false
}

const updateTrek = async () => {
  submitting.value = true
  try {
    const res = await fetch(`/api/staff/treks/${props.trekId}`, {
      method: 'PUT',
      headers: getHeaders(),
      body: JSON.stringify(form.value)
    })
    const data = await res.json().catch(() => ({}))
    if (res.ok) {
      toast.success(data.message || 'Trek updated successfully.')
      fetchTrekDetails()
    } else {
      toast.error(data.message || 'Update failed.')
    }
  } catch (err) {
    toast.error('Network error.')
  } finally {
    submitting.value = false
  }
}

const markTrekCompleted = async () => {
  if (!confirm('Marking this trek as completed will automatically finalize participant statuses. Proceed?')) return
  form.value.status = 'Completed'
  await updateTrek()
}

onMounted(fetchTrekDetails)
</script>

<style scoped>
.fl-route-summary {
  padding: 22px 26px;
}

.fl-summary-grid {
  display: grid;
  grid-template-columns: 1.4fr 0.8fr 1.2fr auto;
  gap: 20px;
  align-items: center;
}

.fl-meta-label {
  display: block;
  font-size: 0.78rem;
  color: var(--fl-ink-muted);
}

.fl-summary-main {
  font-family: var(--fl-font-display);
  font-size: 1.2rem;
  font-weight: 600;
  margin-top: 4px;
}

.fl-summary-sub {
  font-size: 0.92rem;
  font-weight: 600;
  margin-top: 4px;
}

@media (max-width: 960px) {
  .fl-summary-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .fl-summary-action {
    grid-column: 1 / -1;
  }

  .fl-summary-action .fl-btn {
    width: 100%;
  }
}
</style>
