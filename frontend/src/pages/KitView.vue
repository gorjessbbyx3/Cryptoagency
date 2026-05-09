<template>
  <div class="kit-page">
    <div class="particles-bg">
      <div class="glow glow-1"></div>
      <div class="glow glow-2"></div>
    </div>

    <!-- Header -->
    <div class="kit-header">
      <div class="kit-header-left">
        <button class="back-btn" @click="$router.push(`/missions/${missionId}`)">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="15 18 9 12 15 6"/></svg>
          Mission Chat
        </button>
        <div class="header-text">
          <div class="kit-badge">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>
            Business Kit
          </div>
          <h1 class="kit-title">{{ skillLabel }}</h1>
        </div>
      </div>
      <div class="kit-header-right">
        <div v-if="isExecuting" class="live-badge">
          <span class="live-dot"></span> Live
        </div>
        <button class="regen-btn" @click="regenerateKit" :disabled="generating">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" :class="{ spinning: generating }"><path d="M23 4v6h-6"/><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/></svg>
          {{ generating ? 'Generating…' : 'Regenerate' }}
        </button>
        <button class="download-btn" @click="downloadKit">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
          Download Kit
        </button>
      </div>
    </div>

    <!-- Loading state -->
    <div v-if="loading" class="kit-loading">
      <div class="loading-agents">
        <div v-for="(a, i) in agentAvatars" :key="i" class="agent-dot" :style="{ background: a.color, animationDelay: `${i * 0.12}s` }">{{ a.letter }}</div>
      </div>
      <h3>Gathering your team's work…</h3>
      <p>Scanning agent messages and building your business kit</p>
    </div>

    <!-- Error state -->
    <div v-else-if="error" class="kit-error">
      <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#f85149" stroke-width="1.5"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
      <h3>Couldn't load kit</h3>
      <p>{{ error }}</p>
      <button class="generate-btn" @click="loadAll">Retry</button>
    </div>

    <!-- Kit content -->
    <div v-else class="kit-content">

      <!-- Tab nav -->
      <div class="tab-nav">
        <button
          v-for="tab in TABS"
          :key="tab.key"
          class="tab-btn"
          :class="{ active: activeTab === tab.key, empty: !sections[tab.key] }"
          @click="activeTab = tab.key"
        >
          <span class="tab-icon">{{ tab.emoji }}</span>
          {{ tab.label }}
        </button>
      </div>

      <!-- Tab panels -->
      <div class="tab-panel">
        <div v-for="tab in TABS" :key="tab.key" v-show="activeTab === tab.key">
          <div class="panel-header">
            <div>
              <h2>{{ tab.label }}</h2>
              <p class="panel-desc">{{ tab.desc }}</p>
            </div>
            <button class="copy-btn" :class="{ copied: copied === tab.key }" @click="copyContent(tab.key)" :disabled="!sections[tab.key]">
              <svg v-if="copied !== tab.key" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>
              <svg v-else width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20 6 9 17 4 12"/></svg>
              {{ copied === tab.key ? 'Copied!' : 'Copy' }}
            </button>
          </div>

          <!-- Shimmer placeholder when content not yet generated -->
          <div v-if="!sections[tab.key]" class="shimmer-wrap">
            <div class="shimmer-bar w90"></div>
            <div class="shimmer-bar w70"></div>
            <div class="shimmer-bar w85"></div>
            <div class="shimmer-bar w50"></div>
            <div class="shimmer-bar w80"></div>
            <div class="shimmer-bar w65"></div>
            <p class="shimmer-note">
              Still building…
              <span v-if="!isExecuting" class="build-link" @click="regenerateKit">Generate now</span>
              <span v-else>refreshing in {{ pollCountdown }}s</span>
            </p>
          </div>

          <!-- Rendered content -->
          <div v-else class="text-content markdown-body" v-html="renderMarkdown(sections[tab.key])"></div>
        </div>
      </div>

      <!-- ── Business Setup Checklist (below all tabs) ───────────────────── -->
      <div class="checklist-section">
        <div class="checklist-header">
          <div>
            <h2 class="checklist-title">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="9 11 12 14 22 4"/><path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/></svg>
              Business Setup Checklist
            </h2>
            <p class="checklist-sub">Tick off each step as you complete it. Your progress is saved automatically.</p>
          </div>
          <div class="progress-pill">
            {{ completedCount }} / {{ checklistItems.length }} steps done
          </div>
        </div>
        <div class="progress-track">
          <div class="progress-fill-bar" :style="{ width: progressPct + '%' }"></div>
        </div>
        <div class="checklist-list">
          <div
            v-for="item in checklistItems"
            :key="item.id"
            class="checklist-item"
            :class="{ done: item.checked }"
            @click="toggleItem(item)"
          >
            <div class="check-box" :class="{ checked: item.checked }">
              <svg v-if="item.checked" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><polyline points="20 6 9 17 4 12"/></svg>
            </div>
            <span class="item-text">{{ item.label }}</span>
          </div>
        </div>
      </div>

    </div>

    <!-- Toast -->
    <transition name="toast-fade">
      <div v-if="toastMsg" class="toast">{{ toastMsg }}</div>
    </transition>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import { marked } from 'marked'
import DOMPurify from 'dompurify'

marked.setOptions({ breaks: true, gfm: true })

const route = useRoute()
const missionId = computed(() => route.params.id)

const mission = ref(null)
const messages = ref([])
const kit = ref({})
const sections = ref({})
const checklistItems = ref([])
const loading = ref(true)
const generating = ref(false)
const error = ref(null)
const activeTab = ref('landing_page')
const copied = ref(null)
const toastMsg = ref('')
const pollCountdown = ref(6)

let pollTimer = null
let countdownTimer = null

const agentAvatars = [
  { letter: 'A', color: '#58a6ff' }, { letter: 'M', color: '#f0883e' },
  { letter: 'J', color: '#a371f7' }, { letter: 'S', color: '#3fb950' },
  { letter: 'R', color: '#79c0ff' }, { letter: 'C', color: '#d2a8ff' },
  { letter: 'T', color: '#f778ba' }, { letter: 'O', color: '#ffa657' },
]

const TABS = [
  { key: 'landing_page',    emoji: '🌐', label: 'Landing Page',    desc: 'Ready-to-use copy for your website hero section, benefits, and CTA.', anchors: ['landing page'] },
  { key: 'pricing_tiers',   emoji: '💰', label: 'Pricing Tiers',   desc: 'Three-tier pricing structure with feature breakdowns and recommended plan.', anchors: ['pricing tier'] },
  { key: 'social_calendar', emoji: '📅', label: 'Social Calendar', desc: '30-day content calendar with platform-specific captions and hashtags.', anchors: ['social content calendar', 'social calendar', '30-day'] },
  { key: 'pitch_deck',      emoji: '📊', label: 'Pitch Deck',      desc: '10-slide pitch deck outline ready to adapt for investors or partners.', anchors: ['pitch deck'] },
  { key: 'storefront_guide',emoji: '🛒', label: 'Storefront',      desc: 'Step-by-step guide to set up on Etsy, Gumroad, or Fiverr.', anchors: ['storefront'] },
  { key: 'sales_tracking',  emoji: '📈', label: 'Sales Tracking',  desc: 'KPI dashboard template with daily, weekly, and monthly metrics.', anchors: ['sales tracking'] },
  { key: 'setup_checklist', emoji: '✅', label: 'Setup Checklist', desc: 'Personalized step-by-step business setup guide from your AI team.', anchors: ['business setup checklist', 'setup checklist'] },
  { key: 'email_templates', emoji: '📧', label: 'Email Templates', desc: '5 ready-to-send email templates: welcome, follow-up, proposal, invoice, re-engagement.', anchors: ['email template'] },
]

const isExecuting = computed(() => mission.value?.status === 'executing')
const completedCount = computed(() => checklistItems.value.filter(i => i.checked).length)
const progressPct = computed(() => {
  if (!checklistItems.value.length) return 0
  return Math.round((completedCount.value / checklistItems.value.length) * 100)
})

const skillLabel = computed(() => {
  if (!mission.value) return 'Your Business Kit'
  const goal = mission.value.goal || ''
  const m = goal.match(/My skill:\s*"([^"]+)"/)
  if (m) return m[1]
  const lines = goal.split('\n').map(l => l.trim()).filter(Boolean)
  return lines[0]?.substring(0, 80) || 'Your Business Kit'
})

onMounted(async () => {
  await loadAll()
  loading.value = false
  startPolling()
})

onUnmounted(() => {
  if (pollTimer) clearInterval(pollTimer)
  if (countdownTimer) clearInterval(countdownTimer)
})

watch(isExecuting, (nowExecuting) => {
  if (nowExecuting) startPolling()
})

function startPolling() {
  if (pollTimer) clearInterval(pollTimer)
  if (countdownTimer) clearInterval(countdownTimer)

  if (!isExecuting.value) return

  pollCountdown.value = 6
  countdownTimer = setInterval(() => {
    pollCountdown.value = Math.max(0, pollCountdown.value - 1)
  }, 1000)

  pollTimer = setInterval(async () => {
    try {
      await loadMission()
      await Promise.all([loadMessages(), loadChecklist()])
      buildSections()
      await loadKit()
    } catch {
      // Polling errors are non-fatal; retry on next tick
    }
    pollCountdown.value = 6
    if (!isExecuting.value) {
      clearInterval(pollTimer)
      clearInterval(countdownTimer)
    }
  }, 6000)
}

async function loadAll() {
  error.value = null
  try {
    await Promise.all([loadMission(), loadMessages(), loadChecklist()])
    buildSections()
    await loadKit()
  } catch (e) {
    error.value = 'Failed to load kit. Please try again.'
  }
}

async function loadMission() {
  const r = await fetch(`/api/missions/${missionId.value}`)
  if (!r.ok) throw new Error(`Mission fetch failed: ${r.status}`)
  mission.value = await r.json()
}

async function loadMessages() {
  const r = await fetch(`/api/missions/${missionId.value}/messages`)
  if (!r.ok) throw new Error(`Messages fetch failed: ${r.status}`)
  const data = await r.json()
  messages.value = data.messages || []
}

async function loadChecklist() {
  const r = await fetch(`/api/missions/${missionId.value}/checklist`)
  if (!r.ok) throw new Error(`Checklist fetch failed: ${r.status}`)
  const data = await r.json()
  checklistItems.value = data.items || []
}

async function loadKit() {
  try {
    const r = await fetch(`/api/missions/${missionId.value}/kit`)
    if (r.ok) {
      kit.value = await r.json()
      for (const tab of TABS) {
        if (kit.value[tab.key]) {
          sections.value = { ...sections.value, [tab.key]: kit.value[tab.key] }
        }
      }
    }
  } catch {
    // Kit may not exist yet — not a fatal error
  }
}

function buildSections() {
  const agentMessages = messages.value.filter(m => m.role === 'agent')
  const newSections = {}
  for (const tab of TABS) {
    const matched = agentMessages.filter(m => {
      const lower = (m.content || '').toLowerCase()
      return tab.anchors.some(anchor => lower.includes(anchor))
    })
    if (matched.length > 0) {
      newSections[tab.key] = matched.map(m => m.content).join('\n\n---\n\n')
    }
  }
  sections.value = { ...sections.value, ...newSections }
}

async function regenerateKit() {
  generating.value = true
  try {
    const r = await fetch(`/api/missions/${missionId.value}/kit/generate?force=true`, { method: 'POST' })
    if (r.ok) {
      kit.value = await r.json()
      for (const tab of TABS) {
        if (kit.value[tab.key]) {
          sections.value = { ...sections.value, [tab.key]: kit.value[tab.key] }
        }
      }
      showToast('Kit regenerated!')
    } else {
      showToast('Regeneration failed.')
    }
  } catch {
    showToast('Network error.')
  } finally {
    generating.value = false
  }
}

async function toggleItem(item) {
  const prevChecked = item.checked
  item.checked = !item.checked
  try {
    const r = await fetch(`/api/missions/${missionId.value}/checklist/${item.id}`, { method: 'PATCH' })
    if (r.ok) {
      const updated = await r.json()
      item.checked = updated.checked
    } else {
      item.checked = prevChecked
    }
  } catch {
    item.checked = prevChecked
  }
}

function copyContent(tabKey) {
  const text = sections.value[tabKey] || ''
  if (!text) return
  navigator.clipboard.writeText(text).then(() => {
    copied.value = tabKey
    showToast('Copied to clipboard!')
    setTimeout(() => { copied.value = null }, 2000)
  })
}

function showToast(msg) {
  toastMsg.value = msg
  setTimeout(() => { toastMsg.value = '' }, 2500)
}

function downloadKit() {
  const skill = skillLabel.value
  const date = new Date().toLocaleDateString('en-US', { year: 'numeric', month: 'long', day: 'numeric' })
  const sectionMeta = [
    { key: 'landing_page',    icon: '🌐', label: 'Landing Page Copy' },
    { key: 'pricing_tiers',   icon: '💰', label: 'Pricing Tiers' },
    { key: 'social_calendar', icon: '📅', label: '30-Day Social Calendar' },
    { key: 'pitch_deck',      icon: '📊', label: 'Pitch Deck Outline' },
    { key: 'storefront_guide',icon: '🛒', label: 'Storefront Setup Guide' },
    { key: 'sales_tracking',  icon: '📈', label: 'Sales Tracking System' },
    { key: 'setup_checklist', icon: '✅', label: 'Business Setup Checklist' },
    { key: 'email_templates', icon: '📧', label: 'Email Templates' },
  ]
  const lines = [
    '# SellMySkill Business Kit',
    `## Your Skill: ${skill}`,
    `Generated by SellMySkill AI Team · ${date}`,
    '',
    '---',
    '',
  ]
  for (const s of sectionMeta) {
    lines.push(`## ${s.icon} ${s.label}`)
    lines.push('')
    lines.push(sections.value[s.key] || '*(Not yet generated)*')
    lines.push('')
    lines.push('---')
    lines.push('')
  }
  const blob = new Blob([lines.join('\n')], { type: 'text/markdown' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = 'business-kit.md'
  a.click()
  URL.revokeObjectURL(url)
  showToast('Kit downloaded!')
}

function renderMarkdown(raw) {
  if (!raw) return ''
  const html = marked.parse(raw)
  return DOMPurify.sanitize(html, {
    ALLOWED_TAGS: ['h1','h2','h3','h4','h5','h6','p','br','strong','em','ul','ol','li','code','pre','blockquote','hr','a','table','thead','tbody','tr','th','td'],
    ALLOWED_ATTR: ['href', 'title', 'target', 'rel'],
    FORCE_BODY: true,
  })
}
</script>

<style scoped>
.kit-page {
  min-height: 100vh;
  background: #0d1117;
  color: #e6edf3;
  position: relative;
  overflow-x: hidden;
  padding: 0 0 80px;
  font-family: 'Inter', sans-serif;
}

.particles-bg {
  position: fixed; inset: 0; pointer-events: none; z-index: 0;
}
.glow {
  position: absolute; border-radius: 50%; filter: blur(80px); opacity: 0.07;
}
.glow-1 { width: 400px; height: 400px; background: #f0883e; top: -100px; left: -100px; }
.glow-2 { width: 350px; height: 350px; background: #58a6ff; bottom: 0; right: 0; }

/* ── Header ────────────────────────────────────────────────────────────── */
.kit-header {
  position: sticky; top: 0; z-index: 30;
  display: flex; align-items: flex-start; justify-content: space-between;
  gap: 16px; padding: 18px 32px 16px;
  border-bottom: 1px solid #21262d;
  background: rgba(13,17,23,0.92); backdrop-filter: blur(14px);
  flex-wrap: wrap;
}

.kit-header-left { display: flex; flex-direction: column; gap: 10px; }
.header-text { display: flex; flex-direction: column; gap: 6px; }

.back-btn {
  display: flex; align-items: center; gap: 6px;
  background: none; border: none; color: #8b949e; cursor: pointer;
  font-size: 13px; padding: 0; transition: color 0.2s;
}
.back-btn:hover { color: #e6edf3; }

.kit-badge {
  display: inline-flex; align-items: center; gap: 6px;
  background: rgba(240,136,62,0.15); border: 1px solid rgba(240,136,62,0.3);
  color: #ffa657; font-size: 11px; font-weight: 600; letter-spacing: 0.5px;
  text-transform: uppercase; padding: 3px 10px; border-radius: 20px; width: fit-content;
}

.kit-title {
  font-size: 20px; font-weight: 700; margin: 0;
  color: #e6edf3; line-height: 1.2; max-width: 500px;
}

.kit-header-right { display: flex; align-items: center; gap: 10px; padding-top: 4px; }

.live-badge {
  display: flex; align-items: center; gap: 6px;
  font-size: 11px; font-weight: 700; color: #3fb950;
  background: rgba(63,185,80,0.1); border: 1px solid rgba(63,185,80,0.2);
  padding: 4px 12px; border-radius: 20px;
}
.live-dot {
  width: 6px; height: 6px; border-radius: 50%; background: #3fb950;
  animation: livePulse 1.5s ease-in-out infinite;
}
@keyframes livePulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.3; } }

.regen-btn {
  display: flex; align-items: center; gap: 7px;
  background: rgba(139,148,158,0.1); border: 1px solid #30363d;
  color: #8b949e; padding: 8px 16px; border-radius: 8px;
  cursor: pointer; font-size: 13px; font-weight: 500; transition: all 0.2s;
}
.regen-btn:hover:not(:disabled) { border-color: #58a6ff; color: #58a6ff; }
.regen-btn:disabled { opacity: 0.5; cursor: not-allowed; }

.download-btn {
  display: flex; align-items: center; gap: 7px;
  background: linear-gradient(135deg, #f0883e, #ffa657);
  border: none; color: #0d1117; padding: 8px 18px; border-radius: 8px;
  cursor: pointer; font-size: 13px; font-weight: 700; transition: opacity 0.2s;
}
.download-btn:hover:not(:disabled) { opacity: 0.9; }
.download-btn:disabled { opacity: 0.4; cursor: not-allowed; }

@keyframes spin { to { transform: rotate(360deg); } }
.spinning { animation: spin 1s linear infinite; }

/* ── Loading state ─────────────────────────────────────────────────────── */
.kit-loading {
  position: relative; z-index: 10;
  display: flex; flex-direction: column;
  align-items: center; justify-content: center;
  padding: 80px 24px; text-align: center; gap: 20px;
}
.loading-agents { display: flex; gap: 10px; }
.agent-dot {
  width: 44px; height: 44px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-weight: 700; font-size: 15px; color: white;
  animation: pulse-dot 1.2s ease-in-out infinite;
}
@keyframes pulse-dot { 0%, 100% { transform: translateY(0); opacity: 0.7; } 50% { transform: translateY(-8px); opacity: 1; } }
.kit-loading h3 { font-size: 20px; font-weight: 700; margin: 0; color: #e6edf3; }
.kit-loading p { font-size: 14px; color: #8b949e; margin: 0; }

/* ── Error state ───────────────────────────────────────────────────────── */
.kit-error {
  display: flex; flex-direction: column;
  align-items: center; gap: 12px;
  padding: 80px 24px; text-align: center;
}
.kit-error h3 { font-size: 18px; margin: 0; }
.kit-error p { color: #8b949e; margin: 0; font-size: 14px; }
.generate-btn {
  background: linear-gradient(135deg, #f0883e, #ffa657);
  border: none; color: #0d1117; padding: 10px 24px; border-radius: 8px;
  cursor: pointer; font-size: 14px; font-weight: 700; margin-top: 8px;
}

/* ── Kit content ───────────────────────────────────────────────────────── */
.kit-content {
  position: relative; z-index: 10;
  max-width: 900px; margin: 0 auto; padding: 28px 24px 0;
}

/* ── Tab nav ───────────────────────────────────────────────────────────── */
.tab-nav {
  display: flex; gap: 4px; overflow-x: auto; scrollbar-width: none;
  border-bottom: 1px solid #21262d; margin-bottom: 24px; padding-bottom: 1px;
}
.tab-nav::-webkit-scrollbar { display: none; }

.tab-btn {
  display: flex; align-items: center; gap: 6px;
  background: none; border: none; color: #8b949e;
  padding: 10px 14px; cursor: pointer; font-size: 13px; font-weight: 500;
  white-space: nowrap; border-bottom: 2px solid transparent; margin-bottom: -1px;
  transition: all 0.2s; border-radius: 6px 6px 0 0;
}
.tab-btn:hover { color: #e6edf3; background: rgba(255,255,255,0.04); }
.tab-btn.active { color: #f0883e; border-bottom-color: #f0883e; }
.tab-btn.empty { opacity: 0.55; }
.tab-icon { font-size: 14px; }

/* ── Panel header ──────────────────────────────────────────────────────── */
.panel-header {
  display: flex; align-items: flex-start; justify-content: space-between;
  gap: 16px; margin-bottom: 18px;
}
.panel-header h2 { font-size: 18px; font-weight: 700; margin: 0 0 4px; color: #e6edf3; }
.panel-desc { font-size: 13px; color: #8b949e; margin: 0; line-height: 1.5; }

.copy-btn {
  display: flex; align-items: center; gap: 6px;
  background: rgba(139,148,158,0.1); border: 1px solid #30363d;
  color: #8b949e; padding: 7px 14px; border-radius: 7px;
  cursor: pointer; font-size: 12px; font-weight: 500; white-space: nowrap;
  transition: all 0.2s; flex-shrink: 0;
}
.copy-btn:hover:not(:disabled) { border-color: #f0883e; color: #f0883e; }
.copy-btn.copied { border-color: #3fb950; color: #3fb950; background: rgba(63,185,80,0.06); }
.copy-btn:disabled { opacity: 0.35; cursor: not-allowed; }

/* ── Shimmer placeholder ───────────────────────────────────────────────── */
.shimmer-wrap {
  background: #161b22; border: 1px solid #21262d; border-radius: 12px;
  padding: 24px; display: flex; flex-direction: column; gap: 14px;
}
.shimmer-bar {
  height: 13px; border-radius: 6px;
  background: linear-gradient(90deg, rgba(255,255,255,0.04) 25%, rgba(255,255,255,0.08) 50%, rgba(255,255,255,0.04) 75%);
  background-size: 200% 100%; animation: shimmer 1.5s infinite;
}
.shimmer-bar.w90 { width: 90%; }
.shimmer-bar.w85 { width: 85%; }
.shimmer-bar.w80 { width: 80%; }
.shimmer-bar.w70 { width: 70%; }
.shimmer-bar.w65 { width: 65%; }
.shimmer-bar.w50 { width: 50%; }
@keyframes shimmer { to { background-position: -200% 0; } }
.shimmer-note { color: #484f58; font-size: 13px; margin-top: 4px; }
.build-link { color: #f0883e; cursor: pointer; text-decoration: underline; }

/* ── Text content (markdown) ───────────────────────────────────────────── */
.text-content {
  background: #161b22; border: 1px solid #21262d; border-radius: 12px;
  padding: 24px; line-height: 1.7;
}
.text-content :deep(h1), .text-content :deep(h2), .text-content :deep(h3), .text-content :deep(h4) {
  color: #f0883e; font-weight: 700; margin: 1em 0 0.4em; letter-spacing: 0.2px;
}
.text-content :deep(h1) { font-size: 18px; }
.text-content :deep(h2) { font-size: 16px; }
.text-content :deep(h3) { font-size: 14px; }
.text-content :deep(h1:first-child), .text-content :deep(h2:first-child), .text-content :deep(h3:first-child) { margin-top: 0; }
.text-content :deep(p) { font-size: 14px; color: #c9d1d9; margin: 0 0 0.75em; line-height: 1.7; }
.text-content :deep(ul), .text-content :deep(ol) { padding-left: 1.4em; margin: 0.5em 0 0.75em; }
.text-content :deep(li) { font-size: 14px; color: #c9d1d9; margin-bottom: 0.3em; line-height: 1.6; }
.text-content :deep(ul li::marker) { color: #f0883e; }
.text-content :deep(strong) { color: #e6edf3; font-weight: 600; }
.text-content :deep(em) { color: #8b949e; }
.text-content :deep(code) {
  background: rgba(255,255,255,0.06); border: 1px solid #30363d;
  color: #ffa657; padding: 1px 6px; border-radius: 4px; font-size: 13px;
}
.text-content :deep(pre) {
  background: #0d1117; border: 1px solid #21262d; border-radius: 8px;
  padding: 14px 16px; overflow-x: auto; margin: 0.75em 0;
}
.text-content :deep(pre code) { background: none; border: none; color: #c9d1d9; padding: 0; font-size: 13px; }
.text-content :deep(hr) { border: none; border-top: 1px solid #21262d; margin: 1em 0; }
.text-content :deep(blockquote) {
  border-left: 3px solid #f0883e; margin: 0.75em 0; padding: 0.5em 1em;
  background: rgba(240,136,62,0.05); color: #8b949e; font-style: italic;
}
.text-content :deep(a) { color: #58a6ff; text-decoration: underline; }

/* ── Checklist section ─────────────────────────────────────────────────── */
.checklist-section {
  margin-top: 36px;
  background: #161b22; border: 1px solid #21262d; border-radius: 16px; padding: 28px;
}
.checklist-header {
  display: flex; align-items: flex-start; justify-content: space-between;
  gap: 16px; margin-bottom: 16px;
}
.checklist-title {
  display: flex; align-items: center; gap: 8px;
  font-size: 18px; font-weight: 700; color: #e6edf3; margin: 0 0 6px;
}
.checklist-sub { font-size: 13px; color: #8b949e; margin: 0; }
.progress-pill {
  flex-shrink: 0; background: rgba(240,136,62,0.1); border: 1px solid rgba(240,136,62,0.25);
  color: #f0883e; font-size: 13px; font-weight: 700;
  padding: 5px 14px; border-radius: 20px; white-space: nowrap;
}
.progress-track {
  height: 5px; background: #21262d; border-radius: 3px; overflow: hidden; margin-bottom: 22px;
}
.progress-fill-bar {
  height: 100%; background: linear-gradient(90deg, #f0883e, #ffa657);
  border-radius: 3px; transition: width 0.4s ease;
}
.checklist-list { display: flex; flex-direction: column; gap: 8px; }
.checklist-item {
  display: flex; align-items: center; gap: 12px;
  padding: 12px 16px;
  background: rgba(255,255,255,0.02); border: 1px solid #21262d; border-radius: 10px;
  cursor: pointer; transition: all 0.2s; user-select: none;
}
.checklist-item:hover { border-color: rgba(240,136,62,0.3); background: rgba(240,136,62,0.04); }
.checklist-item.done { opacity: 0.6; border-color: rgba(63,185,80,0.2); background: rgba(63,185,80,0.04); }
.check-box {
  width: 20px; height: 20px; border: 2px solid #30363d; border-radius: 5px;
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0; transition: all 0.2s;
}
.check-box.checked { background: #3fb950; border-color: #3fb950; color: white; }
.item-text { font-size: 14px; color: #c9d1d9; line-height: 1.5; }
.checklist-item.done .item-text { text-decoration: line-through; color: #8b949e; }

/* ── Toast ─────────────────────────────────────────────────────────────── */
.toast {
  position: fixed; bottom: 28px; left: 50%; transform: translateX(-50%);
  background: #161b22; border: 1px solid #f0883e; color: #f0883e;
  padding: 10px 22px; border-radius: 10px;
  font-size: 13px; font-weight: 600; z-index: 1000; pointer-events: none;
}
.toast-fade-enter-active, .toast-fade-leave-active { transition: opacity 0.3s, transform 0.3s; }
.toast-fade-enter-from, .toast-fade-leave-to { opacity: 0; transform: translateX(-50%) translateY(10px); }

/* ── Responsive ────────────────────────────────────────────────────────── */
@media (max-width: 640px) {
  .kit-header { padding: 12px 14px; flex-direction: column; gap: 10px; }
  .kit-header-left { width: 100%; }
  .kit-header-right { width: 100%; justify-content: flex-start; flex-wrap: wrap; gap: 8px; }
  .kit-title { font-size: 16px; max-width: none; }
  .kit-content { padding: 16px 10px 0; }
  .tab-nav { gap: 2px; }
  .tab-btn { padding: 8px 8px; font-size: 11px; }
  .tab-icon { font-size: 12px; }
  .panel-header { flex-direction: column; gap: 8px; }
  .panel-header h2 { font-size: 16px; }
  .text-content { padding: 16px; border-radius: 10px; }
  .regen-btn, .download-btn { font-size: 12px; padding: 7px 12px; }
  .checklist-header { flex-direction: column; gap: 8px; }
  .checklist-section { padding: 16px 12px; border-radius: 12px; }
  .checklist-title { font-size: 16px; }
  .checklist-item { padding: 10px 12px; }
  .item-text { font-size: 13px; }
  .shimmer-wrap { padding: 16px; }
}
</style>
