
<template>
  <div class="container-fluid py-4">
    
    <div class="d-flex justify-content-between align-items-center mb-4 border-bottom pb-3">
      <div class="d-flex align-items-center">
        <i class="bi bi-mountains-fill fs-3 text-primary me-2"></i>
        <h4 class="fw-bold m-0 text-dark">Staff Console</h4>
      </div>
      <div>
        <span class="badge bg-secondary px-3 py-2 fs-6 rounded-pill">
          <i class="bi bi-person-badge me-1"></i> Trekking Staff
        </span>
      </div>
    </div>

    <div class="row">
      
      <div class="col-md-3 col-lg-2 mb-4">
        <div class="list-group shadow-sm sticky-top" style="top: 20px;">
          <button 
            class="list-group-item list-group-item-action py-3 fw-medium d-flex align-items-center"
            :class="{ 'active fw-bold': currentView === 'overview' }"
            @click="switchToOverview"
          >
            <i class="bi bi-grid-1x2 me-2"></i> My Dashboard
          </button>
          
          <button 
            v-if="selectedTrekId"
            class="list-group-item list-group-item-action py-3 fw-bold d-flex align-items-center bg-light text-primary border-primary"
          >
            <i class="bi bi-sliders2 me-2"></i> Managing Trek #{{ selectedTrekId }}
          </button>
        </div>
      </div>

      
      <div class="col-md-9 col-lg-10">
        <div class="card border-0 shadow-sm p-4 bg-white rounded-3 min-vh-50">
          <StaffOverview 
            v-if="currentView === 'overview'" 
            @manage-trek="handleManageTrek" 
          />
          
          <StaffManageTrek 
            v-if="currentView === 'manage'" 
            :trek-id="selectedTrekId" 
            @back="switchToOverview" 
          />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import StaffOverview from './StaffOverview.vue';
import StaffManageTrek from './StaffManageTrek.vue';

const currentView = ref('overview');
const selectedTrekId = ref(null);

const handleManageTrek = (trekId) => {
  selectedTrekId.value = trekId;
  currentView.value = 'manage';
};

const switchToOverview = () => {
  selectedTrekId.value = null;
  currentView.value = 'overview';
};
</script>