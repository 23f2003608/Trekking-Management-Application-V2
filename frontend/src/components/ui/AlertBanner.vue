<template>
  <div class="fl-banner" :class="`tone-${tone}`" role="alert">
    <i class="bi fl-banner-ico" :class="iconClass"></i>
    <div class="fl-banner-body">
      <slot>{{ message }}</slot>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  tone: { type: String, default: 'info' },
  message: { type: String, default: '' }
})

const iconClass = computed(() => {
  if (props.tone === 'success') return 'bi-check-circle-fill'
  if (props.tone === 'danger') return 'bi-exclamation-circle-fill'
  return 'bi-info-circle-fill'
})
</script>

<style scoped>
.fl-banner {
  display: flex;
  align-items: flex-start;
  gap: 11px;
  padding: 13px 16px;
  border-radius: 14px;
  font-size: 0.88rem;
  line-height: 1.45;
  border: 1px solid transparent;
}

.fl-banner-ico {
  margin-top: 2px;
  flex-shrink: 0;
}

.tone-info {
  background: var(--fl-primary-soft);
  color: #2446b3;
  border-color: rgba(59, 103, 246, 0.16);
}

.tone-success {
  background: var(--fl-sage-soft);
  color: #165e45;
  border-color: rgba(29, 122, 90, 0.18);
}

.tone-danger {
  background: var(--fl-rose-soft);
  color: #a32a39;
  border-color: rgba(199, 60, 77, 0.18);
}
</style>
