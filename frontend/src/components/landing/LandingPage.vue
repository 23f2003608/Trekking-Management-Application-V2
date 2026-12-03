<template>
  <div class="hl-page">
    <SiteHeader />

    <!-- 1. SCROLL-MORPHING FULL-BLEED PHOTO BILLBOARD (Healthleap Signature) -->
    <section class="hl-hero">
      <div
        ref="trackRef"
        class="hl-billboard-track"
        :style="billboardVars"
      >
        <div class="hl-billboard-stage">
          <div class="hl-billboard">
            <img
              src="/images/hero-ridge.jpg"
              alt="Himalayan alpine ridge at sunrise"
              class="hl-billboard-img"
              :style="{ transform: `scale(${1.06 - heroProgress * 0.06})` }"
            />
            <div class="hl-billboard-shade" aria-hidden="true"></div>

            <div class="hl-billboard-content">
              <h1 class="hl-hero-title">Trails that move ahead.</h1>
              <p class="hl-hero-sub">
                Plan routes, guide groups, and welcome trekkers—all in one calm place.
              </p>
              <div class="hl-hero-actions">
                <router-link :to="primaryCtaPath" class="fl-btn fl-btn-white fl-btn-lg">
                  <span>{{ primaryCtaLabel }}</span>
                </router-link>
                <router-link v-if="!isLoggedIn" to="/signin" class="fl-btn fl-btn-outline-light fl-btn-lg">
                  <span>Sign in</span>
                </router-link>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 2. QUIET GALLERY STATEMENT + SCULPTURAL METRIC CARDS -->
    <section class="hl-section">
      <div class="fl-container">
        <div class="hl-statement">
          <h2>The mountains are wild.<br />Your planning shouldn't be.</h2>
          <p>
            One calm home for every route, every guide, and every trekker on the ridge.
          </p>
        </div>

        <div class="hl-trio-grid">
          <article class="hl-tile tile-moss">
            <div class="hl-tile-num fl-num">3</div>
            <div class="hl-tile-text">Tailored spaces for organizers, guides, and trekkers.</div>
          </article>

          <article class="hl-tile tile-sky">
            <div class="hl-tile-num fl-num">0</div>
            <div class="hl-tile-text">Double bookings. Open spots stay accurate to the minute.</div>
          </article>

          <article class="hl-tile tile-linen">
            <div class="hl-tile-num fl-num">100%</div>
            <div class="hl-tile-text">Every departure, group list, and trail update in one place.</div>
          </article>
        </div>
      </div>
    </section>

    <!-- 3. INTERACTIVE LIVING ALPINE ELEVATION FLOW CANVAS -->
    <section id="elevation" class="hl-section hl-section-tight">
      <div class="fl-container">
        <div class="hl-elevation-shell">
          <div class="hl-elev-head">
            <div>
              <h2>From first plan to final summit.</h2>
              <p>Trace how every trip comes together along the ridge.</p>
            </div>
            <div class="hl-alt-readout fl-num">
              <span class="hl-alt-val">{{ displayAltitude }}m</span>
              <span class="hl-alt-label">{{ activeStage.stage }}</span>
            </div>
          </div>

          <!-- Interactive SVG Ridge Canvas -->
          <div
            class="hl-ridge-wrap"
            @mousemove="onRidgeMove"
            @mouseleave="hoverAlt = null"
          >
            <svg class="hl-ridge-svg" viewBox="0 0 1000 280" fill="none" preserveAspectRatio="none">
              <defs>
                <linearGradient id="ridgeFill" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stop-color="#2b615a" stop-opacity="0.22" />
                  <stop offset="65%" stop-color="#daf3a2" stop-opacity="0.16" />
                  <stop offset="100%" stop-color="#ffffff" stop-opacity="0" />
                </linearGradient>
                <linearGradient id="ridgeStroke" x1="0" y1="0" x2="1" y2="0">
                  <stop offset="0%" stop-color="#887365" />
                  <stop offset="40%" stop-color="#2b615a" />
                  <stop offset="100%" stop-color="#1f79cd" />
                </linearGradient>
              </defs>

              <!-- Subtle horizontal elevation guides -->
              <line x1="0" y1="70" x2="1000" y2="70" stroke="#eaeae6" stroke-dasharray="4 6" />
              <line x1="0" y1="145" x2="1000" y2="145" stroke="#eaeae6" stroke-dasharray="4 6" />
              <line x1="0" y1="220" x2="1000" y2="220" stroke="#eaeae6" stroke-dasharray="4 6" />

              <!-- Distant background ridge silhouette -->
              <path
                d="M0 245 C 140 215, 220 175, 360 155 C 510 132, 620 165, 760 102 C 860 58, 930 85, 1000 68 L 1000 280 L 0 280 Z"
                fill="#efefed"
                opacity="0.65"
              />

              <!-- Active area fill under primary ridge -->
              <path
                d="M0 240 C 120 232, 180 198, 280 182 C 390 164, 460 120, 560 112 C 670 102, 740 58, 860 44 C 920 38, 965 54, 1000 48 L 1000 280 L 0 280 Z"
                fill="url(#ridgeFill)"
              />

              <!-- Primary ridge spline -->
              <path
                d="M0 240 C 120 232, 180 198, 280 182 C 390 164, 460 120, 560 112 C 670 102, 740 58, 860 44 C 920 38, 965 54, 1000 48"
                stroke="url(#ridgeStroke)"
                stroke-width="2.6"
                stroke-linecap="round"
              />

              <!-- Cursor vertical scanline -->
              <line
                v-if="hoverX !== null"
                :x1="hoverX"
                y1="16"
                :x2="hoverX"
                y2="270"
                stroke="#2b615a"
                stroke-opacity="0.28"
                stroke-width="1"
              />

              <!-- Interactive Waypoints -->
              <g
                v-for="(pt, idx) in stages"
                :key="pt.id"
                class="hl-waypoint"
                @click="activeStageIdx = idx"
                @mouseenter="activeStageIdx = idx"
              >
                <circle
                  v-if="activeStageIdx === idx"
                  :cx="pt.x"
                  :cy="pt.y"
                  r="18"
                  fill="#daf3a2"
                  opacity="0.65"
                />
                <circle
                  :cx="pt.x"
                  :cy="pt.y"
                  :r="activeStageIdx === idx ? 7.5 : 5.5"
                  :fill="activeStageIdx === idx ? '#2b615a' : '#ffffff'"
                  stroke="#2b615a"
                  stroke-width="2.4"
                />
              </g>
            </svg>
          </div>

          <!-- Waypoint Selector Row -->
          <div class="hl-stage-bar">
            <button
              v-for="(pt, idx) in stages"
              :key="pt.id"
              type="button"
              class="hl-stage-tab"
              :class="{ 'is-active': activeStageIdx === idx }"
              @click="activeStageIdx = idx"
            >
              <span class="hl-stage-alt fl-num">{{ pt.altitude }}m</span>
              <span class="hl-stage-name">{{ pt.stage }}</span>
              <span class="hl-stage-desc">{{ pt.short }}</span>
            </button>
          </div>
        </div>
      </div>
    </section>

    <!-- 4. INTERACTIVE CONSOLES + FRAMED ALPINE PHOTO -->
    <section id="consoles" class="hl-section">
      <div class="fl-container">
        <div class="hl-consoles-head">
          <h2>One quiet home for everyone on the mountain.</h2>
          <div class="hl-seg-group" role="tablist">
            <button
              v-for="(ws, i) in workspaces"
              :key="ws.key"
              type="button"
              class="hl-seg-btn"
              :class="{ 'is-active': activeWs === i }"
              @click="activeWs = i"
            >
              {{ ws.label }}
            </button>
          </div>
        </div>

        <div class="hl-split">
          <!-- Live Interactive App Preview -->
          <Transition name="flow-fade" mode="out-in">
            <div :key="activeWs" class="hl-preview-card">
              <div class="hl-preview-shell">
                <aside class="hl-mock-side">
                  <div class="hl-mock-brand">
                    <span class="hl-mock-mark"></span>
                    <span>TrailFlow</span>
                  </div>
                  <div
                    v-for="(nav, nIdx) in currentWs.nav"
                    :key="nav"
                    class="hl-mock-nav"
                    :class="{ 'is-on': nIdx === 0 }"
                  >
                    {{ nav }}
                  </div>
                </aside>

                <div class="hl-mock-body">
                  <div class="hl-mock-header">
                    <span>{{ currentWs.title }}</span>
                    <span class="hl-mock-role">{{ currentWs.label }}</span>
                  </div>

                  <div class="hl-mock-metrics">
                    <div
                      v-for="(m, mIdx) in currentWs.metrics"
                      :key="m.k"
                      class="hl-mock-metric"
                      :class="{ 'is-moss': mIdx === 2 }"
                    >
                      <span class="fl-num">{{ m.v }}</span>
                      <small>{{ m.k }}</small>
                    </div>
                  </div>

                  <div class="hl-mock-rows">
                    <div v-for="r in currentWs.rows" :key="r.a" class="hl-mock-row">
                      <div>
                        <strong>{{ r.a }}</strong>
                        <small>{{ r.b }}</small>
                      </div>
                      <span class="hl-mock-pill" :class="`p-${r.tone}`">{{ r.s }}</span>
                    </div>
                  </div>
                </div>
              </div>

              <div class="hl-preview-foot">
                <p>{{ currentWs.caption }}</p>
                <router-link :to="currentWs.to" class="fl-btn fl-btn-pine fl-btn-sm">
                  <span>{{ currentWs.cta }}</span>
                  <i class="bi bi-arrow-right"></i>
                </router-link>
              </div>
            </div>
          </Transition>

          <!-- Framed Editorial Photo with Gentle Scroll Drift -->
          <div class="hl-photo-panel">
            <img
              src="/images/alpine-trail.jpg"
              alt="Misty alpine trail at dawn"
              class="hl-photo-img"
              :style="{ transform: `translateY(${photoShift}px) scale(1.08)` }"
            />
          </div>
        </div>
      </div>
    </section>

    <!-- 5. QUIET ROLE SCOREBOARD (Healthleap Typography Grid) -->
    <section id="roles" class="hl-section hl-section-lined">
      <div class="fl-container">
        <h2 class="hl-score-title">
          Clear plans. Ready guides.<br />Full departures.
        </h2>

        <dl class="hl-score-grid">
          <div class="hl-score-item">
            <dt>For Organizers</dt>
            <dd>Build your season calendar, pair trusted guides, and fill every departure without spreadsheets.</dd>
          </div>
          <div class="hl-score-item">
            <dt>For Guides</dt>
            <dd>Know your group before day one, adjust openings on the trail, and wrap trips with a tap.</dd>
          </div>
          <div class="hl-score-item">
            <dt>For Trekkers</dt>
            <dd>Discover trails by pace, season, or peak—claim your spot in seconds and keep every journey.</dd>
          </div>
        </dl>
      </div>
    </section>

    <!-- 6. SCULPTURAL INSET PINE CTA CANVAS -->
    <section class="hl-cta-section">
      <div class="fl-container">
        <div class="hl-cta-canvas">
          <svg class="hl-cta-contours" viewBox="0 0 1200 320" fill="none" preserveAspectRatio="none" aria-hidden="true">
            <path d="M-40 260 C 200 150, 440 290, 720 160 C 920 70, 1060 150, 1240 80" stroke="rgba(218, 243, 162, 0.18)" stroke-width="1.4" />
            <path d="M-40 300 C 230 200, 480 320, 770 210 C 960 135, 1090 195, 1240 140" stroke="rgba(255, 255, 255, 0.1)" stroke-width="1.2" />
          </svg>
          <div class="hl-cta-copy">
            <h2>Ready for the next summit?</h2>
            <p>Start planning your season, or find the trail calling your name.</p>
          </div>
          <div class="hl-cta-actions">
            <router-link :to="primaryCtaPath" class="hl-cta-primary">
              <span>{{ primaryCtaLabel }}</span>
              <i class="bi bi-arrow-right"></i>
            </router-link>
            <router-link v-if="!isLoggedIn" to="/signin" class="hl-cta-secondary">
              <span>Sign in</span>
            </router-link>
          </div>
        </div>
      </div>
    </section>

    <SiteFooter />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import SiteHeader from '../layout/SiteHeader.vue'
import SiteFooter from '../layout/SiteFooter.vue'

const trackRef = ref(null)
const heroProgress = ref(0)
const photoShift = ref(0)
const activeStageIdx = ref(1)
const activeWs = ref(0)
const hoverX = ref(null)
const hoverAlt = ref(null)
const userRole = ref('')

const isLoggedIn = computed(() => Boolean(userRole.value))

const primaryCtaPath = computed(() => {
  if (userRole.value === 'Admin') return '/admin'
  if (userRole.value === 'Staff') return '/staff'
  if (userRole.value === 'Trekker') return '/user'
  return '/register'
})

const primaryCtaLabel = computed(() =>
  userRole.value ? `Open ${userRole.value} Console` : 'Get started'
)

const billboardVars = computed(() => {
  const p = heroProgress.value
  const radiusP = Math.min(1, p * 1.35)
  const navP = Math.min(1, p * 1.2)
  return {
    '--hero-progress': p.toFixed(4),
    '--hero-radius-progress': radiusP.toFixed(4),
    '--nav-progress': navP.toFixed(4)
  }
})

const stages = [
  { id: 'plan', x: 140, y: 218, altitude: '1,200', stage: 'Plan', short: 'Set the trail, dates, group size, and lead guide.' },
  { id: 'prepare', x: 385, y: 152, altitude: '2,600', stage: 'Prepare', short: 'Guides review their departures and incoming trekkers.' },
  { id: 'book', x: 650, y: 92, altitude: '3,850', stage: 'Book', short: 'Trekkers find their trail and claim a spot in seconds.' },
  { id: 'summit', x: 860, y: 44, altitude: '4,420', stage: 'Summit', short: 'Wrap the journey and save every memory for good.' }
]

const activeStage = computed(() => stages[activeStageIdx.value])
const displayAltitude = computed(() => hoverAlt.value ?? activeStage.value.altitude)

const onRidgeMove = (e) => {
  const rect = e.currentTarget.getBoundingClientRect()
  const ratio = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width))
  hoverX.value = Math.round(ratio * 1000)
  const meters = Math.round(1150 + ratio * 3350)
  hoverAlt.value = meters.toLocaleString()
}

const workspaces = [
  {
    key: 'admin',
    label: 'Organizers',
    title: 'Season Overview',
    nav: ['Overview', 'Treks', 'Guides', 'Members'],
    metrics: [
      { v: '24', k: 'Active Trails' },
      { v: '186', k: 'Trekkers' },
      { v: '412', k: 'Bookings' }
    ],
    rows: [
      { a: 'Kedarkantha Winter Trail', b: 'Uttarakhand · 5 Days', s: 'Open', tone: 'moss' },
      { a: 'Hampta Pass Crossing', b: 'Himachal · 6 Days', s: 'Underway', tone: 'sky' },
      { a: 'Goechala High Ridge', b: 'Sikkim · 10 Days', s: 'Upcoming', tone: 'amber' }
    ],
    caption: 'Shape your season, pair your guides, and watch every departure fill.',
    to: '/signin',
    cta: 'Sign in'
  },
  {
    key: 'staff',
    label: 'Guides',
    title: 'My Departures',
    nav: ['My Departures', 'Kedarkantha', 'Home'],
    metrics: [
      { v: '4', k: 'Departures' },
      { v: '52', k: 'Trekkers' },
      { v: '2', k: 'On Trail' }
    ],
    rows: [
      { a: 'Brahmatal Snow Ridge', b: '16 trekkers · 4 spots open', s: 'Open', tone: 'moss' },
      { a: 'Rupin Pass Traverse', b: '18 trekkers · On the ridge', s: 'Underway', tone: 'sky' },
      { a: 'Dayara Bugyal', b: '18 trekkers · Wrapped', s: 'Completed', tone: 'neutral' }
    ],
    caption: 'See who is joining, adjust openings on the move, and close trips cleanly.',
    to: '/signin',
    cta: 'Sign in'
  },
  {
    key: 'trekker',
    label: 'Trekkers',
    title: 'Explore Trails',
    nav: ['My Profile', 'Explore Trails', 'My Trips'],
    metrics: [
      { v: '3', k: 'Trips' },
      { v: '1', k: 'Upcoming' },
      { v: '2', k: 'Summits' }
    ],
    rows: [
      { a: 'Valley of Flowers', b: 'Easy · 6 Days · 11 spots open', s: 'Open', tone: 'moss' },
      { a: 'Kashmir Great Lakes', b: 'Moderate · 7 Days · 5 spots open', s: 'Open', tone: 'moss' },
      { a: 'Pin Parvati Pass', b: 'Hard · 11 Days · Confirmed', s: 'Booked', tone: 'sky' }
    ],
    caption: 'Find routes that fit your pace, reserve your spot, and keep your trail log.',
    to: '/register',
    cta: 'Join now'
  }
]

const currentWs = computed(() => workspaces[activeWs.value])

let rafId = null
const updateScroll = () => {
  rafId = null
  const y = window.scrollY || 0
  heroProgress.value = Math.max(0, Math.min(1, y / 360))
  photoShift.value = Math.max(-24, Math.min(24, (y - 1600) * 0.03))
}

const onScroll = () => {
  if (!rafId) rafId = requestAnimationFrame(updateScroll)
}

onMounted(() => {
  const token = localStorage.getItem('token')
  const role = localStorage.getItem('role')
  if (token && role) userRole.value = role
  updateScroll()
  window.addEventListener('scroll', onScroll, { passive: true })
})

onUnmounted(() => {
  window.removeEventListener('scroll', onScroll)
  if (rafId) cancelAnimationFrame(rafId)
})
</script>

<style scoped>
.hl-page {
  background: var(--fl-bg);
  color: var(--fl-ink);
}

/* 1. SCROLL-MORPHING BILLBOARD (Healthleap Signature) */
.hl-hero {
  background: var(--fl-bg);
  overflow: visible;
}

.hl-billboard-track {
  --billboard-gutter: max(24px, calc((100vw - 1320px) / 2));
  --billboard-radius: 30px;
  --billboard-top-inset: 92px;
  --billboard-bottom-inset: 36px;
  --billboard-scroll: 360px;
  --billboard-height: max(680px, 100svh);
  height: calc(var(--billboard-height) + var(--billboard-scroll));
  position: relative;
}

.hl-billboard-stage {
  position: sticky;
  top: 0;
  height: var(--billboard-height);
}

.hl-billboard {
  position: absolute;
  inset:
    calc(var(--nav-progress, 0) * var(--billboard-top-inset))
    calc(var(--hero-progress, 0) * var(--billboard-gutter))
    calc(var(--hero-progress, 0) * var(--billboard-bottom-inset));
  border-radius: calc(var(--hero-radius-progress, 0) * var(--billboard-radius));
  overflow: hidden;
  background: #232829;
  isolation: isolate;
  will-change: inset, border-radius;
}

.hl-billboard-img {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: 62% 45%;
  will-change: transform;
}

.hl-billboard-shade {
  position: absolute;
  inset: 0;
  background:
    linear-gradient(180deg, rgba(24, 28, 28, 0.32) 0%, transparent 28%),
    linear-gradient(90deg, rgba(22, 26, 28, 0.68) 0%, rgba(22, 26, 28, 0.36) 44%, rgba(22, 26, 28, 0.08) 76%, transparent 100%);
}

.hl-billboard-content {
  position: relative;
  z-index: 1;
  max-width: 1320px;
  height: 100%;
  margin: 0 auto;
  padding: 110px clamp(28px, 4.5vw, 64px) 64px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: flex-start;
}

.hl-hero-title {
  font-size: clamp(2.9rem, 6vw, 4.75rem);
  font-weight: 400;
  line-height: 1.04;
  letter-spacing: -0.032em;
  color: #ffffff;
  max-width: 720px;
  margin: 0 0 22px;
  text-shadow: 0 2px 18px rgba(0, 0, 0, 0.22);
}

.hl-hero-sub {
  font-size: clamp(1.06rem, 1.55vw, 1.32rem);
  line-height: 1.5;
  color: rgba(255, 255, 255, 0.88);
  max-width: 500px;
  margin: 0 0 34px;
}

.hl-hero-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

/* 2. QUIET GALLERY STATEMENT & TRIO */
.hl-section {
  padding: clamp(72px, 9vw, 128px) 0;
}

.hl-section-tight {
  padding-top: 20px;
}

.hl-statement {
  max-width: 740px;
  margin-bottom: 52px;
}

.hl-statement h2 {
  font-size: clamp(2.1rem, 4vw, 3.35rem);
  line-height: 1.08;
  margin: 0 0 18px;
}

.hl-statement p {
  font-size: clamp(1.02rem, 1.35vw, 1.2rem);
  line-height: 1.6;
  color: var(--fl-ink-secondary);
  margin: 0;
}

.hl-trio-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 20px;
}

.hl-tile {
  border-radius: var(--fl-radius-xl);
  padding: 36px 32px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  min-height: 220px;
  transition: transform 0.4s var(--fl-ease);
}

.hl-tile:hover {
  transform: translateY(-4px);
}

.tile-moss { background: var(--fl-moss); color: var(--fl-pine-deep); }
.tile-sky { background: var(--fl-sky-soft); color: #164473; }
.tile-linen { background: var(--fl-bg-secondary); color: var(--fl-ink); }

.hl-tile-num {
  font-size: clamp(2.75rem, 4.2vw, 3.75rem);
  font-weight: 400;
  line-height: 1;
  letter-spacing: -0.04em;
}

.hl-tile-text {
  font-size: 0.98rem;
  line-height: 1.5;
  max-width: 280px;
  opacity: 0.85;
  margin-top: 28px;
}

/* 3. LIVING ELEVATION CANVAS */
.hl-elevation-shell {
  background: var(--fl-surface);
  border: 1px solid var(--fl-border);
  border-radius: var(--fl-radius-xl);
  padding: clamp(28px, 4vw, 52px);
}

.hl-elev-head {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  justify-content: space-between;
  gap: 20px;
  margin-bottom: 24px;
}

.hl-elev-head h2 {
  font-size: clamp(1.8rem, 3vw, 2.6rem);
  margin: 0 0 8px;
}

.hl-elev-head p {
  margin: 0;
  color: var(--fl-ink-secondary);
  font-size: 0.98rem;
}

.hl-alt-readout {
  display: flex;
  align-items: baseline;
  gap: 12px;
  background: var(--fl-moss);
  color: var(--fl-pine-deep);
  padding: 12px 20px;
  border-radius: 16px;
}

.hl-alt-val {
  font-size: 1.6rem;
  font-weight: 500;
  letter-spacing: -0.03em;
}

.hl-alt-label {
  font-size: 0.86rem;
  color: var(--fl-pine);
}

.hl-ridge-wrap {
  width: 100%;
  height: 240px;
  cursor: crosshair;
  margin: 12px 0 24px;
}

.hl-ridge-svg {
  width: 100%;
  height: 100%;
  display: block;
}

.hl-waypoint {
  cursor: pointer;
}

.hl-waypoint circle {
  transition: all 0.3s var(--fl-ease);
}

.hl-stage-bar {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
}

.hl-stage-tab {
  text-align: left;
  padding: 18px 20px;
  border-radius: 18px;
  border: 1px solid transparent;
  background: var(--fl-bg);
  cursor: pointer;
  display: flex;
  flex-direction: column;
  gap: 6px;
  transition: all 0.28s var(--fl-ease);
}

.hl-stage-tab:hover {
  background: var(--fl-bg-secondary);
}

.hl-stage-tab.is-active {
  background: var(--fl-moss);
  border-color: #d6ecc0;
}

.hl-stage-alt {
  font-size: 0.78rem;
  color: var(--fl-pine);
  font-weight: 500;
}

.hl-stage-name {
  font-size: 1.05rem;
  font-weight: 500;
  color: var(--fl-ink);
}

.hl-stage-desc {
  font-size: 0.84rem;
  line-height: 1.45;
  color: var(--fl-ink-secondary);
}

/* 4. CONSOLES SPLIT + PARALLAX PHOTO */
.hl-consoles-head {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  justify-content: space-between;
  gap: 20px;
  margin-bottom: 36px;
}

.hl-consoles-head h2 {
  font-size: clamp(1.9rem, 3.2vw, 2.8rem);
  margin: 0;
  max-width: 540px;
}

.hl-seg-group {
  display: inline-flex;
  padding: 5px;
  background: var(--fl-bg-secondary);
  border-radius: 14px;
  gap: 4px;
}

.hl-seg-btn {
  border: none;
  background: transparent;
  color: var(--fl-ink-secondary);
  font-size: 0.88rem;
  font-weight: 500;
  padding: 9px 18px;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.25s var(--fl-ease);
}

.hl-seg-btn.is-active {
  background: #ffffff;
  color: var(--fl-ink);
  box-shadow: var(--fl-shadow-xs);
}

.hl-split {
  display: grid;
  grid-template-columns: 1.15fr 0.85fr;
  gap: 24px;
  align-items: stretch;
}

.hl-preview-card {
  background: var(--fl-surface);
  border: 1px solid var(--fl-border);
  border-radius: var(--fl-radius-xl);
  padding: 20px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 18px;
}

.hl-preview-shell {
  display: grid;
  grid-template-columns: 164px 1fr;
  background: var(--fl-bg);
  border: 1px solid var(--fl-border);
  border-radius: 20px;
  overflow: hidden;
  min-height: 330px;
}

.hl-mock-side {
  background: var(--fl-surface);
  border-right: 1px solid var(--fl-border);
  padding: 18px 12px;
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.hl-mock-brand {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 0.86rem;
  font-weight: 500;
  padding: 0 8px 14px;
  border-bottom: 1px solid var(--fl-border);
  margin-bottom: 8px;
}

.hl-mock-mark {
  width: 18px;
  height: 18px;
  border-radius: 6px;
  background: var(--fl-pine);
}

.hl-mock-nav {
  font-size: 0.8rem;
  color: var(--fl-ink-secondary);
  padding: 8px 10px;
  border-radius: 9px;
}

.hl-mock-nav.is-on {
  background: var(--fl-moss);
  color: var(--fl-pine-deep);
  font-weight: 500;
}

.hl-mock-body {
  padding: 18px 20px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.hl-mock-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-bottom: 10px;
  border-bottom: 1px solid var(--fl-border);
  font-size: 0.92rem;
  font-weight: 500;
}

.hl-mock-role {
  font-size: 0.72rem;
  padding: 4px 10px;
  border-radius: 9999px;
  background: var(--fl-bg-secondary);
  color: var(--fl-ink-secondary);
}

.hl-mock-metrics {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
}

.hl-mock-metric {
  background: var(--fl-surface);
  border: 1px solid var(--fl-border);
  border-radius: 14px;
  padding: 12px;
}

.hl-mock-metric.is-moss {
  background: var(--fl-moss);
  border-color: #d8ecc4;
}

.hl-mock-metric span {
  display: block;
  font-size: 1.35rem;
  line-height: 1.1;
}

.hl-mock-metric small {
  font-size: 0.72rem;
  color: var(--fl-ink-secondary);
}

.hl-mock-rows {
  background: var(--fl-surface);
  border: 1px solid var(--fl-border);
  border-radius: 14px;
  overflow: hidden;
}

.hl-mock-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 11px 14px;
  border-bottom: 1px solid var(--fl-border);
}

.hl-mock-row:last-child {
  border-bottom: none;
}

.hl-mock-row strong {
  display: block;
  font-size: 0.84rem;
}

.hl-mock-row small {
  font-size: 0.74rem;
  color: var(--fl-ink-secondary);
}

.hl-mock-pill {
  font-size: 0.7rem;
  font-weight: 500;
  padding: 4px 9px;
  border-radius: 9999px;
}

.p-moss { background: var(--fl-moss); color: var(--fl-pine-deep); }
.p-sky { background: var(--fl-sky-soft); color: var(--fl-sky); }
.p-amber { background: var(--fl-amber-soft); color: var(--fl-amber); }
.p-neutral { background: var(--fl-bg-secondary); color: var(--fl-ink-secondary); }

.hl-preview-foot {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  padding: 4px 6px 2px;
}

.hl-preview-foot p {
  margin: 0;
  font-size: 0.9rem;
  color: var(--fl-ink-secondary);
}

.hl-photo-panel {
  border-radius: var(--fl-radius-xl);
  overflow: hidden;
  min-height: 360px;
  background: var(--fl-bg-secondary);
}

.hl-photo-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
  will-change: transform;
}

/* 5. SCOREBOARD */
.hl-section-lined {
  border-top: 1px solid var(--fl-border);
}

.hl-score-title {
  font-size: clamp(2.1rem, 4vw, 3.4rem);
  line-height: 1.08;
  margin: 0 0 56px;
}

.hl-score-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 36px;
  margin: 0;
}

.hl-score-item {
  border-top: 1px solid var(--fl-border-strong);
  padding-top: 20px;
}

.hl-score-item dt {
  font-size: 0.86rem;
  font-weight: 500;
  color: var(--fl-pine);
  margin-bottom: 10px;
}

.hl-score-item dd {
  margin: 0;
  font-size: 1.08rem;
  line-height: 1.5;
  color: var(--fl-ink);
}

/* 6. INSET PINE CTA */
.hl-cta-section {
  padding: 20px 0 88px;
}

.hl-cta-canvas {
  position: relative;
  overflow: hidden;
  background: linear-gradient(135deg, #1b3b37 0%, #2b615a 100%);
  color: #ffffff;
  border-radius: 30px;
  padding: clamp(48px, 6.5vw, 84px) clamp(28px, 5vw, 68px);
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 28px;
  box-shadow: 0 28px 60px -24px rgba(27, 59, 55, 0.38);
}

.hl-cta-contours {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}

.hl-cta-copy {
  position: relative;
  z-index: 1;
}

.hl-cta-canvas h2 {
  font-size: clamp(1.9rem, 3.5vw, 2.95rem);
  font-weight: 400;
  letter-spacing: -0.028em;
  color: #ffffff;
  margin: 0 0 10px;
}

.hl-cta-copy p {
  margin: 0;
  font-size: 1.02rem;
  color: rgba(255, 255, 255, 0.78);
}

.hl-cta-actions {
  position: relative;
  z-index: 1;
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.hl-cta-primary {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 13px 24px;
  border-radius: 10px;
  background: #daf3a2;
  color: #1b3b37;
  font-size: 0.94rem;
  font-weight: 500;
  text-decoration: none;
  transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), background-color 0.2s ease;
}

.hl-cta-primary:hover {
  background: #cef08a;
  color: #1b3b37;
  transform: translateY(-1px);
}

.hl-cta-secondary {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 13px 24px;
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.12);
  border: 1px solid rgba(255, 255, 255, 0.28);
  color: #ffffff;
  font-size: 0.94rem;
  font-weight: 500;
  text-decoration: none;
  transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), background-color 0.2s ease;
}

.hl-cta-secondary:hover {
  background: rgba(255, 255, 255, 0.2);
  color: #ffffff;
  transform: translateY(-1px);
}

/* RESPONSIVE */
@media (max-width: 1024px) {
  .hl-split {
    grid-template-columns: 1fr;
  }

  .hl-stage-bar {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 768px) {
  .hl-billboard-track {
    --billboard-scroll: 180px;
    --billboard-gutter: 16px;
    --billboard-top-inset: 84px;
    --billboard-bottom-inset: 16px;
  }

  .hl-trio-grid,
  .hl-score-grid,
  .hl-stage-bar {
    grid-template-columns: 1fr;
  }

  .hl-preview-shell {
    grid-template-columns: 1fr;
  }

  .hl-mock-side {
    flex-direction: row;
    flex-wrap: wrap;
    border-right: none;
    border-bottom: 1px solid var(--fl-border);
  }

  .hl-mock-brand {
    width: 100%;
    padding-bottom: 10px;
  }

  .hl-ridge-wrap {
    height: 170px;
  }
}
</style>
