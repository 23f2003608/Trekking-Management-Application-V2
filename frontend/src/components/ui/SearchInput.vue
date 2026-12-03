<template>
  <div class="fl-search">
    <i class="bi fl-search-ico" :class="icon"></i>
    <input
      :type="type"
      class="fl-search-field"
      :value="modelValue"
      :placeholder="placeholder"
      @input="$emit('update:modelValue', $event.target.value)"
    />
    <button
      v-if="modelValue"
      type="button"
      class="fl-search-clear"
      aria-label="Clear"
      @click="$emit('update:modelValue', '')"
    >
      <i class="bi bi-x"></i>
    </button>
  </div>
</template>

<script setup>
defineProps({
  modelValue: { type: [String, Number], default: '' },
  placeholder: { type: String, default: 'Search...' },
  icon: { type: String, default: 'bi-search' },
  type: { type: String, default: 'text' }
})

defineEmits(['update:modelValue'])
</script>

<style scoped>
.fl-search {
  position: relative;
  display: flex;
  align-items: center;
  width: 100%;
}

.fl-search-ico {
  position: absolute;
  left: 13px;
  color: var(--fl-ink-muted);
  font-size: 0.88rem;
  pointer-events: none;
}

.fl-search-field {
  width: 100%;
  background: var(--fl-bg-secondary);
  border: 1px solid transparent;
  border-radius: 10px;
  padding: 9px 32px 9px 36px;
  font-size: 0.88rem;
  color: var(--fl-ink);
  transition: background-color 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
}

.fl-search-field:focus {
  background: #ffffff;
  border-color: var(--fl-pine);
  box-shadow: 0 0 0 3px rgba(43, 97, 90, 0.12);
  outline: none;
}

.fl-search-clear {
  position: absolute;
  right: 7px;
  width: 24px;
  height: 24px;
  border-radius: 50%;
  border: none;
  background: transparent;
  color: var(--fl-ink-muted);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
}

.fl-search-clear:hover {
  background: var(--fl-border);
  color: var(--fl-ink);
}
</style>
