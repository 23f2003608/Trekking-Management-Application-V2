<template>
  <DataTableShell
    title="User Directory"
    :count="users.length"
    :loading="loading"
    loading-text="Loading user accounts..."
    :empty="users.length === 0"
    empty-icon="bi-people"
    empty-title="No users found"
    empty-description="Registered trekkers and staff accounts will appear here."
  >
    <table class="fl-table">
      <thead>
        <tr>
          <th>ID</th>
          <th>User Account</th>
          <th>Role</th>
          <th>Status</th>
          <th class="text-end">Access</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="user in users" :key="user.id">
          <td class="text-muted fl-num">#{{ user.id }}</td>
          <td>
            <div class="d-flex align-items-center gap-3">
              <span class="fl-avatar">{{ (user.username || 'U').slice(0, 2).toUpperCase() }}</span>
              <div>
                <div class="fw-semibold">{{ user.username }}</div>
                <div class="small text-muted">{{ user.email }}</div>
              </div>
            </div>
          </td>
          <td>
            <StatusBadge :label="user.role" />
          </td>
          <td>
            <StatusBadge :label="user.is_active ? 'Active' : 'Suspended'" />
          </td>
          <td class="text-end">
            <button
              @click="toggleStatus(user.id)"
              class="fl-btn fl-btn-sm"
              :class="user.is_active ? 'fl-btn-danger-soft' : 'fl-btn-sage-soft'"
            >
              {{ user.is_active ? 'Suspend' : 'Activate' }}
            </button>
          </td>
        </tr>
      </tbody>
    </table>
  </DataTableShell>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { toast } from 'vue-sonner'
import DataTableShell from '../ui/DataTableShell.vue'
import StatusBadge from '../ui/StatusBadge.vue'
import { withSmoothDelay } from '../../composables/useSmoothLoad'

const users = ref([])
const loading = ref(true)

const getHeaders = () => ({
  'Authentication-Token': localStorage.getItem('token'),
  'Content-Type': 'application/json'
})

const fetchUsers = async () => {
  loading.value = true
  await withSmoothDelay(async () => {
    try {
      const res = await fetch('/api/admin/users', { headers: getHeaders() })
      if (res.ok) {
        users.value = await res.json()
      }
    } catch (error) {
      console.error('Failed to fetch users:', error)
    }
  })
  loading.value = false
}

const toggleStatus = async (userId) => {
  if (!confirm("Are you sure you want to change this user's account status?")) return

  try {
    const res = await fetch(`/api/admin/users/${userId}/toggle-status`, {
      method: 'POST',
      headers: getHeaders()
    })

    if (res.ok) {
      toast.success('User status updated')
      fetchUsers()
    } else {
      toast.error('Failed to update user status.')
    }
  } catch (error) {
    toast.error('Server error.')
  }
}

onMounted(fetchUsers)
</script>
