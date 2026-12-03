<template>
  <div>
    <DataTableShell
      title="Trek Itineraries"
      :count="filteredTreks.length"
      :loading="loading"
      loading-text="Loading trek itineraries..."
      :empty="filteredTreks.length === 0"
      empty-icon="bi-compass"
      empty-title="No trek itineraries found"
      empty-description="Try adjusting your search or publish a new route."
    >
      <template #toolbar>
        <div style="width: 240px;">
          <SearchInput v-model="searchQuery" placeholder="Search routes or regions..." />
        </div>
        <button
          class="fl-btn fl-btn-dark fl-btn-sm"
          data-bs-toggle="modal"
          data-bs-target="#createTrekModal"
          @click="fetchStaffDropdown"
        >
          <i class="bi bi-plus-lg"></i>
          <span>New Route</span>
        </button>
      </template>

      <table class="fl-table">
        <thead>
          <tr>
            <th>Route</th>
            <th>Location</th>
            <th>Staff Lead</th>
            <th>Capacity</th>
            <th>Status</th>
            <th class="text-end">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="trek in filteredTreks" :key="trek.id">
            <td>
              <div class="fw-semibold">{{ trek.name }}</div>
              <div class="small text-muted fl-num">
                {{ trek.duration }} Days &middot; Starts {{ trek.start_date }}
              </div>
            </td>
            <td>{{ trek.location }}</td>
            <td>
              <span class="d-inline-flex align-items-center gap-2">
                <span class="fl-avatar" style="width: 28px; height: 28px; font-size: 0.72rem;">
                  {{ (trek.assigned_staff_name || 'U').slice(0, 1).toUpperCase() }}
                </span>
                <span>{{ trek.assigned_staff_name || 'Unassigned' }}</span>
              </span>
            </td>
            <td style="min-width: 145px;">
              <div class="d-flex justify-content-between small mb-1 fl-num">
                <span class="fw-semibold">{{ trek.available_slots }} left</span>
                <span class="text-muted">/ {{ trek.total_slots || trek.available_slots }}</span>
              </div>
              <div class="fl-progress-track">
                <div class="fl-progress-fill" :style="{ width: getSlotPercent(trek) + '%' }"></div>
              </div>
            </td>
            <td>
              <StatusBadge :label="trek.status" />
            </td>
            <td class="text-end">
              <div class="d-inline-flex gap-2">
                <button
                  class="fl-btn fl-btn-primary-soft fl-btn-sm"
                  data-bs-toggle="modal"
                  data-bs-target="#editTrekModal"
                  @click="openEditModal(trek)"
                >
                  Edit
                </button>
                <button class="fl-btn fl-btn-danger-soft fl-btn-sm" @click="deleteTrek(trek.id)">
                  Delete
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </DataTableShell>

    <!-- Edit Trek Modal -->
    <AppModal id="editTrekModal" title="Update Trek & Reassign Staff" size="lg">
      <form @submit.prevent="submitUpdateTrek">
        <div class="modal-body row g-3">
          <div class="col-md-6">
            <label class="fl-label">Trek Name</label>
            <input type="text" class="form-control" v-model="editTrek.name" required />
          </div>
          <div class="col-md-6">
            <label class="fl-label">Status</label>
            <select class="form-select" v-model="editTrek.status">
              <option value="Pending">Pending</option>
              <option value="Approved">Approved</option>
              <option value="Open">Open</option>
              <option value="Closed">Closed</option>
              <option value="Completed">Completed</option>
            </select>
          </div>
          <div class="col-md-4">
            <label class="fl-label">Total Slots</label>
            <input type="number" class="form-control" v-model="editTrek.total_slots" required />
          </div>
          <div class="col-md-4">
            <label class="fl-label">Available Slots</label>
            <input type="number" class="form-control" v-model="editTrek.available_slots" required />
          </div>
          <div class="col-md-4">
            <label class="fl-label">Assign Staff Manager</label>
            <select class="form-select" v-model="editTrek.staff_id">
              <option value="" disabled>Select staff member...</option>
              <option v-for="staff in staffProfiles" :key="staff.id" :value="staff.id">
                {{ staff.name }}
              </option>
            </select>
          </div>
        </div>
        <div class="modal-footer">
          <button type="button" class="fl-btn fl-btn-ghost fl-btn-sm" data-bs-dismiss="modal">Cancel</button>
          <button type="submit" class="fl-btn fl-btn-dark fl-btn-sm">Save Updates</button>
        </div>
      </form>
    </AppModal>

    <!-- Create Trek Modal -->
    <AppModal id="createTrekModal" title="Publish New Trek Route" size="lg">
      <form @submit.prevent="submitNewTrek">
        <div class="modal-body row g-3">
          <div class="col-md-6">
            <label class="fl-label">Trek Name</label>
            <input type="text" class="form-control" v-model="newTrek.name" required placeholder="e.g. Kedarkantha Winter Summit" />
          </div>
          <div class="col-md-6">
            <label class="fl-label">Location</label>
            <input type="text" class="form-control" v-model="newTrek.location" required placeholder="e.g. Uttarakhand, India" />
          </div>
          <div class="col-md-4">
            <label class="fl-label">Difficulty</label>
            <select class="form-select" v-model="newTrek.difficulty">
              <option value="Easy">Easy</option>
              <option value="Moderate">Moderate</option>
              <option value="Hard">Hard</option>
            </select>
          </div>
          <div class="col-md-4">
            <label class="fl-label">Duration (Days)</label>
            <input type="number" class="form-control" v-model="newTrek.duration" required min="1" placeholder="5" />
          </div>
          <div class="col-md-4">
            <label class="fl-label">Total Slots</label>
            <input type="number" class="form-control" v-model="newTrek.available_slots" required min="1" placeholder="20" />
          </div>
          <div class="col-md-6">
            <label class="fl-label">Start Date</label>
            <input type="date" class="form-control" v-model="newTrek.start_date" required />
          </div>
          <div class="col-md-6">
            <label class="fl-label">End Date</label>
            <input type="date" class="form-control" v-model="newTrek.end_date" required />
          </div>
          <div class="col-12">
            <label class="fl-label">Assign Staff Manager</label>
            <select class="form-select" v-model="newTrek.staff_id" required>
              <option value="" disabled>Select staff member...</option>
              <option v-for="staff in staffProfiles" :key="staff.id" :value="staff.id">
                {{ staff.name }}
              </option>
            </select>
          </div>
        </div>
        <div class="modal-footer">
          <button type="button" class="fl-btn fl-btn-ghost fl-btn-sm" data-bs-dismiss="modal">Cancel</button>
          <button type="submit" class="fl-btn fl-btn-dark fl-btn-sm">Publish Route</button>
        </div>
      </form>
    </AppModal>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { toast } from 'vue-sonner'
import DataTableShell from '../ui/DataTableShell.vue'
import SearchInput from '../ui/SearchInput.vue'
import StatusBadge from '../ui/StatusBadge.vue'
import AppModal from '../ui/AppModal.vue'
import { withSmoothDelay } from '../../composables/useSmoothLoad'

const treks = ref([])
const staffProfiles = ref([])
const loading = ref(true)
const searchQuery = ref('')

const newTrek = ref({
  name: '',
  location: '',
  difficulty: 'Moderate',
  duration: '',
  available_slots: '',
  start_date: '',
  end_date: '',
  staff_id: ''
})

const editTrek = ref({ id: null, name: '', status: '', available_slots: 0, total_slots: 0, staff_id: '' })

const getHeaders = () => ({
  'Authentication-Token': localStorage.getItem('token'),
  'Content-Type': 'application/json'
})

const getSlotPercent = (trek) => {
  const total = Number(trek.total_slots || trek.available_slots || 0)
  if (!total) return 0
  return Math.min(100, Math.max(0, Math.round((Number(trek.available_slots || 0) / total) * 100)))
}

const fetchAllTreks = async () => {
  loading.value = true
  await withSmoothDelay(async () => {
    try {
      const res = await fetch('/api/admin/treks', { headers: getHeaders() })
      if (res.ok) {
        const data = await res.json()
        treks.value = Array.isArray(data) ? data : data.treks || []
      }
    } catch (e) {
      console.error('Fetch error:', e)
    }
  })
  loading.value = false
}

const fetchStaffDropdown = async () => {
  try {
    const res = await fetch('/api/admin/staff', { headers: getHeaders() })
    if (res.ok) staffProfiles.value = await res.json()
  } catch (err) {
    console.error(err)
  }
}

const filteredTreks = computed(() => {
  if (!searchQuery.value) return treks.value
  const q = searchQuery.value.toLowerCase()
  return treks.value.filter(
    (t) => t.name.toLowerCase().includes(q) || t.location.toLowerCase().includes(q)
  )
})

const submitNewTrek = async () => {
  try {
    const res = await fetch('/api/admin/treks', {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify(newTrek.value)
    })
    if (res.ok) {
      document.querySelector('#createTrekModal .btn-close').click()
      toast.success('Trek route published')
      newTrek.value = {
        name: '',
        location: '',
        difficulty: 'Moderate',
        duration: '',
        available_slots: '',
        start_date: '',
        end_date: '',
        staff_id: ''
      }
      fetchAllTreks()
    } else {
      const data = await res.json().catch(() => ({}))
      toast.error(data.message || 'Failed to publish trek.')
    }
  } catch (err) {
    toast.error('Network error while publishing trek.')
  }
}

const openEditModal = async (trek) => {
  await fetchStaffDropdown()
  editTrek.value = {
    id: trek.id,
    name: trek.name,
    status: trek.status,
    available_slots: trek.available_slots,
    total_slots: trek.total_slots,
    staff_id: trek.staff_id
  }
}

const submitUpdateTrek = async () => {
  try {
    const res = await fetch(`/api/admin/treks/${editTrek.value.id}`, {
      method: 'PUT',
      headers: getHeaders(),
      body: JSON.stringify(editTrek.value)
    })
    if (res.ok) {
      document.querySelector('#editTrekModal .btn-close').click()
      toast.success('Trek updated')
      fetchAllTreks()
    } else {
      toast.error('Failed to update trek.')
    }
  } catch (err) {
    toast.error('Network error while updating trek.')
  }
}

const deleteTrek = async (trekId) => {
  if (!confirm('Are you sure you want to completely remove this trek route?')) return
  try {
    const res = await fetch(`/api/admin/treks/${trekId}`, {
      method: 'DELETE',
      headers: getHeaders()
    })
    if (res.ok) {
      toast.success('Trek removed')
      fetchAllTreks()
    } else {
      toast.error('Failed to delete trek.')
    }
  } catch (err) {
    toast.error('Server error while deleting trek.')
  }
}

onMounted(() => {
  fetchAllTreks()
  fetchStaffDropdown()
})
</script>
