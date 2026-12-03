<template>
  <div>
    <Transition name="fl-data-fade" mode="out-in">
      <div v-if="loading" key="loading" class="d-flex flex-column gap-4">
        <SkeletonBlock variant="stats" :count="4" />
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
        <div class="fl-stats-grid mb-4">
          <StatCard
            class="fl-soft-enter"
            style="animation-delay: 0.02s"
            label="Published Treks"
            :value="stats.total_treks || 0"
            hint="All scheduled itineraries"
            icon="bi-compass"
            tone="primary"
          />
          <StatCard
            class="fl-soft-enter"
            style="animation-delay: 0.08s"
            label="Active Trekkers"
            :value="stats.total_users || 0"
            hint="Registered trekker accounts"
            icon="bi-people"
            tone="sage"
          />
          <StatCard
            class="fl-soft-enter"
            style="animation-delay: 0.14s"
            label="Staff Guides"
            :value="stats.total_staff || 0"
            hint="Provisioned field leaders"
            icon="bi-person-badge"
            tone="amber"
          />
          <StatCard
            class="fl-soft-enter"
            style="animation-delay: 0.2s"
            label="Total Bookings"
            :value="stats.total_bookings || 0"
            hint="Cumulative reservations"
            icon="bi-calendar2-check"
            dark
          />
        </div>

        <DataTableShell
          class="fl-soft-enter"
          style="animation-delay: 0.16s"
          title="Recent Bookings"
          :count="bookings.length"
          :empty="bookings.length === 0"
          empty-icon="bi-journal-text"
          empty-title="No bookings yet"
          empty-description="Trekker reservations will appear here as soon as routes are booked."
        >
          <table class="fl-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Trekker</th>
                <th>Trek Route</th>
                <th>Date & Time</th>
                <th class="text-end">Status</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="b in bookings" :key="b.id">
                <td class="text-muted fl-num">#{{ b.id }}</td>
                <td>
                  <div class="d-flex align-items-center gap-3">
                    <span class="fl-avatar">{{ (b.trekker_name || '?').slice(0, 2).toUpperCase() }}</span>
                    <div>
                      <div class="fw-medium">{{ b.trekker_name }}</div>
                      <div class="small text-muted">{{ b.trekker_email }}</div>
                    </div>
                  </div>
                </td>
                <td>{{ b.trek_name }}</td>
                <td class="small text-muted fl-num">{{ b.booking_date }}</td>
                <td class="text-end">
                  <StatusBadge :label="b.status" />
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
import { ref, onMounted } from 'vue'
import StatCard from '../ui/StatCard.vue'
import StatusBadge from '../ui/StatusBadge.vue'
import DataTableShell from '../ui/DataTableShell.vue'
import AlertBanner from '../ui/AlertBanner.vue'
import SkeletonBlock from '../ui/SkeletonBlock.vue'
import { withSmoothDelay } from '../../composables/useSmoothLoad'

const stats = ref({})
const bookings = ref([])
const loading = ref(true)
const error = ref('')

const getHeaders = () => ({
  'Authentication-Token': localStorage.getItem('token'),
  'Content-Type': 'application/json'
})

const fetchDashboardData = async () => {
  error.value = ''
  await withSmoothDelay(async () => {
    try {
      const [statsRes, bookRes] = await Promise.all([
        fetch('/api/admin/dashboard', { headers: getHeaders() }),
        fetch('/api/admin/bookings', { headers: getHeaders() })
      ])

      if (statsRes.status === 401 || bookRes.status === 401) {
        return
      }

      if (statsRes.ok && bookRes.ok) {
        stats.value = await statsRes.json()
        bookings.value = await bookRes.json()
      } else {
        error.value = 'Failed to load dashboard metrics.'
      }
    } catch (err) {
      error.value = 'Unable to connect to the server.'
    }
  })
  loading.value = false
}

const retryLoad = () => {
  loading.value = true
  fetchDashboardData()
}

onMounted(fetchDashboardData)
</script>

<style scoped>
.fl-stats-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
}

@media (max-width: 1100px) {
  .fl-stats-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 560px) {
  .fl-stats-grid {
    grid-template-columns: 1fr;
  }
}
</style>
