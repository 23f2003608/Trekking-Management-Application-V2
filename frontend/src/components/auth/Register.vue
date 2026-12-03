<template>
  <div class="fl-split-auth">
    <section class="fl-auth-photo-col">
      <div class="fl-auth-photo-frame">
        <img src="/images/alpine-trail.jpg" alt="" class="fl-auth-photo" />
        <div class="fl-auth-scrim"></div>
        <div class="fl-auth-photo-inner">
          <BrandMark to="/" light />
          <div class="fl-auth-photo-copy">
            <h1>The ridge is waiting.</h1>
            <p>Discover curated trails, claim your spot, and keep every journey in one log.</p>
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
        <router-link to="/signin" class="fl-btn fl-btn-secondary fl-btn-sm">
          Sign in
        </router-link>
      </header>

      <div class="fl-auth-center">
        <div class="fl-auth-box">
          <h2 class="fl-auth-h2">Create trekker account</h2>
          <p class="fl-auth-sub">Staff accounts are provisioned by administrators.</p>

          <form @submit.prevent="handleRegister" class="fl-auth-fields">
            <div>
              <label class="fl-label" for="reg-username">Username</label>
              <input
                id="reg-username"
                type="text"
                class="form-control"
                v-model="form.username"
                required
                placeholder="Display name"
              />
            </div>

            <div>
              <label class="fl-label" for="reg-email">Email</label>
              <input
                id="reg-email"
                type="email"
                class="form-control"
                v-model="form.email"
                required
                placeholder="name@example.com"
                autocomplete="email"
              />
            </div>

            <div>
              <label class="fl-label" for="reg-password">Password</label>
              <input
                id="reg-password"
                type="password"
                class="form-control"
                v-model="form.password"
                required
                minlength="8"
                placeholder="Minimum 8 characters"
                autocomplete="new-password"
              />
            </div>

            <button type="submit" class="fl-btn fl-btn-pine fl-btn-lg w-100 mt-2" :disabled="loading">
              <span v-if="loading" class="spinner-border spinner-border-sm"></span>
              <span>{{ loading ? 'Creating account...' : 'Create account' }}</span>
            </button>
          </form>

          <p class="fl-auth-switch">
            Already have an account?
            <router-link to="/signin">Sign in</router-link>
          </p>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { toast } from 'vue-sonner'
import BrandMark from '../ui/BrandMark.vue'

const router = useRouter()
const loading = ref(false)
const form = ref({ username: '', email: '', password: '' })

const handleRegister = async () => {
  loading.value = true

  try {
    const res = await fetch('/api/register', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(form.value)
    })

    const data = await res.json()

    if (res.ok) {
      toast.success(data.message || 'Account created! You can now sign in.')
      form.value = { username: '', email: '', password: '' }
      router.push('/signin')
    } else {
      toast.error(data.message || 'Registration failed. Email might already be in use.')
    }
  } catch (err) {
    toast.error('Failed to connect to the server.')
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
  background: linear-gradient(180deg, rgba(20, 24, 26, 0.36) 0%, rgba(20, 24, 26, 0.14) 45%, rgba(20, 24, 26, 0.8) 100%);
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
  color: rgba(255, 255, 255, 0.84);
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
  margin: 0 0 26px;
}

.fl-auth-fields {
  display: flex;
  flex-direction: column;
  gap: 16px;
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
