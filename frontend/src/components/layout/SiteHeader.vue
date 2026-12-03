<template>
  <header class="fl-site-header" :class="{ 'is-solid': scrolled || solid }">
    <div class="fl-container fl-header-inner">
      <BrandMark to="/" :light="!scrolled && !solid" />

      <nav class="fl-header-nav" aria-label="Primary">
        <a href="#elevation" class="fl-header-link">Journey</a>
        <a href="#consoles" class="fl-header-link">Inside</a>
        <a href="#roles" class="fl-header-link">Teams</a>
      </nav>

      <div class="fl-header-actions">
        <template v-if="dashboardPath">
          <router-link
            :to="dashboardPath"
            class="fl-btn fl-btn-sm"
            :class="scrolled || solid ? 'fl-btn-pine' : 'fl-btn-white'"
          >
            <span>Open Console</span>
            <i class="bi bi-arrow-right"></i>
          </router-link>
        </template>
        <template v-else>
          <router-link to="/signin" class="fl-header-link d-none d-sm-inline-flex">
            Sign in
          </router-link>
          <router-link
            to="/register"
            class="fl-btn fl-btn-sm"
            :class="scrolled || solid ? 'fl-btn-pine' : 'fl-btn-white'"
          >
            Get started
          </router-link>
        </template>

        <button
          class="fl-mobile-toggle d-md-none"
          type="button"
          aria-label="Menu"
          @click="mobileOpen = !mobileOpen"
        >
          <i class="bi" :class="mobileOpen ? 'bi-x-lg' : 'bi-list'"></i>
        </button>
      </div>
    </div>

    <div v-if="mobileOpen" class="fl-mobile-menu d-md-none">
      <a href="#elevation" @click="mobileOpen = false">Journey</a>
      <a href="#consoles" @click="mobileOpen = false">Inside</a>
      <a href="#roles" @click="mobileOpen = false">Teams</a>
      <div class="fl-mobile-menu-cta">
        <router-link v-if="dashboardPath" :to="dashboardPath" class="fl-btn fl-btn-pine w-100" @click="mobileOpen = false">
          Open Console
        </router-link>
        <template v-else>
          <router-link to="/signin" class="fl-btn fl-btn-secondary w-100" @click="mobileOpen = false">Sign in</router-link>
          <router-link to="/register" class="fl-btn fl-btn-pine w-100" @click="mobileOpen = false">Get started</router-link>
        </template>
      </div>
    </div>
  </header>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import BrandMark from '../ui/BrandMark.vue'

defineProps({
  solid: { type: Boolean, default: false }
})

const scrolled = ref(false)
const mobileOpen = ref(false)
const userRole = ref('')

const dashboardPath = computed(() => {
  if (!userRole.value) return ''
  if (userRole.value === 'Admin') return '/admin'
  if (userRole.value === 'Staff') return '/staff'
  return '/user'
})

const onScroll = () => {
  scrolled.value = window.scrollY > 40
}

onMounted(() => {
  const token = localStorage.getItem('token')
  const role = localStorage.getItem('role')
  if (token && role) userRole.value = role
  onScroll()
  window.addEventListener('scroll', onScroll, { passive: true })
})

onUnmounted(() => {
  window.removeEventListener('scroll', onScroll)
})
</script>

<style scoped>
.fl-site-header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 1030;
  height: 76px;
  display: flex;
  align-items: center;
  background: transparent;
  border-bottom: 1px solid transparent;
  transition: background-color 0.35s var(--fl-ease), border-color 0.35s var(--fl-ease);
}

.fl-site-header.is-solid {
  background: rgba(249, 249, 249, 0.9);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border-bottom-color: var(--fl-border);
}

.fl-header-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
}

.fl-header-nav {
  display: flex;
  align-items: center;
  gap: 8px;
}

.fl-header-link {
  text-decoration: none;
  font-size: 0.88rem;
  font-weight: 500;
  padding: 8px 14px;
  border-radius: 10px;
  color: rgba(255, 255, 255, 0.86);
  transition: color 0.2s ease, background-color 0.2s ease;
}

.fl-header-link:hover {
  color: #ffffff;
  background: rgba(255, 255, 255, 0.12);
}

.fl-site-header.is-solid .fl-header-link {
  color: var(--fl-ink-secondary);
}

.fl-site-header.is-solid .fl-header-link:hover {
  color: var(--fl-ink);
  background: var(--fl-bg-secondary);
}

.fl-header-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}

.fl-header-actions .fl-btn-pine {
  background: var(--fl-pine, #2b615a);
  color: #ffffff;
}

.fl-header-actions .fl-btn-pine:hover {
  background: var(--fl-pine-hover, #214e48);
  color: #ffffff;
}

.fl-header-actions .fl-btn-white {
  background: #ffffff;
  color: var(--fl-ink, #2a2c30);
}

.fl-mobile-toggle {
  width: 38px;
  height: 38px;
  border-radius: 10px;
  border: 1px solid rgba(255, 255, 255, 0.24);
  background: transparent;
  color: #ffffff;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 1.15rem;
}

.fl-site-header.is-solid .fl-mobile-toggle {
  border-color: var(--fl-border-strong);
  color: var(--fl-ink);
}

.fl-mobile-menu {
  position: absolute;
  top: 76px;
  left: 0;
  right: 0;
  background: var(--fl-bg);
  border-bottom: 1px solid var(--fl-border);
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  box-shadow: var(--fl-shadow-md);
}

.fl-mobile-menu > a {
  text-decoration: none;
  color: var(--fl-ink);
  font-weight: 500;
  padding: 10px 12px;
  border-radius: 10px;
}

.fl-mobile-menu-cta {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-top: 12px;
  padding-top: 14px;
  border-top: 1px solid var(--fl-border);
}

@media (max-width: 767px) {
  .fl-header-nav {
    display: none;
  }
}
</style>
