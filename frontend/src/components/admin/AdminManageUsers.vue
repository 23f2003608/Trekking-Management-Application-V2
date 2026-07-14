
<template>
  <div>
    <div class="d-flex justify-content-between align-items-center mb-4 border-bottom pb-2">
      <h5 class="text-secondary fw-bold m-0">User Management</h5>
    </div>

    
    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-primary" role="status"></div>
    </div>
    
    <div v-else class="table-responsive shadow-sm rounded">
      <table class="table table-hover align-middle border mb-0">
        <thead class="table-light">
          <tr>
            <th class="ps-3">ID</th>
            <th>User Account</th>
            <th>Role</th> 
            <th>Status</th>
            <th class="text-end pe-3">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="users.length === 0">
            <td colspan="5" class="text-center py-4 text-muted">No users found.</td>
          </tr>
          <tr v-for="user in users" :key="user.id">
            <td class="ps-3 text-muted small">#{{ user.id }}</td>
            <td>
              <span class="fw-bold d-block text-dark">{{ user.username }}</span>
              <small class="text-muted">{{ user.email }}</small>
            </td>
            
            
            <td>
              <span class="badge border" :class="getRoleBadge(user.role)">
                {{ user.role }}
              </span>
            </td>

            <td>
              <span class="badge" :class="user.is_active ? 'bg-success' : 'bg-danger'">
                {{ user.is_active ? 'Active' : 'Suspended' }}
              </span>
            </td>
            <td class="text-end pe-3">
              <button @click="toggleStatus(user.id)" class="btn btn-sm fw-bold" :class="user.is_active ? 'btn-outline-danger' : 'btn-outline-success'">
                {{ user.is_active ? 'Suspend' : 'Activate' }}
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';

const users = ref([]);
const loading = ref(true);

const getHeaders = () => ({
  'Authentication-Token': localStorage.getItem('token'),
  'Content-Type': 'application/json'
});

const fetchUsers = async () => {
  loading.value = true;
  try {
    const res = await fetch('/api/admin/users', { headers: getHeaders() });
    if (res.ok) {
      users.value = await res.json();
    }
  } catch (error) {
    console.error('Failed to fetch users:', error);
  } finally {
    loading.value = false;
  }
};

const toggleStatus = async (userId) => {
  if(!confirm("Are you sure you want to change this user's account status?")) return;
  
  try {
    const res = await fetch(`/api/admin/users/${userId}/toggle-status`, {
      method: 'POST', 
      headers: getHeaders()
    });
    
    if (res.ok) {
      fetchUsers(); 
    } else {
      alert("Failed to update user status.");
    }
  } catch (error) {
    alert('Server error.');
  }
};


const getRoleBadge = (role) => {
  if (!role) return 'text-muted border-secondary bg-light';
  const roleLower = role.toLowerCase();
  
  if (roleLower.includes('admin')) return 'text-primary border-primary bg-primary bg-opacity-10';
  if (roleLower.includes('staff')) return 'text-info border-info bg-info bg-opacity-10';
  return 'text-secondary border-secondary bg-light'; 
};

onMounted(() => {
  fetchUsers();
});
</script>