<template>
  <div>
    <Transition name="fl-data-fade" mode="out-in">
      <div v-if="loading" key="loading">
        <SkeletonBlock variant="profile" />
      </div>

      <div v-else key="loaded">
        <!-- Atmospheric Welcome Banner -->
        <section class="fl-user-hero mb-4 fl-soft-enter">
        <img src="/images/alpine-trail.jpg" alt="" class="fl-user-hero-img" />
        <div class="fl-user-hero-scrim"></div>
        <div class="fl-user-hero-inner">
          <div>
            <h2>Welcome back, {{ userData.username }}.</h2>
            <p>Browse open routes and reserve your next spot.</p>
          </div>
          <button @click="$emit('navigate', 'browse')" class="fl-btn fl-btn-white">
            <span>Browse Treks</span>
            <i class="bi bi-arrow-right"></i>
          </button>
        </div>
      </section>

      <!-- Quick KPI Strip -->
      <div class="fl-user-stats mb-4">
        <StatCard
          label="Total Bookings"
          :value="userData.history.length"
          hint="All-time reservations"
          icon="bi-journal-bookmark"
          tone="primary"
        />
        <StatCard
          label="Active Treks"
          :value="activeBookings"
          hint="Upcoming confirmed itineraries"
          icon="bi-compass"
          tone="sage"
        />
        <StatCard
          label="Completed Treks"
          :value="completedBookings"
          hint="Finished expeditions"
          icon="bi-award"
          dark
        />
      </div>

      <!-- Profile Settings + History Shortcut -->
      <div class="row g-4">
        <div class="col-lg-7">
          <section class="fl-panel p-4 h-100">
            <h5 class="fw-semibold mb-1">Profile Settings</h5>
            <p class="small text-muted mb-4">Keep your trekker display identity up to date.</p>

            <form @submit.prevent="updateProfile" class="d-flex flex-column gap-3">
              <div>
                <label class="fl-label">Email Address</label>
                <input type="email" class="form-control" :value="userData.email" disabled />
                <div class="small text-muted mt-1">
                  <i class="bi bi-lock me-1"></i>Email address cannot be modified.
                </div>
              </div>

              <div>
                <label class="fl-label">Display Username</label>
                <input type="text" class="form-control" v-model="profileForm.username" required />
              </div>

              <div>
                <button type="submit" class="fl-btn fl-btn-dark" :disabled="submitting">
                  <span v-if="submitting" class="spinner-border spinner-border-sm"></span>
                  <span>{{ submitting ? 'Saving...' : 'Save Changes' }}</span>
                </button>
              </div>
            </form>
          </section>
        </div>

        <div class="col-lg-5">
          <section class="fl-panel-muted p-4 h-100 d-flex flex-column justify-content-between">
            <div>
              <h5 class="fw-medium mb-2">Booking History</h5>
              <p class="small text-muted mb-4">
                Review past and upcoming treks, cancel open bookings, or export your log as CSV.
              </p>
            </div>
            <button @click="$emit('navigate', 'history')" class="fl-btn fl-btn-secondary w-100">
              <span>View Full History</span>
              <i class="bi bi-arrow-right"></i>
            </button>
          </section>
        </div>
      </div>
      </div>
    </Transition>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { toast } from 'vue-sonner'
import StatCard from '../ui/StatCard.vue'
import SkeletonBlock from '../ui/SkeletonBlock.vue'
import { withSmoothDelay } from '../../composables/useSmoothLoad'

defineEmits(['navigate'])

const userData = ref({ username: '', email: '', history: [] })
const profileForm = ref({ username: '' })
const loading = ref(true)
const submitting = ref(false)

const getHeaders = () => ({
  'Authentication-Token': localStorage.getItem('token'),
  'Content-Type': 'application/json'
})

const loadDashboard = async () => {
  await withSmoothDelay(async () => {
    try {
      const res = await fetch('/api/user/dashboard', { headers: getHeaders() })
      if (res.ok) {
        userData.value = await res.json()
        profileForm.value.username = userData.value.username
      }
    } catch (err) {
      console.error('Failed to load user profile.')
    }
  })
  loading.value = false
}

const activeBookings = computed(
  () =>
    userData.value.history.filter(
      (b) => b.booking_status === 'Booked' && b.trek_status !== 'Completed'
    ).length
)

const completedBookings = computed(
  () =>
    userData.value.history.filter(
      (b) => b.booking_status === 'Completed' || b.trek_status === 'Completed'
    ).length
)

const updateProfile = async () => {
  submitting.value = true

  try {
    const res = await fetch('/api/user/profile', {
      method: 'PUT',
      headers: getHeaders(),
      body: JSON.stringify(profileForm.value)
    })
    const data = await res.json().catch(() => ({}))
    if (res.ok) {
      toast.success(data.message || 'Profile updated')
      userData.value.username = profileForm.value.username
    } else {
      toast.error(data.message || 'Failed to update profile.')
    }
  } catch (err) {
    toast.error('Server connection error.')
  } finally {
    submitting.value = false
  }
}

onMounted(loadDashboard)
</script>

<style scoped>
.fl-user-hero {
  position: relative;
  border-radius: 20px;
  overflow: hidden;
  min-height: 176px;
  display: flex;
  align-items: flex-end;
  background: var(--fl-inverse);
}

.fl-user-hero-img {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.fl-user-hero-scrim {
  position: absolute;
  inset: 0;
  background: linear-gradient(90deg, rgba(16, 18, 25, 0.85) 0%, rgba(16, 18, 25, 0.48) 60%, rgba(16, 18, 25, 0.35) 100%);
}

.fl-user-hero-inner {
  position: relative;
  z-index: 1;
  width: 100%;
  padding: 28px 32px;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
}

.fl-user-kicker {
  display: block;
  font-size: 0.72rem;
  font-weight: 600;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: #6ee7b7;
  margin-bottom: 6px;
}

.fl-user-hero-inner h2 {
  font-size: clamp(1.5rem, 2.5vw, 2rem);
  font-weight: 400;
  color: #ffffff;
  margin: 0 0 6px;
}

.fl-user-hero-inner p {
  margin: 0;
  font-size: 0.92rem;
  color: rgba(252, 251, 248, 0.78);
}

.fl-user-stats {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
}

@media (max-width: 768px) {
  .fl-user-stats {
    grid-template-columns: 1fr;
  }

  .fl-user-hero-inner {
    padding: 22px 20px;
  }
}
</style>
