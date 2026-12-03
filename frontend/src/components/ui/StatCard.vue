<template>
  <article class="fl-stat" :class="{ 'is-accent': dark }">
    <div class="fl-stat-head">
      <span class="fl-stat-label">{{ label }}</span>
      <span v-if="icon" class="fl-stat-icon" :class="`tone-${tone}`">
        <i class="bi" :class="icon"></i>
      </span>
    </div>
    <div class="fl-stat-value fl-num">{{ value }}</div>
    <div v-if="hint" class="fl-stat-hint">{{ hint }}</div>
  </article>
</template>

<script setup>
defineProps({
  label: { type: String, required: true },
  value: { type: [String, Number], default: 0 },
  hint: { type: String, default: '' },
  icon: { type: String, default: '' },
  tone: { type: String, default: 'neutral' },
  dark: { type: Boolean, default: false }
})
</script>

<style scoped>
.fl-stat {
  background: var(--fl-surface);
  border: 1px solid var(--fl-border);
  border-radius: 22px;
  padding: 22px 24px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  transition: transform 0.35s var(--fl-ease), box-shadow 0.35s var(--fl-ease);
}

.fl-stat:hover {
  transform: translateY(-2px);
  box-shadow: var(--fl-shadow-sm);
}

.fl-stat.is-accent {
  background: var(--fl-moss);
  border-color: #dcefc8;
}

.fl-stat-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.fl-stat-label {
  font-size: 0.84rem;
  font-weight: 500;
  color: var(--fl-ink-secondary);
}

.fl-stat.is-accent .fl-stat-label {
  color: var(--fl-pine-deep);
}

.fl-stat-icon {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 0.95rem;
}

.tone-primary { background: var(--fl-sky-soft); color: var(--fl-sky); }
.tone-sage { background: var(--fl-moss); color: var(--fl-pine); }
.tone-amber { background: var(--fl-amber-soft); color: var(--fl-amber); }
.tone-rose { background: var(--fl-rose-soft); color: var(--fl-rose); }
.tone-neutral { background: var(--fl-bg-secondary); color: var(--fl-ink-secondary); }
.fl-stat.is-accent .fl-stat-icon { background: var(--fl-moss-strong); color: var(--fl-pine-deep); }

.fl-stat-value {
  font-size: 2.25rem;
  font-weight: 400;
  line-height: 1.05;
  letter-spacing: -0.03em;
  color: var(--fl-ink);
}

.fl-stat.is-accent .fl-stat-value {
  color: var(--fl-pine-deep);
}

.fl-stat-hint {
  font-size: 0.78rem;
  color: var(--fl-ink-muted);
}

.fl-stat.is-accent .fl-stat-hint {
  color: var(--fl-pine);
}
</style>
