<template>
  <div>
    <DataTableShell
      title="Staff Roster"
      :count="staffList.length"
      :loading="loading"
      loading-text="Loading staff roster..."
      :empty="staffList.length === 0"
      empty-icon="bi-person-badge"
      empty-title="No staff members registered"
      empty-description="Provision a field guide account to assign trekking itineraries."
    >
      <template #toolbar>
        <button class="fl-btn fl-btn-dark fl-btn-sm" data-bs-toggle="modal" data-bs-target="#createStaffModal">
          <i class="bi bi-plus-lg"></i>
          <span>Provision Staff</span>
        </button>
      </template>

      <table class="fl-table">
        <thead>
          <tr>
            <th>Guide & Contact</th>
            <th>Account</th>
            <th>Assigned Treks</th>
            <th>Status</th>
            <th class="text-end">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="staff in staffList" :key="staff.id">
            <td>
              <div class="d-flex align-items-center gap-3">
                <span class="fl-avatar">{{ (staff.name || 'S').slice(0, 2).toUpperCase() }}</span>
                <div>
                  <div class="fw-semibold">{{ staff.name }}</div>
                  <div class="small text-muted">
                    <i class="bi bi-telephone me-1"></i>{{ staff.contact_details || 'Not provided' }}
                  </div>
                </div>
              </div>
            </td>
            <td>
              <div>{{ staff.email }}</div>
              <div class="small text-muted">@{{ staff.username }}</div>
            </td>
            <td>
              <div v-if="staff.assigned_treks && staff.assigned_treks.length > 0" class="d-flex flex-wrap gap-1">
                <StatusBadge v-for="(t, i) in staff.assigned_treks" :key="i" :label="t" tone="primary" :dot="false" />
              </div>
              <span v-else class="small text-muted">Unassigned</span>
            </td>
            <td>
              <StatusBadge :label="staff.is_active ? 'Active' : 'Suspended'" />
            </td>
            <td class="text-end">
              <div class="d-inline-flex gap-2">
                <button
                  @click="openEditModal(staff)"
                  class="fl-btn fl-btn-primary-soft fl-btn-sm"
                  data-bs-toggle="modal"
                  data-bs-target="#editStaffModal"
                >
                  Edit
                </button>
                <button
                  @click="toggleStatus(staff.user_id)"
                  class="fl-btn fl-btn-sm"
                  :class="staff.is_active ? 'fl-btn-danger-soft' : 'fl-btn-sage-soft'"
                >
                  {{ staff.is_active ? 'Suspend' : 'Activate' }}
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </DataTableShell>

    <!-- Edit Staff Modal -->
    <AppModal id="editStaffModal" title="Edit Staff Details">
      <form @submit.prevent="submitEditStaff">
        <div class="modal-body d-flex flex-column gap-3">
          <div>
            <label class="fl-label">Full Name</label>
            <input type="text" class="form-control" v-model="editData.name" required />
          </div>
          <div>
            <label class="fl-label">Contact Details</label>
            <input type="text" class="form-control" v-model="editData.contact_details" />
          </div>
        </div>
        <div class="modal-footer">
          <button type="button" class="fl-btn fl-btn-ghost fl-btn-sm" data-bs-dismiss="modal">Cancel</button>
          <button type="submit" class="fl-btn fl-btn-dark fl-btn-sm">Save Changes</button>
        </div>
      </form>
    </AppModal>

    <!-- Create Staff Modal -->
    <AppModal id="createStaffModal" title="New Staff Account">
      <form @submit.prevent="submitCreateStaff">
        <div class="modal-body d-flex flex-column gap-3">
          <div>
            <label class="fl-label">Full Name</label>
            <input type="text" class="form-control" v-model="newStaff.name" required placeholder="Tenzing Sherpa" />
          </div>
          <div>
            <label class="fl-label">Username</label>
            <input type="text" class="form-control" v-model="newStaff.username" required placeholder="tenzing_lead" />
          </div>
          <div>
            <label class="fl-label">Email Address</label>
            <input type="email" class="form-control" v-model="newStaff.email" required placeholder="guide@trekking.com" />
          </div>
          <div>
            <label class="fl-label">Initial Password</label>
            <input type="password" class="form-control" v-model="newStaff.password" required placeholder="Minimum 8 characters" />
          </div>
          <div>
            <label class="fl-label">Contact Details</label>
            <input type="text" class="form-control" v-model="newStaff.contact_details" placeholder="Phone or radio callsign" />
          </div>
        </div>
        <div class="modal-footer">
          <button type="button" class="fl-btn fl-btn-ghost fl-btn-sm" data-bs-dismiss="modal">Cancel</button>
          <button type="submit" class="fl-btn fl-btn-dark fl-btn-sm" :disabled="submitting">
            {{ submitting ? 'Provisioning...' : 'Create Account' }}
          </button>
        </div>
      </form>
    </AppModal>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { toast } from 'vue-sonner'
import DataTableShell from '../ui/DataTableShell.vue'
import StatusBadge from '../ui/StatusBadge.vue'
import AppModal from '../ui/AppModal.vue'
import { withSmoothDelay } from '../../composables/useSmoothLoad'

const staffList = ref([])
const loading = ref(true)
const submitting = ref(false)

const newStaff = ref({ name: '', username: '', email: '', password: '', contact_details: '' })
const editData = ref({ id: null, name: '', contact_details: '' })

const getHeaders = () => ({
  'Authentication-Token': localStorage.getItem('token'),
  'Content-Type': 'application/json'
})

const fetchStaff = async () => {
  loading.value = true
  await withSmoothDelay(async () => {
    try {
      const res = await fetch('/api/admin/staff', { headers: getHeaders() })
      if (res.ok) staffList.value = await res.json()
    } catch (error) {
      console.error(error)
    }
  })
  loading.value = false
}

const openEditModal = (staff) => {
  editData.value = { id: staff.id, name: staff.name, contact_details: staff.contact_details }
}

const submitEditStaff = async () => {
  try {
    const res = await fetch(`/api/admin/staff/${editData.value.id}`, {
      method: 'PUT',
      headers: getHeaders(),
      body: JSON.stringify(editData.value)
    })
    if (res.ok) {
      document.querySelector('#editStaffModal .btn-close').click()
      toast.success('Staff profile updated')
      fetchStaff()
    } else {
      toast.error('Failed to update staff.')
    }
  } catch (error) {
    toast.error('Server error.')
  }
}

const submitCreateStaff = async () => {
  submitting.value = true
  try {
    const res = await fetch('/api/admin/staff', {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify(newStaff.value)
    })
    if (res.ok) {
      document.querySelector('#createStaffModal .btn-close').click()
      toast.success('Staff account provisioned')
      newStaff.value = { name: '', username: '', email: '', password: '', contact_details: '' }
      fetchStaff()
    } else {
      const data = await res.json().catch(() => ({}))
      toast.error(data.message || 'Error creating staff profile.')
    }
  } catch (error) {
    toast.error('Server connection failed.')
  } finally {
    submitting.value = false
  }
}

const toggleStatus = async (userId) => {
  if (!confirm('Change access status for this staff member?')) return
  try {
    const res = await fetch(`/api/admin/users/${userId}/toggle-status`, {
      method: 'POST',
      headers: getHeaders()
    })
    if (res.ok) {
      toast.success('Staff access status updated')
      fetchStaff()
    } else {
      toast.error('Failed to update access status.')
    }
  } catch (error) {
    toast.error('Server error.')
  }
}

onMounted(fetchStaff)
</script>
