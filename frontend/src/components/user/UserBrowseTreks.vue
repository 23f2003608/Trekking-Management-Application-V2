<template>
  <div>
    <!-- Filter Strip -->
    <section class="fl-filter-strip fl-panel mb-4">
      <SearchInput v-model="filters.search" placeholder="Search trek name..." @update:modelValue="fetchTreks" />
      <SearchInput v-model="filters.location" icon="bi-geo-alt" placeholder="Location..." @update:modelValue="fetchTreks" />
      <select class="form-select" v-model="filters.difficulty" @change="fetchTreks">
        <option value="">All Difficulties</option>
        <option value="Easy">Easy</option>
        <option value="Moderate">Moderate</option>
        <option value="Hard">Hard</option>
      </select>
      <input
        type="number"
        class="form-control"
        placeholder="Max Days"
        v-model="filters.duration"
        @input="fetchTreks"
        min="1"
      />
    </section>

    <Transition name="fl-data-fade" mode="out-in">
      <div v-if="loading" key="loading">
        <SkeletonBlock variant="treks" :count="3" />
      </div>

      <div v-else-if="treks.length === 0" key="empty" class="fl-panel">
        <EmptyState
          icon="bi-tree"
          title="No open routes match your filters"
          description="Try widening your difficulty, duration, or location filters."
        />
      </div>

      <div v-else key="treks" class="fl-trek-grid">
        <article
          v-for="(trek, idx) in treks"
          :key="trek.id"
          class="fl-trek-card fl-soft-enter"
          :style="{ animationDelay: `${Math.min(idx * 0.06, 0.3)}s` }"
        >
        <div class="fl-trek-top" :class="`diff-${(trek.difficulty || '').toLowerCase()}`">
          <div class="d-flex justify-content-between align-items-center">
            <span class="fl-trek-pill">{{ trek.difficulty }}</span>
            <span class="fl-trek-pill fl-num">
              <i class="bi bi-clock me-1"></i>{{ trek.duration }} Days
            </span>
          </div>
          <div class="fl-trek-loc">
            <i class="bi bi-geo-alt-fill me-1"></i>{{ trek.location }}
          </div>
        </div>

        <div class="fl-trek-body">
          <h3 class="fl-trek-title">{{ trek.name }}</h3>

          <div class="fl-trek-dates fl-num">
            <div>
              <span>Start</span>
              <strong>{{ trek.start_date }}</strong>
            </div>
            <i class="bi bi-arrow-right text-muted"></i>
            <div class="text-end">
              <span>End</span>
              <strong>{{ trek.end_date }}</strong>
            </div>
          </div>

          <div class="fl-trek-foot">
            <div>
              <span class="fl-foot-k">Availability</span>
              <strong
                class="fl-num"
                :class="trek.available_slots > 0 ? 'text-success' : 'text-danger'"
              >
                {{ trek.available_slots > 0 ? `${trek.available_slots} slots` : 'Full' }}
              </strong>
            </div>
            <button
              @click="bookTrek(trek.id)"
              class="fl-btn fl-btn-sm"
              :class="trek.available_slots > 0 ? 'fl-btn-dark' : 'fl-btn-secondary'"
              :disabled="trek.available_slots <= 0 || submitting"
            >
              <span>{{ trek.available_slots > 0 ? 'Reserve' : 'Full' }}</span>
              <i v-if="trek.available_slots > 0" class="bi bi-arrow-right"></i>
            </button>
          </div>
        </div>
      </article>
      </div>
    </Transition>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { toast } from 'vue-sonner'
import SearchInput from '../ui/SearchInput.vue'
import EmptyState from '../ui/EmptyState.vue'
import SkeletonBlock from '../ui/SkeletonBlock.vue'
import { withSmoothDelay } from '../../composables/useSmoothLoad'

const treks = ref([])
const loading = ref(true)
const submitting = ref(false)

const filters = ref({
  search: '',
  location: '',
  difficulty: '',
  duration: ''
})

const getHeaders = () => ({
  'Authentication-Token': localStorage.getItem('token'),
  'Content-Type': 'application/json'
})

const fetchTreks = async () => {
  loading.value = true
  await withSmoothDelay(async () => {
    try {
      const queryParams = new URLSearchParams()
      if (filters.value.search) queryParams.append('search', filters.value.search)
      if (filters.value.location) queryParams.append('location', filters.value.location)
      if (filters.value.difficulty) queryParams.append('difficulty', filters.value.difficulty)
      if (filters.value.duration) queryParams.append('duration', filters.value.duration)

      const res = await fetch(`/api/treks?${queryParams.toString()}`, { headers: getHeaders() })
      if (res.ok) treks.value = await res.json()
    } catch (err) {
      console.error('Failed to load available treks.')
    }
  }, 200)
  loading.value = false
}

const bookTrek = async (trekId) => {
  if (!confirm('Are you sure you want to book this trek?')) return
  submitting.value = true

  try {
    const res = await fetch('/api/bookings', {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ trek_id: trekId })
    })
    const data = await res.json().catch(() => ({}))

    if (res.ok) {
      toast.success(data.message || 'Booking confirmed!')
      fetchTreks()
    } else {
      toast.error(data.message || 'Unable to complete booking.')
    }
  } catch (err) {
    toast.error('Server connection failed while booking.')
  } finally {
    submitting.value = false
  }
}

onMounted(fetchTreks)
</script>

<style scoped>
.fl-filter-strip {
  display: grid;
  grid-template-columns: 1.4fr 1.1fr 0.9fr 0.7fr;
  gap: 12px;
  padding: 14px;
}

.fl-trek-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 20px;
}

.fl-trek-card {
  background: var(--fl-surface);
  border: 1px solid var(--fl-border);
  border-radius: 20px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  transition: transform 0.35s var(--fl-ease), box-shadow 0.35s var(--fl-ease);
}

.fl-trek-card:hover {
  transform: translateY(-3px);
  box-shadow: var(--fl-shadow-md);
}

.fl-trek-top {
  padding: 18px 20px;
  color: #ffffff;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  min-height: 108px;
}

.diff-easy { background: linear-gradient(135deg, #1b4d3e 0%, #2a7f62 100%); }
.diff-moderate { background: linear-gradient(135deg, #243347 0%, #3d5a80 100%); }
.diff-hard { background: linear-gradient(135deg, #2d1e2f 0%, #7a3044 100%); }

.fl-trek-pill {
  font-size: 0.74rem;
  font-weight: 600;
  padding: 4px 10px;
  border-radius: 9999px;
  background: rgba(255, 255, 255, 0.18);
  backdrop-filter: blur(8px);
}

.fl-trek-loc {
  font-size: 0.82rem;
  color: rgba(255, 255, 255, 0.86);
  margin-top: 16px;
}

.fl-trek-body {
  padding: 20px;
  display: flex;
  flex-direction: column;
  flex: 1;
}

.fl-trek-title {
  font-size: 1.15rem;
  font-weight: 600;
  margin: 0 0 14px;
}

.fl-trek-dates {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 11px 14px;
  border-radius: 12px;
  background: var(--fl-bg);
  border: 1px solid var(--fl-border);
  margin-bottom: 18px;
}

.fl-trek-dates span {
  display: block;
  font-size: 0.68rem;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--fl-ink-muted);
  font-weight: 600;
}

.fl-trek-dates strong {
  font-size: 0.83rem;
}

.fl-trek-foot {
  margin-top: auto;
  padding-top: 14px;
  border-top: 1px solid var(--fl-border);
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.fl-foot-k {
  display: block;
  font-size: 0.68rem;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--fl-ink-muted);
  font-weight: 600;
}

@media (max-width: 1100px) {
  .fl-trek-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 860px) {
  .fl-filter-strip {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 600px) {
  .fl-filter-strip,
  .fl-trek-grid {
    grid-template-columns: 1fr;
  }
}
</style>
