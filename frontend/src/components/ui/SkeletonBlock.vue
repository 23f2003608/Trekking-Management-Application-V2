<template>
  <div class="fl-skel-wrap" aria-busy="true" aria-label="Loading">
    <!-- Stat Cards Skeleton -->
    <div v-if="variant === 'stats'" class="fl-skel-stats" :style="{ '--cols': count }">
      <div v-for="n in count" :key="n" class="fl-skel-card">
        <div class="d-flex justify-content-between align-items-center mb-3">
          <span class="fl-shimmer" style="width: 96px; height: 12px;"></span>
          <span class="fl-shimmer" style="width: 32px; height: 32px; border-radius: 10px;"></span>
        </div>
        <span class="fl-shimmer mb-2" style="width: 68px; height: 32px; border-radius: 8px;"></span>
        <span class="fl-shimmer" style="width: 130px; height: 11px;"></span>
      </div>
    </div>

    <!-- Table Rows Skeleton -->
    <div v-else-if="variant === 'table'" class="fl-skel-table">
      <div v-for="n in rows" :key="n" class="fl-skel-row" :style="{ animationDelay: `${n * 55}ms` }">
        <div class="d-flex align-items-center gap-3 flex-grow-1">
          <span class="fl-shimmer" style="width: 34px; height: 34px; border-radius: 50%; flex-shrink: 0;"></span>
          <div class="d-flex flex-column gap-2" style="width: 42%;">
            <span class="fl-shimmer" style="width: 72%; height: 13px;"></span>
            <span class="fl-shimmer" style="width: 48%; height: 10px;"></span>
          </div>
        </div>
        <span class="fl-shimmer d-none d-md-block" style="width: 110px; height: 12px;"></span>
        <span class="fl-shimmer" style="width: 74px; height: 24px; border-radius: 9999px;"></span>
      </div>
    </div>

    <!-- Trek Grid Skeleton -->
    <div v-else-if="variant === 'treks'" class="fl-skel-treks">
      <div v-for="n in count" :key="n" class="fl-skel-trek-card">
        <div class="fl-shimmer" style="width: 100%; height: 108px; border-radius: 0;"></div>
        <div class="p-4 d-flex flex-column gap-3">
          <span class="fl-shimmer" style="width: 70%; height: 18px;"></span>
          <span class="fl-shimmer" style="width: 100%; height: 52px; border-radius: 12px;"></span>
          <div class="d-flex justify-content-between align-items-center pt-2">
            <span class="fl-shimmer" style="width: 78px; height: 16px;"></span>
            <span class="fl-shimmer" style="width: 90px; height: 34px; border-radius: 10px;"></span>
          </div>
        </div>
      </div>
    </div>

    <!-- Profile / Overview Skeleton -->
    <div v-else class="d-flex flex-column gap-4">
      <div class="fl-shimmer" style="width: 100%; height: 170px; border-radius: 20px;"></div>
      <div class="fl-skel-stats" style="--cols: 3;">
        <div v-for="n in 3" :key="n" class="fl-skel-card">
          <span class="fl-shimmer mb-3" style="width: 90px; height: 12px;"></span>
          <span class="fl-shimmer mb-2" style="width: 58px; height: 30px;"></span>
          <span class="fl-shimmer" style="width: 120px; height: 11px;"></span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  variant: { type: String, default: 'table' },
  count: { type: Number, default: 4 },
  rows: { type: Number, default: 5 }
})
</script>

<style scoped>
.fl-shimmer {
  display: block;
  border-radius: 8px;
  background: linear-gradient(90deg, #efefec 0%, #f7f7f4 45%, #efefec 90%);
  background-size: 220% 100%;
  animation: flShimmer 1.6s ease-in-out infinite;
}

@keyframes flShimmer {
  0% { background-position: 100% 0; }
  100% { background-position: -100% 0; }
}

.fl-skel-stats {
  display: grid;
  grid-template-columns: repeat(var(--cols, 4), minmax(0, 1fr));
  gap: 16px;
}

.fl-skel-card {
  background: var(--fl-surface);
  border: 1px solid var(--fl-border);
  border-radius: 22px;
  padding: 22px 24px;
}

.fl-skel-table {
  display: flex;
  flex-direction: column;
}

.fl-skel-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  padding: 18px 22px;
  border-bottom: 1px solid var(--fl-border);
}

.fl-skel-row:last-child {
  border-bottom: none;
}

.fl-skel-treks {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 20px;
}

.fl-skel-trek-card {
  background: var(--fl-surface);
  border: 1px solid var(--fl-border);
  border-radius: 20px;
  overflow: hidden;
}

@media (max-width: 1100px) {
  .fl-skel-stats {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .fl-skel-treks {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 600px) {
  .fl-skel-stats,
  .fl-skel-treks {
    grid-template-columns: 1fr;
  }
}
</style>
