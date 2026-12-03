<template>
  <footer class="fl-footer">
    <div class="fl-container fl-footer-inner">
      <div class="fl-footer-left">
        <BrandMark to="/" />
        <span class="fl-footer-copy">&copy; {{ new Date().getFullYear() }} TrailFlow</span>
      </div>

      <nav class="fl-footer-links" aria-label="Footer">
        <a href="#elevation">Journey</a>
        <a href="#consoles">Inside</a>
        <a href="#roles">Teams</a>
        <router-link to="/signin">Sign in</router-link>
        <router-link to="/register">Register</router-link>
      </nav>
    </div>
  </footer>
</template>

<script setup>
import BrandMark from '../ui/BrandMark.vue'
</script>

<style scoped>
.fl-footer {
  background: var(--fl-bg);
  border-top: 1px solid var(--fl-border);
  padding: 36px 0;
}

.fl-footer-inner {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
}

.fl-footer-left {
  display: flex;
  align-items: center;
  gap: 20px;
}

.fl-footer-copy {
  font-size: 0.84rem;
  color: var(--fl-ink-muted);
}

.fl-footer-links {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 22px;
}

.fl-footer-links a {
  text-decoration: none;
  font-size: 0.86rem;
  color: var(--fl-ink-secondary);
  transition: color 0.2s ease;
}

.fl-footer-links a:hover {
  color: var(--fl-ink);
}
</style>
