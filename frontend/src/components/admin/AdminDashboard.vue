
<template>
  <div class="container-fluid py-4">
    
    <div class="d-flex justify-content-between align-items-center mb-4 border-bottom pb-3">
      <div class="d-flex align-items-center">
        <i class="bi bi-shield-lock-fill fs-3 text-primary me-2"></i>
        <h4 class="fw-bold m-0 text-dark">Admin Console</h4>
      </div>
      <div>
        <span class="badge bg-dark px-3 py-2 fs-6 rounded-pill">
          <i class="bi bi-person-badge me-1"></i> Global Admin
        </span>
      </div>
    </div>

    <div class="row">
      
      <div class="col-md-3 col-lg-2 mb-4">
        <div class="list-group shadow-sm sticky-top" style="top: 20px;">
          <button class="list-group-item list-group-item-action py-3 fw-medium" :class="{ 'active fw-bold': currentTab === 'stats' }" @click="currentTab = 'stats'">
            <i class="bi bi-speedometer2 me-2"></i> Dashboard
          </button>
          <button class="list-group-item list-group-item-action py-3 fw-medium" :class="{ 'active fw-bold': currentTab === 'treks' }" @click="currentTab = 'treks'">
            <i class="bi bi-map me-2"></i> Manage Treks
          </button>
          <button class="list-group-item list-group-item-action py-3 fw-medium" :class="{ 'active fw-bold': currentTab === 'staff' }" @click="currentTab = 'staff'">
            <i class="bi bi-person-vcard me-2"></i> Trekking Staff
          </button>
          <button class="list-group-item list-group-item-action py-3 fw-medium" :class="{ 'active fw-bold': currentTab === 'users' }" @click="currentTab = 'users'">
            <i class="bi bi-people me-2"></i> Manage Users
          </button>
        </div>
      </div>

      
      <div class="col-md-9 col-lg-10">
        <div class="card border-0 shadow-sm p-4 bg-white rounded-3 min-vh-50">
          <AdminStats v-if="currentTab === 'stats'" />
          <AdminManageTreks v-if="currentTab === 'treks'" />
          <AdminManageStaff v-if="currentTab === 'staff'" />
          <AdminManageUsers v-if="currentTab === 'users'" />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import AdminStats from './AdminStats.vue';
import AdminManageTreks from './AdminManageTreks.vue';
import AdminManageStaff from './AdminManageStaff.vue';
import AdminManageUsers from './AdminManageUsers.vue';


const currentTab = ref('stats');
</script>