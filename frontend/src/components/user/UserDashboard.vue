
<template>
  <div class="container-fluid py-4">
    
    <div class="d-flex justify-content-between align-items-center mb-4 border-bottom pb-3">
      <div class="d-flex align-items-center">
        <i class="bi bi-compass-fill fs-3 text-success me-2"></i>
        <h4 class="fw-bold m-0 text-dark">Trekker Portal</h4>
      </div>
      <div>
        <span class="badge bg-success px-3 py-2 fs-6 rounded-pill shadow-sm">
          <i class="bi bi-person-walking me-1"></i> User
        </span>
      </div>
    </div>

    <div class="row">
      
      <div class="col-md-3 col-lg-2 mb-4">
        <div class="list-group shadow-sm sticky-top" style="top: 20px;">
          <button 
            class="list-group-item list-group-item-action py-3 fw-medium d-flex align-items-center"
            :class="{ 'active fw-bold': currentTab === 'overview' }"
            @click="currentTab = 'overview'"
          >
            <i class="bi bi-person-circle me-2"></i> My Profile
          </button>
          
          <button 
            class="list-group-item list-group-item-action py-3 fw-medium d-flex align-items-center"
            :class="{ 'active fw-bold': currentTab === 'browse' }"
            @click="currentTab = 'browse'"
          >
            <i class="bi bi-search me-2"></i> Browse Treks
          </button>

          <button 
            class="list-group-item list-group-item-action py-3 fw-medium d-flex align-items-center"
            :class="{ 'active fw-bold': currentTab === 'history' }"
            @click="currentTab = 'history'"
          >
            <i class="bi bi-clock-history me-2"></i> My Bookings
          </button>
        </div>
      </div>

      
      <div class="col-md-9 col-lg-10">
        <div class="card border-0 shadow-sm p-4 bg-white rounded-3 min-vh-50">
          <UserOverview v-if="currentTab === 'overview'" @navigate="currentTab = $event" />
          <UserBrowseTreks v-if="currentTab === 'browse'" @navigate="currentTab = $event" />
          <UserTrekkingHistory v-if="currentTab === 'history'" />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import UserOverview from './UserOverview.vue';
import UserBrowseTreks from './UserBrowseTreks.vue';
import UserTrekkingHistory from './UserTrekkingHistory.vue';

const currentTab = ref('overview');
</script>