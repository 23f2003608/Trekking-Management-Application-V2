<template>
  <AppShell
    portal-name="Trekker Portal"
    role-label="Trekker"
    :nav-items="navItems"
    :active-key="currentTab"
    :page-title="activePageTitle"
    @select="currentTab = $event"
    @agent-mutated="refreshKey += 1"
  >
    <template #header-actions>
      <button
        v-if="currentTab !== 'browse'"
        type="button"
        class="fl-btn fl-btn-pine fl-btn-sm"
        @click="currentTab = 'browse'"
      >
        <i class="bi bi-compass"></i>
        <span>Explore Treks</span>
      </button>
    </template>

    <Transition name="flow-fade" mode="out-in">
      <UserOverview v-if="currentTab === 'overview'" :key="`overview-${refreshKey}`" @navigate="currentTab = $event" />
      <UserBrowseTreks v-else-if="currentTab === 'browse'" :key="`browse-${refreshKey}`" @navigate="currentTab = $event" />
      <UserTrekkingHistory v-else-if="currentTab === 'history'" :key="`history-${refreshKey}`" />
    </Transition>
  </AppShell>
</template>

<script setup>
import { ref, computed } from 'vue'
import AppShell from '../layout/AppShell.vue'
import UserOverview from './UserOverview.vue'
import UserBrowseTreks from './UserBrowseTreks.vue'
import UserTrekkingHistory from './UserTrekkingHistory.vue'

const currentTab = ref('overview')
const refreshKey = ref(0)

const navItems = [
  { key: 'overview', label: 'My Profile', icon: 'bi-person-circle' },
  { key: 'browse', label: 'Explore Treks', icon: 'bi-compass' },
  { key: 'history', label: 'My Bookings', icon: 'bi-clock-history' }
]

const activePageTitle = computed(() => {
  const match = navItems.find((i) => i.key === currentTab.value)
  return match ? match.label : 'My Profile'
})
</script>
