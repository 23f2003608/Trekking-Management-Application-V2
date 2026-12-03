<template>
  <div class="fl-app-shell" :class="{ 'has-agent-open': agentOpen }">
    <div v-if="sidebarOpen" class="fl-drawer-backdrop" @click="sidebarOpen = false"></div>

    <!-- Persistent Gallery Sidebar -->
    <aside class="fl-sidebar" :class="{ 'is-open': sidebarOpen }">
      <div class="fl-sidebar-top">
        <BrandMark to="/" :subtitle="portalName" />
        <button
          type="button"
          class="fl-sidebar-close d-lg-none"
          aria-label="Close navigation"
          @click="sidebarOpen = false"
        >
          <i class="bi bi-x-lg"></i>
        </button>
      </div>

      <nav class="fl-sidebar-scroll" aria-label="Workspace navigation">
        <div class="fl-nav-group">
          <button
            v-for="item in navItems"
            :key="item.key"
            type="button"
            class="fl-side-item"
            :class="{ 'is-active': activeKey === item.key }"
            @click="selectItem(item.key)"
          >
            <i class="bi fl-side-ico" :class="item.icon"></i>
            <span class="fl-side-label">{{ item.label }}</span>
            <span v-if="item.badge !== undefined && item.badge !== null" class="fl-side-badge fl-num">
              {{ item.badge }}
            </span>
          </button>
        </div>
      </nav>

      <div class="fl-sidebar-footer">
        <div class="fl-user-row">
          <span class="fl-avatar">{{ roleInitials }}</span>
          <div class="fl-user-meta">
            <div class="fl-user-role">{{ roleLabel }}</div>
            <div class="fl-user-sub">{{ portalName }}</div>
          </div>
        </div>
        <button type="button" class="fl-signout-btn" @click="logout">
          <i class="bi bi-box-arrow-right"></i>
          <span>Sign out</span>
        </button>
      </div>
    </aside>

    <!-- Main Column: Integrated Sticky Header + Canvas -->
    <div class="fl-workspace-col">
      <header class="fl-topbar">
        <div class="fl-topbar-left">
          <button
            type="button"
            class="fl-menu-btn d-lg-none"
            aria-label="Open navigation"
            @click="sidebarOpen = true"
          >
            <i class="bi bi-list"></i>
          </button>

          <div class="fl-topbar-title-row">
            <span class="fl-crumb-root d-none d-sm-inline">{{ portalName }}</span>
            <span class="fl-crumb-sep d-none d-sm-inline">/</span>
            <h1 class="fl-topbar-heading">{{ pageTitle }}</h1>
          </div>
        </div>

        <div class="fl-topbar-right">
          <slot name="header-actions" />

          <Transition name="fl-data-fade">
            <button
              v-if="!agentOpen"
              type="button"
              class="fl-ai-trigger"
              :aria-expanded="agentOpen"
              title="Open TrailFlow AI (Ctrl+K)"
              @click="toggleAgent"
            >
              <i class="bi bi-stars"></i>
              <span>TrailFlow AI</span>
              <kbd class="fl-ai-kbd d-none d-md-inline">⌘K</kbd>
            </button>
          </Transition>

          <StatusBadge :label="roleLabel" class="d-none d-sm-inline-flex" />
        </div>
      </header>

      <main class="fl-workspace-main">
        <div class="fl-workspace-inner">
          <slot />
        </div>
      </main>
    </div>

    <!-- Dockable TrailFlow AI Assistant Drawer -->
    <AgentPanel
      :open="agentOpen"
      :role-label="roleLabel"
      @close="agentOpen = false"
      @mutated="handleAgentMutated"
    />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import BrandMark from '../ui/BrandMark.vue'
import StatusBadge from '../ui/StatusBadge.vue'
import AgentPanel from '../agent/AgentPanel.vue'

const props = defineProps({
  portalName: { type: String, required: true },
  roleLabel: { type: String, required: true },
  navItems: { type: Array, required: true },
  activeKey: { type: String, required: true },
  pageTitle: { type: String, required: true }
})

const emit = defineEmits(['select', 'agent-mutated'])

const router = useRouter()
const sidebarOpen = ref(false)
const agentOpen = ref(false)

const roleInitials = computed(() => (props.roleLabel || 'U').slice(0, 2).toUpperCase())

const selectItem = (key) => {
  emit('select', key)
  sidebarOpen.value = false
}

const toggleAgent = () => {
  agentOpen.value = !agentOpen.value
  sidebarOpen.value = false
}

const handleAgentMutated = (actions) => {
  emit('agent-mutated', actions)
}

const logout = () => {
  localStorage.clear()
  router.push('/signin')
}

const onKeydown = (e) => {
  if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
    e.preventDefault()
    agentOpen.value = !agentOpen.value
  }
}

onMounted(() => {
  window.addEventListener('keydown', onKeydown)
})

onUnmounted(() => {
  window.removeEventListener('keydown', onKeydown)
})
</script>

<style scoped>
.fl-app-shell {
  --fl-agent-w: 410px;
  display: flex;
  min-height: 100vh;
  background: var(--fl-bg);
}

.fl-sidebar {
  position: fixed;
  top: 0;
  left: 0;
  bottom: 0;
  width: var(--fl-sidebar-w);
  background: var(--fl-surface);
  border-right: 1px solid var(--fl-border);
  display: flex;
  flex-direction: column;
  z-index: 1040;
  transition: transform 0.35s var(--fl-ease);
}

.fl-sidebar-top {
  height: var(--fl-header-h);
  padding: 0 20px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid var(--fl-border);
  flex-shrink: 0;
}

.fl-sidebar-close {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  border: none;
  background: transparent;
  color: var(--fl-ink-secondary);
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.fl-sidebar-scroll {
  flex: 1;
  overflow-y: auto;
  padding: 18px 14px;
}

.fl-nav-group {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.fl-side-divider {
  height: 1px;
  background: var(--fl-border);
  margin: 16px 10px;
}

.fl-side-item {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 11px;
  padding: 10px 13px;
  border-radius: 10px;
  border: none;
  background: transparent;
  color: var(--fl-ink-secondary);
  font-size: 0.89rem;
  font-weight: 500;
  text-align: left;
  text-decoration: none;
  cursor: pointer;
  transition: background-color 0.2s ease, color 0.2s ease;
}

.fl-side-item:hover {
  background: var(--fl-bg);
  color: var(--fl-ink);
}

.fl-side-item.is-active {
  background: var(--fl-moss, #effbe3);
  color: var(--fl-pine-deep, #1b3b37);
}

.fl-side-item.is-active .fl-side-ico {
  color: var(--fl-pine, #2b615a);
}

.fl-side-ai {
  color: var(--fl-pine-deep, #1b3b37);
}

.fl-side-ai .fl-side-ico {
  color: var(--fl-pine, #2b615a);
}

.fl-side-ai.is-open-ai {
  background: var(--fl-pine, #2b615a);
  color: #ffffff;
}

.fl-side-ai.is-open-ai .fl-side-ico {
  color: var(--fl-moss-strong, #daf3a2);
}

.fl-ai-live-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--fl-pine, #2b615a);
  box-shadow: 0 0 0 3px rgba(43, 97, 90, 0.16);
}

.fl-side-ai.is-open-ai .fl-ai-live-dot {
  background: var(--fl-moss-strong, #daf3a2);
  box-shadow: 0 0 0 3px rgba(218, 243, 162, 0.28);
}

.fl-side-ico {
  font-size: 1rem;
  width: 18px;
  text-align: center;
  flex-shrink: 0;
}

.fl-side-label {
  flex: 1;
}

.fl-side-badge {
  font-size: 0.72rem;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 9999px;
  background: var(--fl-bg-secondary);
  color: var(--fl-ink-secondary);
}

.fl-sidebar-footer {
  padding: 14px;
  border-top: 1px solid var(--fl-border);
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.fl-user-row {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 10px;
  border-radius: 12px;
  background: var(--fl-bg);
}

.fl-user-role {
  font-size: 0.85rem;
  font-weight: 500;
  color: var(--fl-ink);
  line-height: 1.2;
}

.fl-user-sub {
  font-size: 0.74rem;
  color: var(--fl-ink-muted);
}

.fl-signout-btn {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 9px 12px;
  border-radius: 10px;
  border: 1px solid var(--fl-border);
  background: transparent;
  color: var(--fl-ink-secondary);
  font-size: 0.84rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
}

.fl-signout-btn:hover {
  background: var(--fl-rose-soft);
  border-color: transparent;
  color: var(--fl-rose);
}

.fl-workspace-col {
  flex: 1;
  min-width: 0;
  margin-left: var(--fl-sidebar-w);
  margin-right: 0;
  display: flex;
  flex-direction: column;
  transition: margin-right 0.35s var(--fl-ease);
}

@media (min-width: 1200px) {
  .fl-app-shell.has-agent-open .fl-workspace-col {
    margin-right: var(--fl-agent-w);
  }
}

.fl-topbar {
  position: sticky;
  top: 0;
  z-index: 1020;
  height: var(--fl-header-h);
  padding: 0 32px;
  background: rgba(249, 249, 249, 0.9);
  backdrop-filter: blur(14px);
  -webkit-backdrop-filter: blur(14px);
  border-bottom: 1px solid var(--fl-border);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.fl-topbar-left {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
}

.fl-menu-btn {
  width: 36px;
  height: 36px;
  border-radius: 10px;
  border: 1px solid var(--fl-border-strong);
  background: var(--fl-surface);
  color: var(--fl-ink);
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.fl-topbar-title-row {
  display: flex;
  align-items: baseline;
  gap: 10px;
}

.fl-crumb-root {
  font-size: 0.92rem;
  color: var(--fl-ink-muted);
}

.fl-crumb-sep {
  color: var(--fl-border-strong);
}

.fl-topbar-heading {
  font-size: 1.05rem;
  font-weight: 500;
  margin: 0;
  color: var(--fl-ink);
}

.fl-topbar-right {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-shrink: 0;
}

/* Header AI Trigger Pill */
.fl-ai-trigger {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 7px 13px;
  border-radius: 10px;
  border: 1px solid #d7ecc1;
  background: var(--fl-moss, #effbe3);
  color: var(--fl-pine-deep, #1b3b37);
  font-size: 0.83rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.25s var(--fl-ease);
}

.fl-ai-trigger i {
  color: var(--fl-pine, #2b615a);
}

.fl-ai-trigger:hover {
  background: #e1f6cb;
  transform: translateY(-1px);
}

.fl-ai-trigger.is-active {
  background: var(--fl-pine, #2b615a);
  border-color: var(--fl-pine, #2b615a);
  color: #ffffff;
}

.fl-ai-trigger.is-active i {
  color: var(--fl-moss-strong, #daf3a2);
}

.fl-ai-kbd {
  font-family: var(--fl-font);
  font-size: 0.68rem;
  padding: 1px 5px;
  border-radius: 5px;
  background: rgba(27, 59, 55, 0.08);
  color: var(--fl-pine-deep, #1b3b37);
}

.fl-ai-trigger.is-active .fl-ai-kbd {
  background: rgba(255, 255, 255, 0.16);
  color: #ffffff;
}

.fl-workspace-main {
  flex: 1;
  padding: 28px 32px 48px;
}

.fl-workspace-inner {
  max-width: 1300px;
  margin: 0 auto;
}

.fl-drawer-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(27, 59, 55, 0.35);
  backdrop-filter: blur(3px);
  z-index: 1035;
}

@media (max-width: 991px) {
  .fl-sidebar {
    transform: translateX(-100%);
  }

  .fl-sidebar.is-open {
    transform: translateX(0);
    box-shadow: var(--fl-shadow-lg);
  }

  .fl-workspace-col {
    margin-left: 0;
  }

  .fl-topbar {
    padding: 0 18px;
  }

  .fl-workspace-main {
    padding: 20px 18px 40px;
  }
}
</style>
