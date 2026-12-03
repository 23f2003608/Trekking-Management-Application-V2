<template>
  <div class="fl-split-auth">
    <section class="fl-auth-photo-col">
      <div class="fl-auth-photo-frame">
        <img src="/images/hero-ridge.jpg" alt="" class="fl-auth-photo" />
        <div class="fl-auth-scrim"></div>
        <div class="fl-auth-photo-inner">
          <BrandMark to="/" light />
          <div class="fl-auth-photo-copy">
            <h1>Trails that move ahead.</h1>
            <p>Everything your guides and trekkers need, in one calm place.</p>
          </div>
        </div>
      </div>
    </section>

    <section class="fl-auth-form-col">
      <header class="fl-auth-top">
        <router-link to="/" class="fl-back-link">
          <i class="bi bi-arrow-left"></i>
          <span>Home</span>
        </router-link>
        <router-link to="/register" class="fl-btn fl-btn-secondary fl-btn-sm">
          Create account
        </router-link>
      </header>

      <div class="fl-auth-center">
        <div class="fl-auth-box">
          <h2 class="fl-auth-h2">Sign in</h2>
          <p class="fl-auth-sub">Enter your email and password to continue.</p>

          <form @submit.prevent="handleLogin" class="fl-auth-fields">
            <div>
              <label class="fl-label" for="login-email">Email</label>
              <input
                id="login-email"
                type="email"
                class="form-control"
                v-model="form.email"
                required
                placeholder="name@example.com"
                autocomplete="email"
              />
            </div>

            <div>
              <label class="fl-label" for="login-password">Password</label>
              <input
                id="login-password"
                type="password"
                class="form-control"
                v-model="form.password"
                required
                placeholder="Password"
                autocomplete="current-password"
              />
            </div>

            <button type="submit" class="fl-btn fl-btn-pine fl-btn-lg w-100 mt-2" :disabled="loading">
              <span v-if="loading" class="spinner-border spinner-border-sm"></span>
              <span>{{ loading ? 'Signing in...' : 'Sign in' }}</span>
            </button>
          </form>

          <p class="fl-auth-switch">
            New trekker?
            <router-link to="/register">Create account</router-link>
          </p>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { toast } from 'vue-sonner'
import BrandMark from '../ui/BrandMark.vue'

const router = useRouter()
const route = useRoute()
const loading = ref(false)
const form = ref({ email: '', password: '' })

onMounted(() => {
  if (route.query.expired === '1') {
    toast.info('Your session expired. Please sign in again.')
    router.replace('/signin')
  }
})

const handleLogin = async () => {
  loading.value = true

  try {
    const res = await fetch('/api/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: form.value.email, password: form.value.password })
    })

    const data = await res.json()

    if (res.ok && data.token) {
      const roles = data.user.roles || []
      let assignedRole = 'Trekker'

      if (roles.includes('Admin')) assignedRole = 'Admin'
      else if (roles.includes('Staff')) assignedRole = 'Staff'

      localStorage.setItem('token', data.token)
      localStorage.setItem('role', assignedRole)
      localStorage.setItem('user_id', data.user.id)

      toast.success(`Welcome back, ${data.user.username || 'there'}`)

      if (assignedRole === 'Admin') router.push('/admin')
      else if (assignedRole === 'Staff') router.push('/staff')
      else router.push('/user')
    } else {
      toast.error(data.message || 'Invalid email or password.')
    }
  } catch (err) {
    toast.error('Failed to connect to the backend server.')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.fl-split-auth {
  min-height: 100vh;
  display: grid;
  grid-template-columns: 1.08fr 0.92fr;
  background: var(--fl-bg);
}

.fl-auth-photo-col {
  padding: 16px 0 16px 16px;
  min-height: 100vh;
  display: flex;
}

.fl-auth-photo-frame {
  position: relative;
  flex: 1;
  border-radius: 26px;
  overflow: hidden;
  background: #202627;
}

.fl-auth-photo {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  animation: flAuthPhotoSettle 0.9s var(--fl-ease) both;
}

@keyframes flAuthPhotoSettle {
  from { transform: scale(1.06); }
  to { transform: scale(1); }
}

.fl-auth-scrim {
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, rgba(20, 24, 26, 0.36) 0%, rgba(20, 24, 26, 0.14) 45%, rgba(20, 24, 26, 0.78) 100%);
}

.fl-auth-photo-inner {
  position: relative;
  z-index: 1;
  height: 100%;
  padding: 32px 40px 44px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.fl-auth-photo-copy h1 {
  font-size: clamp(2.2rem, 3.4vw, 3.2rem);
  color: #ffffff;
  line-height: 1.08;
  margin: 0 0 12px;
}

.fl-auth-photo-copy p {
  color: rgba(255, 255, 255, 0.82);
  font-size: 1rem;
  margin: 0;
  max-width: 380px;
}

.fl-auth-form-col {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

.fl-auth-top {
  padding: 24px 36px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.fl-back-link {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  text-decoration: none;
  font-size: 0.88rem;
  font-weight: 500;
  color: var(--fl-ink-secondary);
}

.fl-back-link:hover {
  color: var(--fl-ink);
}

.fl-auth-center {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 32px 36px 56px;
}

.fl-auth-box {
  width: 100%;
  max-width: 380px;
  animation: flSoftEnter 0.55s var(--fl-ease) 0.08s both;
}

.fl-auth-h2 {
  font-size: 2rem;
  margin: 0 0 8px;
}

.fl-auth-sub {
  color: var(--fl-ink-secondary);
  font-size: 0.92rem;
  margin: 0 0 28px;
}

.fl-auth-fields {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.fl-auth-switch {
  margin: 24px 0 0;
  text-align: center;
  font-size: 0.88rem;
  color: var(--fl-ink-secondary);
}

.fl-auth-switch a {
  color: var(--fl-pine);
  font-weight: 500;
  text-decoration: none;
  margin-left: 4px;
}

@media (max-width: 960px) {
  .fl-split-auth {
    grid-template-columns: 1fr;
  }

  .fl-auth-photo-col {
    padding: 12px 12px 0;
    min-height: 240px;
  }

  .fl-auth-photo-inner {
    padding: 22px 24px 28px;
    gap: 24px;
  }

  .fl-auth-form-col {
    min-height: auto;
  }

  .fl-auth-top {
    padding: 18px 20px;
  }

  .fl-auth-center {
    padding: 24px 20px 44px;
  }
}
</style>
