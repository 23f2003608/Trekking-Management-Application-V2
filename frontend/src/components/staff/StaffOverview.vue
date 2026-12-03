<template>
  <div>
    <Transition name="fl-data-fade" mode="out-in">
      <div v-if="loading" key="loading" class="d-flex flex-column gap-4">
        <SkeletonBlock variant="stats" :count="3" />
        <div class="fl-panel overflow-hidden">
          <SkeletonBlock variant="table" :rows="4" />
        </div>
      </div>

      <div v-else-if="error" key="error" class="fl-panel p-4">
        <AlertBanner tone="danger" :message="error" class="mb-3" />
        <button type="button" class="fl-btn fl-btn-secondary fl-btn-sm" @click="retryLoad">
          <i class="bi bi-arrow-clockwise"></i>
          <span>Retry</span>
        </button>
      </div>

      <div v-else key="loaded">
        <div class="fl-staff-stats mb-4">
          <StatCard
            class="fl-soft-enter"
            style="animation-delay: 0.02s"
            label="Assigned Treks"
            :value="treks.length"
            hint="Routes under your guidance"
            icon="bi-map"
            tone="primary"
          />
          <StatCard
            class="fl-soft-enter"
            style="animation-delay: 0.09s"
            label="Total Participants"
            :value="totalParticipants"
            hint="Confirmed trekkers across routes"
            icon="bi-people"
            tone="sage"
          />
          <StatCard
            class="fl-soft-enter"
            style="animation-delay: 0.16s"
            label="Ongoing Treks"
            :value="activeTreksCount"
            hint="Currently open or started"
            icon="bi-compass"
            dark
          />
        </div>

        <DataTableShell
          class="fl-soft-enter"
          style="animation-delay: 0.14s"
          title="Assigned Routes"
          :count="filteredTreks.length"
          :empty="filteredTreks.length === 0"
          empty-icon="bi-signpost-split"
          empty-title="No matching routes"
          empty-description="Routes assigned to you by an organizer will appear here."
        >
          <template #toolbar>
            <div style="width: 240px;">
              <SearchInput v-model="searchQuery" placeholder="Search routes..." />
            </div>
          </template>

          <table class="fl-table">
            <thead>
              <tr>
                <th>Trek Name</th>
                <th>Location</th>
                <th>Difficulty</th>
                <th>Timeline</th>
                <th class="text-center">Slots Left</th>
                <th class="text-center">Status</th>
                <th class="text-end">Action</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="trek in filteredTreks" :key="trek.id">
                <td>
                  <div class="fw-medium">{{ trek.name }}</div>
                  <div class="small text-muted fl-num">ID #{{ trek.id }}</div>
                </td>
                <td>{{ trek.location }}</td>
                <td>
                  <StatusBadge :label="trek.difficulty" />
                </td>
                <td class="small fl-num">
                  <div>{{ trek.start_date }} &rarr; {{ trek.end_date }}</div>
                  <div class="text-muted">{{ trek.duration }} Days</div>
                </td>
                <td class="text-center fw-medium fl-num">{{ trek.slots_left }}</td>
                <td class="text-center">
                  <StatusBadge :label="trek.status" />
                </td>
                <td class="text-end">
                  <button @click="$emit('manage-trek', trek.id)" class="fl-btn fl-btn-dark fl-btn-sm">
                    <span>Manage</span>
                    <i class="bi bi-arrow-right"></i>
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </DataTableShell>
      </div>
    </Transition>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import StatCard from '../ui/StatCard.vue'
import StatusBadge from '../ui/StatusBadge.vue'
import SearchInput from '../ui/SearchInput.vue'
import DataTableShell from '../ui/DataTableShell.vue'
import AlertBanner from '../ui/AlertBanner.vue'
import SkeletonBlock from '../ui/SkeletonBlock.vue'
import { withSmoothDelay } from '../../composables/useSmoothLoad'

defineEmits(['manage-trek'])

const treks = ref([])
const loading = ref(true)
const error = ref('')
const searchQuery = ref('')

const totalParticipants = computed(() =>
  treks.value.reduce((sum, item) => sum + (item.registered_participants_count || 0), 0)
)

const activeTreksCount = computed(
  () => treks.value.filter((t) => t.status === 'Open' || t.status === 'Started').length
)

const filteredTreks = computed(() => {
  if (!searchQuery.value) return treks.value
  const q = searchQuery.value.toLowerCase()
  return treks.value.filter(
    (t) => t.name.toLowerCase().includes(q) || t.location.toLowerCase().includes(q)
  )
})

const fetchDashboard = async () => {
  error.value = ''
  await withSmoothDelay(async () => {
    try {
      const response = await fetch('/api/staff/dashboard', {
        headers: {
          'Authentication-Token': localStorage.getItem('token') || '',
          'Content-Type': 'application/json',
          Accept: 'application/json'
        }
      })
      if (response.status === 401 || response.redirected) {
        return
      }
      if (response.ok) {
        treks.value = await response.json()
      } else {
        const errData = await response.json().catch(() => ({}))
        error.value = errData.message || 'Failed to load assigned treks.'
      }
    } catch (err) {
      error.value = 'Server connection error.'
    }
  })
  loading.value = false
}

const retryLoad = () => {
  loading.value = true
  fetchDashboard()
}

onMounted(fetchDashboard)
</script>

<style scoped>
.fl-staff-stats {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
}

@media (max-width: 768px) {
  .fl-staff-stats {
    grid-template-columns: 1fr;
  }
}
</style>
