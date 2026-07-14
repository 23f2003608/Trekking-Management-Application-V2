
<template>
  <div>
    <div class="d-flex justify-content-between align-items-center mb-4 border-bottom pb-2">
      <h5 class="text-secondary fw-bold m-0">Staff Roster</h5>
      <button class="btn btn-primary btn-sm fw-bold px-3" data-bs-toggle="modal" data-bs-target="#createStaffModal">
        <i class="bi bi-plus-lg me-1"></i> Add Staff
      </button>
    </div>

    <div class="table-responsive">
      <table class="table table-hover align-middle border">
        <thead class="table-light">
          <tr>
            <th class="ps-3">Name & Contact</th>
            <th>Account details</th>
            <th>Assigned Treks</th>
            <th>Status</th>
            <th class="text-end pe-3">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="loading">
            <td colspan="5" class="text-center py-4 text-muted">Loading staff records...</td>
          </tr>
          <tr v-else-if="staffList.length === 0">
            <td colspan="5" class="text-center py-4 text-muted">No staff members registered.</td>
          </tr>
          <tr v-for="staff in staffList" :key="staff.id">
            <td class="ps-3">
              <span class="fw-bold d-block text-dark">{{ staff.name }}</span>
              <small class="text-muted"><i class="bi bi-telephone-fill me-1"></i>{{ staff.contact_details || 'N/A' }}</small>
            </td>
            <td>
              <span class="d-block">{{ staff.email }}</span>
              <small class="text-muted">@{{ staff.username }}</small>
            </td>
            <td>
              <span v-if="staff.assigned_treks && staff.assigned_treks.length > 0">
                <span v-for="(t, i) in staff.assigned_treks" :key="i" class="badge bg-info text-dark me-1 mb-1">{{ t }}</span>
              </span>
              <span v-else class="text-muted small">None</span>
            </td>
            <td>
              <span class="badge" :class="staff.is_active ? 'bg-success' : 'bg-danger'">
                {{ staff.is_active ? 'Active' : 'Suspended' }}
              </span>
            </td>
            <td class="text-end pe-3">
              <button @click="openEditModal(staff)" class="btn btn-sm btn-outline-primary fw-bold me-2" data-bs-toggle="modal" data-bs-target="#editStaffModal">
                Edit
              </button>
              <button @click="toggleStatus(staff.user_id)" class="btn btn-sm fw-bold" :class="staff.is_active ? 'btn-outline-danger' : 'btn-outline-success'">
                {{ staff.is_active ? 'Suspend' : 'Activate' }}
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    
    <div class="modal fade" id="editStaffModal" tabindex="-1" aria-hidden="true">
      <div class="modal-dialog">
        <div class="modal-content border-0 shadow">
          <div class="modal-header bg-light border-bottom-0">
            <h6 class="modal-title fw-bold">Edit Staff Profile</h6>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <form @submit.prevent="submitEditStaff">
            <div class="modal-body">
              <div class="mb-3">
                <label class="form-label small fw-bold text-muted">Full Name</label>
                <input type="text" class="form-control" v-model="editData.name" required>
              </div>
              <div class="mb-3">
                <label class="form-label small fw-bold text-muted">Contact Details</label>
                <input type="text" class="form-control" v-model="editData.contact_details">
              </div>
            </div>
            <div class="modal-footer bg-light border-top-0">
              <button type="button" class="btn btn-secondary btn-sm" data-bs-dismiss="modal">Cancel</button>
              <button type="submit" class="btn btn-primary btn-sm fw-bold px-3">Save Changes</button>
            </div>
          </form>
        </div>
      </div>
    </div>

    
    <div class="modal fade" id="createStaffModal" tabindex="-1" aria-hidden="true">
      <div class="modal-dialog">
        <div class="modal-content border-0 shadow">
          <div class="modal-header bg-light border-bottom-0">
            <h6 class="modal-title fw-bold">Provision New Staff Account</h6>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <form @submit.prevent="submitCreateStaff">
            <div class="modal-body">
              <div v-if="formError" class="alert alert-danger py-2 small">{{ formError }}</div>
              
              <div class="mb-3">
                <label class="form-label small fw-bold text-muted">Full Name</label>
                <input type="text" class="form-control" v-model="newStaff.name" required>
              </div>
              <div class="mb-3">
                <label class="form-label small fw-bold text-muted">Username</label>
                <input type="text" class="form-control" v-model="newStaff.username" required>
              </div>
              <div class="mb-3">
                <label class="form-label small fw-bold text-muted">Email</label>
                <input type="email" class="form-control" v-model="newStaff.email" required>
              </div>
              <div class="mb-3">
                <label class="form-label small fw-bold text-muted">Initial Password</label>
                <input type="password" class="form-control" v-model="newStaff.password" required>
              </div>
              <div class="mb-3">
                <label class="form-label small fw-bold text-muted">Contact Details</label>
                <input type="text" class="form-control" v-model="newStaff.contact_details">
              </div>
            </div>
            <div class="modal-footer bg-light border-top-0">
              <button type="button" class="btn btn-secondary btn-sm" data-bs-dismiss="modal">Cancel</button>
              <button type="submit" class="btn btn-primary btn-sm fw-bold px-3" :disabled="submitting">
                {{ submitting ? 'Processing...' : 'Create Account' }}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';

const staffList = ref([]);
const loading = ref(true);
const submitting = ref(false);
const formError = ref('');

const newStaff = ref({ name: '', username: '', email: '', password: '', contact_details: '' });
const editData = ref({ id: null, name: '', contact_details: '' });

const getHeaders = () => ({
  'Authentication-Token': localStorage.getItem('token'),
  'Content-Type': 'application/json'
});

const fetchStaff = async () => {
  loading.value = true;
  try {
    const res = await fetch('/api/admin/staff', { headers: getHeaders() });
    if (res.ok) staffList.value = await res.json();
  } catch (error) { console.error(error); } 
  finally { loading.value = false; }
};

const openEditModal = (staff) => {
  editData.value = { id: staff.id, name: staff.name, contact_details: staff.contact_details };
};

const submitEditStaff = async () => {
  try {
    const res = await fetch(`/api/admin/staff/${editData.value.id}`, {
      method: 'PUT',
      headers: getHeaders(),
      body: JSON.stringify(editData.value)
    });
    if (res.ok) {
      document.querySelector('#editStaffModal .btn-close').click();
      fetchStaff();
    } else alert('Failed to update staff.');
  } catch (error) { alert('Server error.'); }
};

const submitCreateStaff = async () => {
  formError.value = ''; submitting.value = true;
  try {
    const res = await fetch('/api/admin/staff', {
      method: 'POST', headers: getHeaders(), body: JSON.stringify(newStaff.value)
    });
    if (res.ok) {
      document.querySelector('#createStaffModal .btn-close').click();
      newStaff.value = { name: '', username: '', email: '', password: '', contact_details: '' };
      fetchStaff();
    } else {
      const data = await res.json();
      formError.value = data.message || 'Error creating staff profile.';
    }
  } catch (error) { formError.value = 'Server connection failed.'; } 
  finally { submitting.value = false; }
};

const toggleStatus = async (userId) => {
  if(!confirm("Change access status for this staff member?")) return;
  try {
    const res = await fetch(`/api/admin/users/${userId}/toggle-status`, {
      method: 'POST', headers: getHeaders()
    });
    if (res.ok) fetchStaff();
  } catch (error) { alert('Server error.'); }
};

onMounted(fetchStaff);
</script>