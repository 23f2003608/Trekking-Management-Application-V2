<template>
  <div class="fl-agent-root">
    <!-- Backdrop on smaller viewports where the panel overlays content -->
    <Transition name="fl-agent-fade">
      <div
        v-if="open"
        class="fl-agent-backdrop"
        @click="$emit('close')"
      ></div>
    </Transition>

    <aside
      class="fl-agent-drawer"
      :class="{ 'is-open': open }"
      aria-label="TrailFlow AI Assistant"
      :aria-hidden="!open"
    >
      <!-- Panel Header -->
      <header class="fl-agent-header">
        <div class="fl-agent-brand">
          <span class="fl-agent-orb">
            <i class="bi bi-stars"></i>
          </span>
          <div class="fl-agent-title-wrap">
            <h2 class="fl-agent-title">TrailFlow AI</h2>
          </div>
        </div>

        <div class="fl-agent-header-btns">
          <button
            v-if="messages.length > 0"
            type="button"
            class="fl-agent-icon-btn"
            title="Clear conversation"
            aria-label="Clear conversation"
            @click="clearChat"
          >
            <i class="bi bi-arrow-counterclockwise"></i>
          </button>
          <button
            type="button"
            class="fl-agent-icon-btn"
            title="Close AI panel (Esc)"
            aria-label="Close AI panel"
            @click="$emit('close')"
          >
            <i class="bi bi-x-lg"></i>
          </button>
        </div>
      </header>

      <!-- API Key Configuration Notice -->
      <div v-if="statusLoaded && !configured" class="fl-agent-config-banner">
        <i class="bi bi-key-fill mt-1"></i>
        <div class="fl-agent-config-body">
          <div class="fl-agent-config-title">DeepSeek API key not set</div>
          <p class="fl-agent-config-text">
            Add <code>DEEPSEEK_API_KEY</code> in <code>backend/.env</code> and click recheck—no restart required.
          </p>
        </div>
        <button
          type="button"
          class="fl-btn fl-btn-secondary fl-btn-sm"
          :disabled="checkingStatus"
          @click="fetchStatus"
        >
          {{ checkingStatus ? '...' : 'Recheck' }}
        </button>
      </div>

      <!-- Scrollable Messages Body -->
      <div ref="scrollArea" class="fl-agent-body">
        <!-- Empty Welcome View -->
        <div v-if="messages.length === 0" class="fl-agent-welcome">
          <div class="fl-welcome-orb">
            <i class="bi bi-stars"></i>
          </div>
          <h3 class="fl-welcome-heading">
            How can I help with your {{ roleContextNoun }}?
          </h3>
          <p class="fl-welcome-copy">{{ roleWelcomeCopy }}</p>

          <div class="fl-suggestions">
            <div class="fl-suggestions-label">Suggestions</div>
            <button
              v-for="(prompt, idx) in suggestions"
              :key="idx"
              type="button"
              class="fl-suggestion-chip"
              :disabled="sending"
              @click="sendQuickPrompt(prompt)"
            >
              <span>{{ prompt }}</span>
              <i class="bi bi-arrow-up-right"></i>
            </button>
          </div>
        </div>

        <!-- Conversation Messages -->
        <div v-else class="fl-msg-list">
          <div
            v-for="(msg, idx) in messages"
            :key="idx"
            class="fl-msg-row"
            :class="`is-${msg.role}`"
          >
            <div v-if="msg.role === 'user'" class="fl-bubble fl-bubble-user">
              {{ msg.content }}
            </div>

            <div v-else-if="msg.role === 'error'" class="fl-bubble fl-bubble-error">
              <i class="bi bi-exclamation-triangle-fill mt-1"></i>
              <div>{{ msg.content }}</div>
            </div>

            <div v-else class="fl-assistant-wrap">
              <div
                class="fl-bubble fl-bubble-assistant fl-md"
                v-html="renderMarkdown(msg.content)"
              ></div>

              <!-- Transparent API Activity Chips -->
              <div v-if="msg.actions && msg.actions.length > 0" class="fl-actions-bar">
                <span
                  v-for="(act, aIdx) in msg.actions"
                  :key="aIdx"
                  class="fl-action-pill"
                  :class="act.ok ? (act.mutated ? 'is-mutated' : 'is-ok') : 'is-err'"
                  :title="`${act.method} ${act.endpoint} (${act.status_code})`"
                >
                  <span class="fl-action-dot"></span>
                  <span class="fl-action-method">{{ act.method }}</span>
                  <span class="fl-action-path">{{ act.endpoint || act.tool }}</span>
                  <span class="fl-action-code fl-num">{{ act.status_code }}</span>
                </span>
              </div>

              <div v-if="msg.mutated" class="fl-refresh-note">
                <i class="bi bi-arrow-repeat"></i>
                <span>Dashboard synced with latest database changes</span>
              </div>
            </div>
          </div>

          <!-- Thinking State -->
          <div v-if="sending" class="fl-msg-row is-assistant">
            <div class="fl-bubble fl-bubble-assistant fl-thinking">
              <span class="fl-typing-dots" aria-hidden="true">
                <span></span>
                <span></span>
                <span></span>
              </span>
              <span>Querying TrailFlow APIs...</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Composer Footer -->
      <footer class="fl-agent-footer">
        <form class="fl-composer" @submit.prevent="sendMessage">
          <textarea
            ref="inputRef"
            v-model="draft"
            rows="1"
            class="fl-composer-input"
            :placeholder="inputPlaceholder"
            :disabled="sending"
            @input="autoResize"
            @keydown.enter.exact.prevent="sendMessage"
          ></textarea>
          <button
            type="submit"
            class="fl-send-btn"
            :disabled="sending || !draft.trim()"
            aria-label="Send message"
          >
            <span v-if="sending" class="spinner-border spinner-border-sm"></span>
            <i v-else class="bi bi-arrow-up"></i>
          </button>
        </form>
        <div class="fl-footer-meta">
          <i class="bi bi-shield-check"></i>
          <span>{{ rbacFooterText }}</span>
        </div>
      </footer>
    </aside>
  </div>
</template>

<script setup>
import { ref, computed, watch, nextTick, onMounted, onUnmounted } from 'vue'

const props = defineProps({
  open: { type: Boolean, default: false },
  roleLabel: { type: String, default: '' }
})

const emit = defineEmits(['close', 'mutated'])

const messages = ref([])
const draft = ref('')
const sending = ref(false)
const statusLoaded = ref(false)
const checkingStatus = ref(false)
const configured = ref(true)
const modelName = ref('deepseek-chat')
const backendRole = ref('')
const suggestions = ref([])

const scrollArea = ref(null)
const inputRef = ref(null)

const activeRole = computed(() => backendRole.value || props.roleLabel || localStorage.getItem('role') || 'User')

const roleContextNoun = computed(() => {
  if (activeRole.value === 'Admin') return 'operations'
  if (activeRole.value === 'Staff') return 'assigned routes'
  return 'trail journey'
})

const roleWelcomeCopy = computed(() => {
  if (activeRole.value === 'Admin') {
    return 'Read live metrics, treks, staff, users, and bookings—or create, update, and manage records through the backend APIs with standard admin safeguards.'
  }
  if (activeRole.value === 'Staff') {
    return 'Inspect your assigned treks, check registered participant rosters, and update slot capacity or trek statuses directly.'
  }
  return 'Check your bookings, track ongoing treks, explore open mountain routes, book or cancel reservations, and inspect everything on your dashboard.'
})

const inputPlaceholder = computed(() => {
  if (activeRole.value === 'Admin') return 'Ask about treks, bookings, staff, users, or request an update...'
  if (activeRole.value === 'Staff') return 'Ask about your assigned treks, participants, or status updates...'
  return 'Ask about your bookings, ongoing treks, or open routes...'
})

const rbacFooterText = computed(() => {
  if (activeRole.value === 'Admin') return 'Admin API client · Backend restrictions enforced'
  if (activeRole.value === 'Staff') return 'Staff API client · Scoped to assigned routes'
  return 'Trekker API client · Scoped to your dashboard'
})

const fallbackSuggestions = computed(() => {
  if (activeRole.value === 'Admin') {
    return [
      'Give me a full overview of treks, staff, users, and bookings',
      'Show all ongoing and open treks with slot availability',
      'List all staff members and their assigned routes'
    ]
  }
  if (activeRole.value === 'Staff') {
    return [
      'Show all my assigned treks and participant counts',
      'Which of my assigned treks are currently ongoing?',
      'List participants for my active routes'
    ]
  }
  return [
    'Show my bookings and ongoing treks',
    'What open treks can I join right now?',
    'Summarize everything on my dashboard'
  ]
})

const getHeaders = () => ({
  'Authentication-Token': localStorage.getItem('token') || '',
  'Content-Type': 'application/json'
})

const scrollToBottom = async () => {
  await nextTick()
  if (scrollArea.value) {
    scrollArea.value.scrollTop = scrollArea.value.scrollHeight
  }
}

const autoResize = () => {
  const el = inputRef.value
  if (!el) return
  el.style.height = 'auto'
  el.style.height = `${Math.min(el.scrollHeight, 120)}px`
}

const fetchStatus = async () => {
  const token = localStorage.getItem('token')
  if (!token) return
  checkingStatus.value = true
  try {
    const res = await fetch('/api/agent/status', { headers: getHeaders() })
    if (res.ok) {
      const data = await res.json()
      configured.value = Boolean(data.configured)
      modelName.value = data.model || 'deepseek-chat'
      backendRole.value = data.role || ''
      suggestions.value = Array.isArray(data.suggestions) && data.suggestions.length
        ? data.suggestions
        : fallbackSuggestions.value
    } else {
      suggestions.value = fallbackSuggestions.value
    }
  } catch (err) {
    suggestions.value = fallbackSuggestions.value
  } finally {
    statusLoaded.value = true
    checkingStatus.value = false
  }
}

const clearChat = () => {
  messages.value = []
}

const sendQuickPrompt = (prompt) => {
  draft.value = prompt
  sendMessage()
}

const sendMessage = async () => {
  const text = draft.value.trim()
  if (!text || sending.value) return

  messages.value.push({ role: 'user', content: text })
  draft.value = ''
  if (inputRef.value) {
    inputRef.value.style.height = 'auto'
  }
  sending.value = true
  await scrollToBottom()

  // Build clean history for the backend (user + assistant turns only)
  const historyPayload = messages.value
    .filter((m) => m.role === 'user' || m.role === 'assistant')
    .map((m) => ({ role: m.role, content: m.content }))

  try {
    const res = await fetch('/api/agent/chat', {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ messages: historyPayload })
    })
    const data = await res.json().catch(() => ({}))

    if (res.ok) {
      configured.value = true
      if (data.model) modelName.value = data.model
      if (data.role) backendRole.value = data.role

      messages.value.push({
        role: 'assistant',
        content: data.reply || 'Done.',
        actions: Array.isArray(data.actions) ? data.actions : [],
        mutated: Boolean(data.mutated)
      })

      if (data.mutated) {
        emit('mutated', data.actions || [])
      }
    } else {
      if (res.status === 503 || data.code === 'AGENT_NOT_CONFIGURED') {
        configured.value = false
      }
      messages.value.push({
        role: 'error',
        content: data.message || `Request failed (${res.status}).`
      })
    }
  } catch (err) {
    messages.value.push({
      role: 'error',
      content: 'Unable to reach the TrailFlow backend server.'
    })
  } finally {
    sending.value = false
    await scrollToBottom()
  }
}

// Lightweight XSS-safe Markdown renderer (headings, bold, italic, code, lists, tables)
const escapeHtml = (str) =>
  String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;')

const renderInline = (line) => {
  let out = escapeHtml(line)
  out = out.replace(/`([^`]+)`/g, '<code>$1</code>')
  out = out.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
  out = out.replace(/__([^_]+)__/g, '<strong>$1</strong>')
  out = out.replace(/(^|[^*])\*([^*]+)\*(?!\*)/g, '$1<em>$2</em>')
  return out
}

const renderMarkdown = (src) => {
  if (!src) return ''
  const text = String(src).replace(/\r\n/g, '\n')
  const codeBlocks = []

  // Extract fenced code blocks first
  const withPlaceholders = text.replace(/```([a-zA-Z0-9_-]*)\n([\s\S]*?)```/g, (_, _lang, code) => {
    const idx = codeBlocks.length
    codeBlocks.push(`<pre class="fl-md-pre"><code>${escapeHtml(code.replace(/\n$/, ''))}</code></pre>`)
    return `\n@@CODEBLOCK_${idx}@@\n`
  })

  const lines = withPlaceholders.split('\n')
  const html = []
  let i = 0

  const isTableRow = (line) => line.trim().startsWith('|') && line.trim().endsWith('|') && line.includes('|')
  const isTableSep = (line) => /^\|?[\s:-]+\|[\s|:-]+\|?$/.test(line.trim())

  while (i < lines.length) {
    const line = lines[i]
    const trimmed = line.trim()

    if (!trimmed) {
      i += 1
      continue
    }

    const cbMatch = trimmed.match(/^@@CODEBLOCK_(\d+)@@$/)
    if (cbMatch) {
      html.push(codeBlocks[Number(cbMatch[1])])
      i += 1
      continue
    }

    // Markdown table
    if (isTableRow(trimmed) && i + 1 < lines.length && isTableSep(lines[i + 1])) {
      const parseCells = (row) =>
        row
          .trim()
          .replace(/^\|/, '')
          .replace(/\|$/, '')
          .split('|')
          .map((c) => renderInline(c.trim()))

      const headers = parseCells(trimmed)
      i += 2
      const bodyRows = []
      while (i < lines.length && isTableRow(lines[i])) {
        bodyRows.push(parseCells(lines[i]))
        i += 1
      }

      const thead = `<thead><tr>${headers.map((h) => `<th>${h}</th>`).join('')}</tr></thead>`
      const tbody = `<tbody>${bodyRows
        .map((r) => `<tr>${r.map((c) => `<td>${c}</td>`).join('')}</tr>`)
        .join('')}</tbody>`
      html.push(`<div class="fl-md-table-wrap"><table class="fl-md-table">${thead}${tbody}</table></div>`)
      continue
    }

    // Headings
    const hMatch = trimmed.match(/^(#{1,4})\s+(.+)$/)
    if (hMatch) {
      const level = Math.min(hMatch[1].length + 2, 6)
      html.push(`<h${level} class="fl-md-h">${renderInline(hMatch[2])}</h${level}>`)
      i += 1
      continue
    }

    // Unordered list
    if (/^[-*+]\s+/.test(trimmed)) {
      const items = []
      while (i < lines.length && /^[-*+]\s+/.test(lines[i].trim())) {
        items.push(`<li>${renderInline(lines[i].trim().replace(/^[-*+]\s+/, ''))}</li>`)
        i += 1
      }
      html.push(`<ul class="fl-md-list">${items.join('')}</ul>`)
      continue
    }

    // Ordered list
    if (/^\d+\.\s+/.test(trimmed)) {
      const items = []
      while (i < lines.length && /^\d+\.\s+/.test(lines[i].trim())) {
        items.push(`<li>${renderInline(lines[i].trim().replace(/^\d+\.\s+/, ''))}</li>`)
        i += 1
      }
      html.push(`<ol class="fl-md-list">${items.join('')}</ol>`)
      continue
    }

    // Paragraph (collect consecutive plain lines)
    const para = []
    while (
      i < lines.length &&
      lines[i].trim() &&
      !/^(#{1,4})\s+/.test(lines[i].trim()) &&
      !/^[-*+]\s+/.test(lines[i].trim()) &&
      !/^\d+\.\s+/.test(lines[i].trim()) &&
      !/^@@CODEBLOCK_\d+@@$/.test(lines[i].trim()) &&
      !(isTableRow(lines[i]) && i + 1 < lines.length && isTableSep(lines[i + 1]))
    ) {
      para.push(renderInline(lines[i].trim()))
      i += 1
    }
    html.push(`<p class="fl-md-p">${para.join('<br />')}</p>`)
  }

  return html.join('')
}

const onKeydown = (e) => {
  if (e.key === 'Escape' && props.open) {
    emit('close')
  }
}

watch(
  () => props.open,
  async (isOpen) => {
    if (isOpen) {
      if (!statusLoaded.value || !configured.value) {
        await fetchStatus()
      }
      await nextTick()
      inputRef.value?.focus()
    }
  }
)

onMounted(() => {
  suggestions.value = fallbackSuggestions.value
  window.addEventListener('keydown', onKeydown)
})

onUnmounted(() => {
  window.removeEventListener('keydown', onKeydown)
})
</script>

<style scoped>
.fl-agent-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(19, 21, 27, 0.36);
  backdrop-filter: blur(3px);
  z-index: 1042;
}

@media (min-width: 1200px) {
  .fl-agent-backdrop {
    display: none;
  }
}

.fl-agent-drawer {
  position: fixed;
  top: 0;
  right: 0;
  bottom: 0;
  width: var(--fl-agent-w, 420px);
  max-width: 100vw;
  background: var(--fl-bg);
  border-left: 1px solid var(--fl-border);
  box-shadow: -16px 0 48px -20px rgba(19, 21, 27, 0.18);
  z-index: 1045;
  display: flex;
  flex-direction: column;
  transform: translateX(100%);
  transition: transform 0.35s var(--fl-ease);
}

.fl-agent-drawer.is-open {
  transform: translateX(0);
}

/* Header */
.fl-agent-header {
  height: var(--fl-header-h);
  padding: 0 18px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  background: var(--fl-surface);
  border-bottom: 1px solid var(--fl-border);
  flex-shrink: 0;
}

.fl-agent-brand {
  display: flex;
  align-items: center;
  gap: 11px;
  min-width: 0;
}

.fl-agent-orb {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  background: var(--fl-pine, #2b615a);
  color: #ffffff;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 0.95rem;
  flex-shrink: 0;
}

.fl-agent-title-wrap {
  min-width: 0;
}

.fl-agent-title-row {
  display: flex;
  align-items: center;
  gap: 7px;
}

.fl-agent-title {
  margin: 0;
  font-size: 0.98rem;
  font-weight: 500;
  line-height: 1.15;
}

.fl-agent-model-tag {
  font-size: 0.68rem;
  font-weight: 500;
  padding: 2px 8px;
  border-radius: 9999px;
  background: var(--fl-moss, #effbe3);
  color: var(--fl-pine-deep, #1b3b37);
}

.fl-agent-sub {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 0.72rem;
  color: var(--fl-ink-muted);
  margin-top: 2px;
}

.fl-agent-sep {
  opacity: 0.5;
}

.text-ready {
  color: var(--fl-pine, #2b615a);
  font-weight: 500;
}

.text-pending {
  color: var(--fl-amber, #9f6315);
  font-weight: 500;
}

.fl-agent-header-btns {
  display: flex;
  align-items: center;
  gap: 4px;
}

.fl-agent-icon-btn {
  width: 32px;
  height: 32px;
  border-radius: 9px;
  border: 1px solid transparent;
  background: transparent;
  color: var(--fl-ink-secondary);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: background-color 0.2s ease, color 0.2s ease;
}

.fl-agent-icon-btn:hover {
  background: var(--fl-bg-secondary);
  color: var(--fl-ink);
}

/* Config Banner */
.fl-agent-config-banner {
  margin: 12px 16px 0;
  padding: 12px 14px;
  border-radius: 13px;
  background: var(--fl-amber-soft);
  border: 1px solid rgba(185, 112, 20, 0.2);
  color: var(--fl-amber);
  display: flex;
  align-items: flex-start;
  gap: 10px;
  font-size: 0.8rem;
}

.fl-agent-config-body {
  flex: 1;
  min-width: 0;
}

.fl-agent-config-title {
  font-weight: 600;
  margin-bottom: 2px;
}

.fl-agent-config-text {
  margin: 0;
  color: var(--fl-ink-secondary);
  line-height: 1.45;
}

.fl-agent-config-text code {
  font-size: 0.75rem;
  background: rgba(30, 32, 41, 0.06);
  padding: 1px 5px;
  border-radius: 5px;
  color: var(--fl-ink);
}

/* Scrollable Body */
.fl-agent-body {
  flex: 1;
  overflow-y: auto;
  padding: 20px 16px;
}

/* Empty Welcome State */
.fl-agent-welcome {
  padding: 16px 6px;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
}

.fl-welcome-orb {
  width: 44px;
  height: 44px;
  border-radius: 14px;
  background: var(--fl-moss, #effbe3);
  color: var(--fl-pine, #2b615a);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 1.2rem;
  margin-bottom: 16px;
}

.fl-welcome-heading {
  font-size: 1.32rem;
  font-weight: 400;
  line-height: 1.25;
  margin: 0 0 8px;
}

.fl-welcome-copy {
  font-size: 0.86rem;
  color: var(--fl-ink-secondary);
  line-height: 1.55;
  margin: 0 0 22px;
}

.fl-suggestions {
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.fl-suggestions-label {
  font-size: 0.78rem;
  font-weight: 500;
  color: var(--fl-ink-muted);
  margin-bottom: 2px;
}

.fl-suggestion-chip {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  padding: 11px 14px;
  border-radius: 12px;
  border: 1px solid var(--fl-border);
  background: var(--fl-surface);
  color: var(--fl-ink);
  font-size: 0.84rem;
  text-align: left;
  cursor: pointer;
  transition: border-color 0.2s ease, background-color 0.2s ease, transform 0.2s var(--fl-ease);
}

.fl-suggestion-chip:hover:not(:disabled) {
  border-color: var(--fl-border-strong);
  background: var(--fl-bg-secondary);
  transform: translateY(-1px);
}

.fl-suggestion-chip i {
  font-size: 0.78rem;
  color: var(--fl-ink-muted);
  flex-shrink: 0;
}

/* Message Thread */
.fl-msg-list {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.fl-msg-row {
  display: flex;
  flex-direction: column;
  animation: flSoftEnter 0.4s var(--fl-ease) both;
}

.fl-msg-row.is-user {
  align-items: flex-end;
}

.fl-msg-row.is-assistant,
.fl-msg-row.is-error {
  align-items: flex-start;
}

.fl-assistant-wrap {
  max-width: 100%;
  width: 100%;
}

.fl-bubble {
  border-radius: 16px;
  padding: 11px 14px;
  font-size: 0.87rem;
  line-height: 1.55;
  word-break: break-word;
}

.fl-bubble-user {
  max-width: 86%;
  background: var(--fl-pine, #2b615a);
  color: #ffffff;
  border-bottom-right-radius: 5px;
  white-space: pre-wrap;
}

.fl-bubble-assistant {
  background: var(--fl-surface);
  color: var(--fl-ink);
  border: 1px solid var(--fl-border);
  border-bottom-left-radius: 5px;
  box-shadow: var(--fl-shadow-xs);
}

.fl-bubble-error {
  width: 100%;
  display: flex;
  align-items: flex-start;
  gap: 9px;
  background: var(--fl-rose-soft);
  color: var(--fl-rose);
  border: 1px solid rgba(199, 60, 77, 0.2);
}

/* Markdown Styling inside Assistant Bubble */
.fl-md :deep(.fl-md-p) {
  margin: 0 0 8px;
}

.fl-md :deep(.fl-md-p:last-child) {
  margin-bottom: 0;
}

.fl-md :deep(.fl-md-h) {
  font-family: var(--fl-font);
  font-size: 0.94rem;
  font-weight: 500;
  margin: 10px 0 6px;
}

.fl-md :deep(.fl-md-h:first-child) {
  margin-top: 0;
}

.fl-md :deep(.fl-md-list) {
  margin: 4px 0 8px;
  padding-left: 18px;
}

.fl-md :deep(.fl-md-list:last-child) {
  margin-bottom: 0;
}

.fl-md :deep(.fl-md-list li) {
  margin-bottom: 4px;
}

.fl-md :deep(code) {
  font-size: 0.79rem;
  background: var(--fl-bg-secondary);
  padding: 1px 5px;
  border-radius: 5px;
  color: var(--fl-ink);
}

.fl-md :deep(.fl-md-pre) {
  background: var(--fl-pine-deep, #1b3b37);
  color: #f9f9f9;
  padding: 10px 12px;
  border-radius: 10px;
  overflow-x: auto;
  margin: 8px 0;
  font-size: 0.78rem;
}

.fl-md :deep(.fl-md-pre code) {
  background: transparent;
  color: inherit;
  padding: 0;
}

.fl-md :deep(.fl-md-table-wrap) {
  width: 100%;
  overflow-x: auto;
  margin: 8px 0;
  border: 1px solid var(--fl-border);
  border-radius: 10px;
}

.fl-md :deep(.fl-md-table) {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.78rem;
}

.fl-md :deep(.fl-md-table th),
.fl-md :deep(.fl-md-table td) {
  padding: 6px 9px;
  border-bottom: 1px solid var(--fl-border);
  text-align: left;
  white-space: nowrap;
}

.fl-md :deep(.fl-md-table th) {
  background: var(--fl-bg);
  font-weight: 600;
  color: var(--fl-ink-secondary);
}

.fl-md :deep(.fl-md-table tr:last-child td) {
  border-bottom: none;
}

/* API Audit Chips */
.fl-actions-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  margin-top: 7px;
}

.fl-action-pill {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 3px 8px;
  border-radius: 9999px;
  font-size: 0.68rem;
  background: var(--fl-bg-secondary);
  border: 1px solid var(--fl-border);
  color: var(--fl-ink-secondary);
  max-width: 100%;
}

.fl-action-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  flex-shrink: 0;
}

.fl-action-pill.is-ok .fl-action-dot { background: var(--fl-pine, #2b615a); }
.fl-action-pill.is-mutated { background: var(--fl-moss, #effbe3); border-color: #d6ecc0; color: var(--fl-pine-deep, #1b3b37); }
.fl-action-pill.is-mutated .fl-action-dot { background: var(--fl-pine, #2b615a); }
.fl-action-pill.is-err { background: var(--fl-rose-soft, #fcecee); border-color: rgba(184, 59, 74, 0.22); color: var(--fl-rose, #b83b4a); }
.fl-action-pill.is-err .fl-action-dot { background: var(--fl-rose, #b83b4a); }

.fl-action-method {
  font-weight: 600;
}

.fl-action-path {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.fl-action-code {
  opacity: 0.72;
}

.fl-refresh-note {
  margin-top: 6px;
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 0.72rem;
  font-weight: 500;
  color: var(--fl-pine, #2b615a);
}

/* Thinking indicator */
.fl-thinking {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  color: var(--fl-ink-muted);
  font-size: 0.83rem;
}

.fl-typing-dots {
  display: inline-flex;
  gap: 4px;
}

.fl-typing-dots span {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--fl-pine, #2b615a);
  opacity: 0.35;
  animation: flDotPulse 1.2s infinite ease-in-out;
}

.fl-typing-dots span:nth-child(2) { animation-delay: 0.2s; }
.fl-typing-dots span:nth-child(3) { animation-delay: 0.4s; }

@keyframes flDotPulse {
  0%, 80%, 100% { opacity: 0.3; transform: scale(0.85); }
  40% { opacity: 1; transform: scale(1.1); }
}

/* Composer Footer */
.fl-agent-footer {
  padding: 12px 16px 14px;
  background: var(--fl-surface);
  border-top: 1px solid var(--fl-border);
  flex-shrink: 0;
}

.fl-composer {
  display: flex;
  align-items: flex-end;
  gap: 8px;
  padding: 8px 8px 8px 13px;
  border-radius: 14px;
  background: var(--fl-bg);
  border: 1px solid var(--fl-border-strong);
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

.fl-composer:focus-within {
  border-color: var(--fl-pine, #2b615a);
  box-shadow: 0 0 0 3px rgba(43, 97, 90, 0.14);
}

.fl-composer-input {
  flex: 1;
  border: none;
  background: transparent;
  resize: none;
  outline: none;
  font-family: var(--fl-font);
  font-size: 0.88rem;
  line-height: 1.45;
  color: var(--fl-ink);
  max-height: 120px;
  padding: 4px 0;
}

.fl-composer-input::placeholder {
  color: var(--fl-ink-muted);
}

.fl-send-btn {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  border: none;
  background: var(--fl-pine, #2b615a);
  color: #ffffff;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  cursor: pointer;
  transition: background-color 0.2s ease, transform 0.2s var(--fl-ease);
}

.fl-send-btn:hover:not(:disabled) {
  background: var(--fl-pine-hover, #214e48);
  transform: translateY(-1px);
}

.fl-send-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.fl-footer-meta {
  margin-top: 8px;
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 0.71rem;
  color: var(--fl-ink-muted);
}

/* Fade transition for mobile backdrop */
.fl-agent-fade-enter-active,
.fl-agent-fade-leave-active {
  transition: opacity 0.25s ease;
}
.fl-agent-fade-enter-from,
.fl-agent-fade-leave-to {
  opacity: 0;
}
</style>
