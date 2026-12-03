import { createApp } from 'vue'
import { toast } from 'vue-sonner'
import 'vue-sonner/style.css'
import App from './App.vue'
import router from './router'
import './style.css'

// Automatically ensure JSON negotiation & recover from expired auth tokens on /api/* calls
const nativeFetch = window.fetch.bind(window)
let redirectingOnAuthError = false

window.fetch = async (input, init = {}) => {
  const url = typeof input === 'string' ? input : input?.url || ''
  const isApi = url.includes('/api/')
  const isAuthEndpoint = url.includes('/api/login') || url.includes('/api/register')

  let finalInit = init
  if (isApi) {
    const headers = new Headers(init?.headers || {})
    if (!headers.has('Accept')) {
      headers.set('Accept', 'application/json')
    }
    finalInit = { ...init, headers }
  }

  const response = await nativeFetch(input, finalInit)

  const redirectedToLogin =
    isApi &&
    response.redirected &&
    (response.url.includes('/login') || response.url.includes('/signin'))

  if (
    isApi &&
    !isAuthEndpoint &&
    (response.status === 401 || redirectedToLogin) &&
    localStorage.getItem('token')
  ) {
    localStorage.removeItem('token')
    localStorage.removeItem('role')
    localStorage.removeItem('user_id')
    if (!redirectingOnAuthError) {
      redirectingOnAuthError = true
      toast.info('Your session expired. Please sign in again.')
      router
        .replace('/signin')
        .finally(() => {
          redirectingOnAuthError = false
        })
    }
  }

  return response
}

createApp(App).use(router).mount('#app')
