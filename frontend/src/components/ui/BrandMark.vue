<template>
  <router-link :to="to" class="fl-brand" :class="{ 'is-light': light }">
    <span class="fl-brand-icon" aria-hidden="true">
      <svg width="17" height="17" viewBox="0 0 24 24" fill="none">
        <path
          d="M2.5 17.5C6 17.5 7.4 7.8 11 7.8C13.9 7.8 14.5 14 16.8 14C18.5 14 19.4 10.8 21.5 10.8"
          stroke="currentColor"
          stroke-width="2.1"
          stroke-linecap="round"
          stroke-linejoin="round"
        />
      </svg>
    </span>
    <span class="fl-brand-text">
      <span class="fl-brand-title">TrailFlow</span>
      <span v-if="subtitle" class="fl-brand-sub">{{ subtitle }}</span>
    </span>
  </router-link>
</template>

<script setup>
defineProps({
  to: { type: String, default: '/' },
  light: { type: Boolean, default: false },
  subtitle: { type: String, default: '' }
})
</script>

<style scoped>
.fl-brand {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  text-decoration: none;
  color: var(--fl-ink);
}

.fl-brand.is-light {
  color: #ffffff;
}

.fl-brand-icon {
  width: 32px;
  height: 32px;
  border-radius: 9px;
  background: var(--fl-pine, #2b615a);
  color: #ffffff;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: transform 0.35s var(--fl-ease);
}

.fl-brand.is-light .fl-brand-icon {
  background: rgba(255, 255, 255, 0.16);
  border: 1px solid rgba(255, 255, 255, 0.24);
}

.fl-brand:hover .fl-brand-icon {
  transform: scale(1.05);
}

.fl-brand-text {
  display: flex;
  flex-direction: column;
  line-height: 1.1;
}

.fl-brand-title {
  font-weight: 500;
  font-size: 1.02rem;
  letter-spacing: -0.02em;
}

.fl-brand-sub {
  font-size: 0.7rem;
  color: var(--fl-ink-muted);
  margin-top: 2px;
}

.fl-brand.is-light .fl-brand-sub {
  color: rgba(255, 255, 255, 0.65);
}
</style>
