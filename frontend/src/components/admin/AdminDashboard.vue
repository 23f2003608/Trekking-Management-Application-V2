<template>
  <AppShell
    portal-name="Admin Console"
    role-label="Admin"
    :nav-items="navItems"
    :active-key="currentTab"
    :page-title="activePageTitle"
    @select="currentTab = $event"
    @agent-mutated="refreshKey += 1"
  >
    <Transition name="flow-fade" mode="out-in">
      <AdminStats v-if="currentTab === 'stats'" :key="`stats-${refreshKey}`" />
      <AdminManageTreks v-else-if="currentTab === 'treks'" :key="`treks-${refreshKey}`" />
      <AdminManageStaff v-else-if="currentTab === 'staff'" :key="`staff-${refreshKey}`" />
      <AdminManageUsers v-else-if="currentTab === 'users'" :key="`users-${refreshKey}`" />
    </Transition>
  </AppShell>
</template>

<script setup>
import { ref, computed } from 'vue'
import AppShell from '../layout/AppShell.vue'
import AdminStats from './AdminStats.vue'
import AdminManageTreks from './AdminManageTreks.vue'
import AdminManageStaff from './AdminManageStaff.vue'
import AdminManageUsers from './AdminManageUsers.vue'

const currentTab = ref('stats')
const refreshKey = ref(0)

const navItems = [
  { key: 'stats', label: 'Overview', icon: 'bi-grid-1x2' },
  { key: 'treks', label: 'Trek Itineraries', icon: 'bi-compass' },
  { key: 'staff', label: 'Staff Roster', icon: 'bi-person-badge' },
  { key: 'users', label: 'User Directory', icon: 'bi-people' }
]

const activePageTitle = computed(() => {
  const match = navItems.find((i) => i.key === currentTab.value)
  return match ? match.label : 'Overview'
})
</script>
