
<template>
  <div>
    <div class="d-flex justify-content-between align-items-center mb-4 border-bottom pb-2">
      <h5 class="text-secondary fw-bold m-0">Trek Itineraries</h5>
      <button class="btn btn-primary btn-sm fw-bold px-3" data-bs-toggle="modal" data-bs-target="#createTrekModal" @click="fetchStaffDropdown">
        <i class="bi bi-plus-lg me-1"></i> Add Trek
      </button>
    </div>

    
    <div class="mb-4 col-md-6">
      <div class="input-group input-group-sm shadow-sm">
        <span class="input-group-text bg-white"><i class="bi bi-search text-muted"></i></span>
        <input type="text" class="form-control" placeholder="Search by name or location..." v-model="searchQuery">
      </div>
    </div>

    
    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-primary" role="status"></div>
    </div>
    
    <div v-else class="table-responsive">
      <table class="table table-hover align-middle border">
        <thead class="table-light">
          <tr>
            <th class="ps-3">Route</th>
            <th>Location</th>
            <th>Staff Lead</th>
            <th>Capacity</th>
            <th>Status</th>
            <th class="text-end pe-3">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="filteredTreks.length === 0">
            <td colspan="6" class="text-center py-4 text-muted">No trekking records match your search.</td>
          </tr>
          <tr v-for="trek in filteredTreks" :key="trek.id">
            <td class="ps-3">
              <span class="fw-bold d-block text-dark">{{ trek.name }}</span>
              <small class="text-muted">{{ trek.duration }} Days | Start: {{ trek.start_date }}</small>
            </td>
            <td>{{ trek.location }}</td>
            <td><i class="bi bi-person-badge text-primary me-1"></i>{{ trek.assigned_staff_name || 'Unassigned' }}</td>
            <td>
              <span class="fw-bold text-dark">{{ trek.available_slots }}</span>
              <small class="text-muted"> / {{ trek.total_slots || trek.available_slots }}</small>
            </td>
            <td>
              <span class="badge border py-1 px-2" :class="getStatusClass(trek.status)">{{ trek.status }}</span>
            </td>
            <td class="text-end pe-3">
              <button class="btn btn-sm btn-outline-primary fw-bold me-2" data-bs-toggle="modal" data-bs-target="#editTrekModal" @click="openEditModal(trek)">
                Edit
              </button>
              <button class="btn btn-sm btn-outline-danger fw-bold" @click="deleteTrek(trek.id)">
                Delete
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    
    <div class="modal fade" id="editTrekModal" tabindex="-1" aria-hidden="true">
      <div class="modal-dialog modal-lg">
        <div class="modal-content border-0 shadow">
          <div class="modal-header bg-light border-bottom-0">
            <h6 class="modal-title fw-bold">Update Trek / Reassign Staff</h6>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <form @submit.prevent="submitUpdateTrek">
            <div class="modal-body row g-3">
              <div class="col-md-6">
                <label class="form-label small fw-bold text-muted">Trek Name</label>
                <input type="text" class="form-control form-control-sm" v-model="editTrek.name" required>
              </div>
              <div class="col-md-6">
                <label class="form-label small fw-bold text-muted">Status</label>
                <select class="form-select form-select-sm" v-model="editTrek.status">
                  <option value="Pending">Pending</option>
                  <option value="Approved">Approved</option>
                  <option value="Open">Open</option>
                  <option value="Closed">Closed</option>
                  <option value="Completed">Completed</option>
                </select>
              </div>
              <div class="col-md-4">
                <label class="form-label small fw-bold text-muted">Total Slots</label>
                <input type="number" class="form-control form-control-sm" v-model="editTrek.total_slots" required>
              </div>
              <div class="col-md-4">
                <label class="form-label small fw-bold text-muted">Available Slots</label>
                <input type="number" class="form-control form-control-sm" v-model="editTrek.available_slots" required>
              </div>
              <div class="col-md-4">
                <label class="form-label small fw-bold text-muted">Assign Staff Manager</label>
                <select class="form-select form-select-sm" v-model="editTrek.staff_id">
                  <option value="" disabled>Select staff member...</option>
                  <option v-for="staff in staffProfiles" :key="staff.id" :value="staff.id">
                    {{ staff.name }} (ID: {{ staff.id }})
                  </option>
                </select>
              </div>
            </div>
            <div class="modal-footer bg-light border-top-0">
              <button type="button" class="btn btn-secondary btn-sm" data-bs-dismiss="modal">Cancel</button>
              <button type="submit" class="btn btn-primary btn-sm fw-bold px-3">Update Trek</button>
            </div>
          </form>
        </div>
      </div>
    </div>

    
    <div class="modal fade" id="createTrekModal" tabindex="-1" aria-hidden="true">
      <div class="modal-dialog modal-lg">
        <div class="modal-content border-0 shadow">
          <div class="modal-header bg-light border-bottom-0">
            <h6 class="modal-title fw-bold">Publish New Route</h6>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <form @submit.prevent="submitNewTrek">
            <div class="modal-body row g-3">
                <div class="col-md-6">
                  <label class="form-label small fw-bold text-muted">Trek Name</label>
                  <input type="text" class="form-control form-control-sm" v-model="newTrek.name" required>
                </div>
                <div class="col-md-6">
                  <label class="form-label small fw-bold text-muted">Location</label>
                  <input type="text" class="form-control form-control-sm" v-model="newTrek.location" required>
                </div>
                <div class="col-md-4">
                  <label class="form-label small fw-bold text-muted">Difficulty</label>
                  <select class="form-select form-select-sm" v-model="newTrek.difficulty">
                    <option value="Easy">Easy</option>
                    <option value="Moderate">Moderate</option>
                    <option value="Hard">Hard</option>
                  </select>
                </div>
                <div class="col-md-4">
                  <label class="form-label small fw-bold text-muted">Duration (Days)</label>
                  <input type="number" class="form-control form-control-sm" v-model="newTrek.duration" required min="1">
                </div>
                <div class="col-md-4">
                  <label class="form-label small fw-bold text-muted">Total Slots</label>
                  <input type="number" class="form-control form-control-sm" v-model="newTrek.available_slots" required min="1">
                </div>
                <div class="col-md-6">
                  <label class="form-label small fw-bold text-muted">Start Date</label>
                  <input type="date" class="form-control form-control-sm" v-model="newTrek.start_date" required>
                </div>
                <div class="col-md-6">
                  <label class="form-label small fw-bold text-muted">End Date</label>
                  <input type="date" class="form-control form-control-sm" v-model="newTrek.end_date" required>
                </div>
                <div class="col-12">
                  <label class="form-label small fw-bold text-muted">Assign Staff Manager</label>
                  <select class="form-select form-select-sm" v-model="newTrek.staff_id" required>
                    <option value="" disabled selected>Select staff member...</option>
                    <option v-for="staff in staffProfiles" :key="staff.id" :value="staff.id">
                      {{ staff.name }} (ID: {{ staff.id }})
                    </option>
                  </select>
                </div>
            </div>
            <div class="modal-footer bg-light border-top-0">
              <button type="button" class="btn btn-secondary btn-sm" data-bs-dismiss="modal">Cancel</button>
              <button type="submit" class="btn btn-primary btn-sm fw-bold px-3">Save Route</button>
            </div>
          </form>
        </div>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';

const treks = ref([]);
const staffProfiles = ref([]);
const loading = ref(true);
const searchQuery = ref('');

const newTrek = ref({
  name: '', location: '', difficulty: 'Moderate', 
  duration: '', available_slots: '', start_date: '', end_date: '', staff_id: ''
});

const editTrek = ref({ id: null, name: '', status: '', available_slots: 0, total_slots: 0, staff_id: '' });

const getHeaders = () => ({
  'Authentication-Token': localStorage.getItem('token'),
  'Content-Type': 'application/json'
});

const fetchAllTreks = async () => {
  loading.value = true;
  try {
    const res = await fetch('/api/admin/treks', { headers: getHeaders() });
    if (res.ok) {
      const data = await res.json();
      treks.value = Array.isArray(data) ? data : data.treks || [];
    }
  } catch (e) { console.error('Fetch error:', e); } 
  finally { loading.value = false; }
};

const fetchStaffDropdown = async () => {
  try {
    const res = await fetch('/api/admin/staff', { headers: getHeaders() });
    if(res.ok) staffProfiles.value = await res.json();
  } catch(err) { console.error(err); }
};

const filteredTreks = computed(() => {
  if (!searchQuery.value) return treks.value;
  const q = searchQuery.value.toLowerCase();
  return treks.value.filter(t => t.name.toLowerCase().includes(q) || t.location.toLowerCase().includes(q));
});

const submitNewTrek = async () => {
  try {
    const res = await fetch('/api/admin/treks', {
      method: 'POST', headers: getHeaders(), body: JSON.stringify(newTrek.value)
    });
    if (res.ok) {
      document.querySelector('#createTrekModal .btn-close').click();
      fetchAllTreks();
    }
  } catch (err) { alert('Network error.'); }
};

const openEditModal = async (trek) => {
  await fetchStaffDropdown();
  editTrek.value = {
    id: trek.id,
    name: trek.name,
    status: trek.status,
    available_slots: trek.available_slots,
    total_slots: trek.total_slots,
    staff_id: trek.staff_id
  };
};

const submitUpdateTrek = async () => {
  try {
    const res = await fetch(`/api/admin/treks/${editTrek.value.id}`, {
      method: 'PUT', headers: getHeaders(), body: JSON.stringify(editTrek.value)
    });
    if (res.ok) {
      document.querySelector('#editTrekModal .btn-close').click();
      fetchAllTreks();
    } else alert('Failed to update.');
  } catch (err) { alert('Network error.'); }
};

const deleteTrek = async (trekId) => {
  if(!confirm("Are you sure you want to completely remove this trek route?")) return;
  try {
    const res = await fetch(`/api/admin/treks/${trekId}`, {
      method: 'DELETE', headers: getHeaders()
    });
    if (res.ok) fetchAllTreks();
    else alert('Failed to delete trek.');
  } catch(err) { alert('Server error'); }
};

const getStatusClass = (s) => s === 'Open' ? 'text-success border-success' : s === 'Completed' ? 'text-muted border-secondary bg-light' : 'text-danger border-danger';

onMounted(() => {
  fetchAllTreks();
  fetchStaffDropdown(); 
});
</script>