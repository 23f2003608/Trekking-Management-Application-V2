<template>
  <AppShell
    portal-name="Guide Console"
    role-label="Staff"
    :nav-items="navItems"
    :active-key="currentView"
    :page-title="activePageTitle"
    @select="handleNavSelect"
    @agent-mutated="refreshKey += 1"
  >
    <template #header-actions>
      <button
        v-if="currentView === 'manage'"
        type="button"
        class="fl-btn fl-btn-secondary fl-btn-sm"
        @click="switchToOverview"
      >
        <i class="bi bi-arrow-left"></i>
        <span>All Routes</span>
      </button>
    </template>

    <Transition name="flow-fade" mode="out-in">
      <StaffOverview
        v-if="currentView === 'overview'"
        :key="`overview-${refreshKey}`"
        @manage-trek="handleManageTrek"
      />
      <StaffManageTrek
        v-else-if="currentView === 'manage'"
        :key="`manage-${selectedTrekId}-${refreshKey}`"
        :trek-id="selectedTrekId"
        @back="switchToOverview"
      />
    </Transition>
  </AppShell>
</template>

<script setup>
import { ref, computed } from 'vue'
import AppShell from '../layout/AppShell.vue'
import StaffOverview from './StaffOverview.vue'
import StaffManageTrek from './StaffManageTrek.vue'

const currentView = ref('overview')
const selectedTrekId = ref(null)
const refreshKey = ref(0)

const navItems = computed(() => {
  const items = [{ key: 'overview', label: 'My Assigned Routes', icon: 'bi-grid-1x2' }]
  if (selectedTrekId.value) {
    items.push({
      key: 'manage',
      label: `Managing Trek #${selectedTrekId.value}`,
      icon: 'bi-sliders2'
    })
  }
  return items
})

const activePageTitle = computed(() =>
  currentView.value === 'manage' && selectedTrekId.value
    ? `Route Configuration #${selectedTrekId.value}`
    : 'My Assigned Routes'
)

const handleNavSelect = (key) => {
  if (key === 'overview') switchToOverview()
  else if (key === 'manage' && selectedTrekId.value) currentView.value = 'manage'
}

const handleManageTrek = (trekId) => {
  selectedTrekId.value = trekId
  currentView.value = 'manage'
}

const switchToOverview = () => {
  selectedTrekId.value = null
  currentView.value = 'overview'
}
</script>
