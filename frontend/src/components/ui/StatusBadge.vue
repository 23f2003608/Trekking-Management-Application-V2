<template>
  <span class="fl-badge" :class="`tone-${resolvedTone}`">
    <span v-if="dot" class="fl-badge-dot"></span>
    <slot>{{ label }}</slot>
  </span>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  label: { type: String, default: '' },
  tone: { type: String, default: '' },
  dot: { type: Boolean, default: true }
})

const resolvedTone = computed(() => {
  if (props.tone) return props.tone
  const val = (props.label || '').toLowerCase()
  if (['open', 'booked', 'active', 'easy', 'trekker'].includes(val)) return 'sage'
  if (['approved', 'started', 'admin'].includes(val)) return 'primary'
  if (['pending', 'moderate', 'staff'].includes(val)) return 'amber'
  if (['closed', 'cancelled', 'suspended', 'hard', 'full'].includes(val)) return 'rose'
  return 'neutral'
})
</script>

<style scoped>
.fl-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 0.76rem;
  font-weight: 500;
  padding: 5px 11px;
  border-radius: 9999px;
  line-height: 1.2;
  white-space: nowrap;
}

.fl-badge-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  flex-shrink: 0;
}

.tone-sage { background: var(--fl-moss); color: var(--fl-pine-deep); }
.tone-sage .fl-badge-dot { background: var(--fl-pine); }

.tone-primary { background: var(--fl-sky-soft); color: var(--fl-sky); }
.tone-primary .fl-badge-dot { background: var(--fl-sky); }

.tone-amber { background: var(--fl-amber-soft); color: var(--fl-amber); }
.tone-amber .fl-badge-dot { background: var(--fl-amber); }

.tone-rose { background: var(--fl-rose-soft); color: var(--fl-rose); }
.tone-rose .fl-badge-dot { background: var(--fl-rose); }

.tone-neutral { background: var(--fl-bg-secondary); color: var(--fl-ink-secondary); }
.tone-neutral .fl-badge-dot { background: var(--fl-ink-muted); }
</style>
