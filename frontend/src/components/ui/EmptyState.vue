<template>
  <div class="fl-empty">
    <div class="fl-empty-stage">
      <span class="fl-empty-ring ring-outer" aria-hidden="true"></span>
      <span class="fl-empty-ring ring-inner" aria-hidden="true"></span>
      <div class="fl-empty-orb">
        <i class="bi" :class="icon"></i>
      </div>
    </div>
    <h5 class="fl-empty-title">{{ title }}</h5>
    <p v-if="description" class="fl-empty-desc">{{ description }}</p>
    <div v-if="$slots.default" class="mt-3">
      <slot />
    </div>
  </div>
</template>

<script setup>
defineProps({
  icon: { type: String, default: 'bi-inbox' },
  title: { type: String, required: true },
  description: { type: String, default: '' }
})
</script>

<style scoped>
.fl-empty {
  text-align: center;
  padding: 64px 24px;
  animation: flEmptyReveal 0.55s var(--fl-ease) both;
}

.fl-empty-stage {
  position: relative;
  width: 84px;
  height: 84px;
  margin: 0 auto 18px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.fl-empty-ring {
  position: absolute;
  border-radius: 50%;
  border: 1px solid rgba(43, 97, 90, 0.14);
}

.ring-inner {
  width: 66px;
  height: 66px;
  animation: flEmptyPulse 3.6s ease-in-out infinite;
}

.ring-outer {
  width: 84px;
  height: 84px;
  border-color: rgba(43, 97, 90, 0.08);
  animation: flEmptyPulse 3.6s ease-in-out 0.6s infinite;
}

.fl-empty-orb {
  position: relative;
  z-index: 1;
  width: 50px;
  height: 50px;
  border-radius: 16px;
  background: var(--fl-moss, #effbe3);
  color: var(--fl-pine, #2b615a);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 1.25rem;
  animation: flEmptyFloat 4s ease-in-out infinite;
}

.fl-empty-title {
  font-size: 1.05rem;
  font-weight: 500;
  margin: 0 0 6px;
  color: var(--fl-ink);
}

.fl-empty-desc {
  font-size: 0.88rem;
  color: var(--fl-ink-secondary);
  max-width: 360px;
  margin: 0 auto;
  line-height: 1.5;
}

@keyframes flEmptyReveal {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: none;
  }
}

@keyframes flEmptyFloat {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-4px); }
}

@keyframes flEmptyPulse {
  0%, 100% {
    transform: scale(0.96);
    opacity: 0.55;
  }
  50% {
    transform: scale(1.06);
    opacity: 1;
  }
}
</style>
