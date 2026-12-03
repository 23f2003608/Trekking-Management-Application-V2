<template>
  <section class="fl-table-card">
    <div v-if="title || $slots.toolbar || count !== null" class="fl-table-head">
      <div class="fl-table-head-left">
        <h3 v-if="title" class="fl-table-title">{{ title }}</h3>
        <Transition name="fl-data-fade" mode="out-in">
          <span v-if="!loading && count !== null" :key="count" class="fl-table-count fl-num">
            {{ count }}
          </span>
        </Transition>
      </div>
      <div v-if="$slots.toolbar" class="fl-table-toolbar">
        <slot name="toolbar" />
      </div>
    </div>

    <Transition name="fl-data-fade" mode="out-in">
      <div v-if="loading" key="loading">
        <SkeletonBlock variant="table" :rows="skeletonRows" />
      </div>

      <div v-else-if="empty" key="empty">
        <EmptyState :icon="emptyIcon" :title="emptyTitle" :description="emptyDescription">
          <slot name="empty-action" />
        </EmptyState>
      </div>

      <div
        v-else
        key="content"
        class="table-responsive fl-table-reveal"
        :style="maxHeight ? { maxHeight, overflowY: 'auto' } : null"
      >
        <slot />
      </div>
    </Transition>
  </section>
</template>

<script setup>
import EmptyState from './EmptyState.vue'
import SkeletonBlock from './SkeletonBlock.vue'

defineProps({
  title: { type: String, default: '' },
  count: { type: [Number, String], default: null },
  loading: { type: Boolean, default: false },
  skeletonRows: { type: Number, default: 4 },
  empty: { type: Boolean, default: false },
  emptyIcon: { type: String, default: 'bi-inbox' },
  emptyTitle: { type: String, default: 'No records yet' },
  emptyDescription: { type: String, default: '' },
  maxHeight: { type: String, default: '' }
})
</script>

<style scoped>
.fl-table-card {
  background: var(--fl-surface);
  border: 1px solid var(--fl-border);
  border-radius: 20px;
  overflow: hidden;
  box-shadow: var(--fl-shadow-xs);
}

.fl-table-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  padding: 18px 22px;
  border-bottom: 1px solid var(--fl-border);
}

.fl-table-head-left {
  display: flex;
  align-items: center;
  gap: 10px;
}

.fl-table-title {
  font-size: 1.04rem;
  font-weight: 500;
  margin: 0;
}

.fl-table-count {
  font-size: 0.76rem;
  font-weight: 500;
  padding: 3px 10px;
  border-radius: 9999px;
  background: var(--fl-bg-secondary);
  color: var(--fl-ink-secondary);
}

.fl-table-toolbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
}

.fl-table-reveal :deep(tbody tr) {
  animation: flRowFade 0.45s var(--fl-ease) both;
}

.fl-table-reveal :deep(tbody tr:nth-child(1)) { animation-delay: 0.03s; }
.fl-table-reveal :deep(tbody tr:nth-child(2)) { animation-delay: 0.07s; }
.fl-table-reveal :deep(tbody tr:nth-child(3)) { animation-delay: 0.11s; }
.fl-table-reveal :deep(tbody tr:nth-child(4)) { animation-delay: 0.15s; }
.fl-table-reveal :deep(tbody tr:nth-child(5)) { animation-delay: 0.19s; }
.fl-table-reveal :deep(tbody tr:nth-child(n+6)) { animation-delay: 0.22s; }

@keyframes flRowFade {
  from {
    opacity: 0;
    transform: translateY(6px);
  }
  to {
    opacity: 1;
    transform: none;
  }
}
</style>
