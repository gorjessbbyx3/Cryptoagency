<template>
  <div class="missions-page">
    <div class="particles-bg">
      <div class="glow glow-1"></div>
      <div class="glow glow-2"></div>
    </div>

    <!-- ── Hustle list ─────────────────────────────────────────────────── -->
    <div v-if="!showCreate" class="missions-container">
      <div class="missions-header">
        <div>
          <div class="brand-tag">SellMySkill</div>
          <h1 class="page-title">Your Hustles</h1>
          <p class="page-subtitle">Every business kit your AI team is building for you.</p>
        </div>
        <button class="new-mission-btn" @click="openCreate">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>
          New Hustle
        </button>
      </div>

      <div v-if="loading" class="loading-ring">
        <div class="ring"></div>
      </div>

      <div v-else-if="missions.length === 0" class="empty-state">
        <div class="empty-visual">
          <div class="empty-orbit">
            <div v-for="(a, i) in miniAvatars" :key="i" class="orbit-avatar" :style="{ background: a.color, animationDelay: `${i * -0.5}s` }">{{ a.letter }}</div>
          </div>
        </div>
        <h2>Your AI Team is Ready</h2>
        <p>Describe any skill or talent — they'll turn it into a complete business kit ready to sell.</p>
        <button class="create-first-btn" @click="openCreate">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>
          Launch Your First Hustle
        </button>
      </div>

      <div v-else class="missions-grid">
        <div
          v-for="m in missions"
          :key="m.id"
          class="mission-card glass-card"
          @click="$router.push(`/missions/${m.id}`)"
        >
          <div class="card-top">
            <div class="card-status" :class="m.status">
              <span class="status-dot"></span>
              {{ statusLabel(m.status) }}
            </div>
            <span class="card-time">{{ timeAgo(m.updated_at || m.created_at) }}</span>
          </div>
          <h3 class="card-goal">{{ m.goal }}</h3>
          <div class="card-deliverables">
            <span v-for="d in DELIVERABLE_TAGS" :key="d" class="del-tag">{{ d }}</span>
          </div>
          <div class="card-progress" v-if="m.status === 'executing'">
            <div class="progress-bar"><div class="progress-fill"></div></div>
            <span class="progress-label">Building kit…</span>
          </div>
          <div class="card-bottom">
            <div class="card-agents">
              <div v-for="(a, i) in cardAvatars" :key="i" class="mini-avatar" :style="{ background: a.color, zIndex: 8-i }">{{ a.letter }}</div>
              <span class="agent-label">8 agents working</span>
            </div>
            <button class="view-kit-btn" @click.stop="$router.push(`/missions/${m.id}/kit`)">
              <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>
              View Kit →
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- ── Create view ─────────────────────────────────────────────────── -->
    <div v-else class="create-container">
      <button class="back-btn" @click="showCreate = false; skillInput = ''">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="15 18 9 12 15 6"/></svg>
        Back
      </button>

      <div class="create-hero">
        <div class="brand-tag">SellMySkill</div>
        <h1 class="create-title">What's your skill?</h1>
        <p class="create-subtitle">Describe what you do. Your 8-agent AI team will build everything you need to start selling it today.</p>
      </div>

      <!-- Skill input -->
      <div class="skill-input-wrapper">
        <div class="skill-input-label">Tell us what you can do</div>
        <textarea
          v-model="skillInput"
          class="skill-input"
          placeholder="e.g. I make Hawaiian shave ice art, I do wedding photography, I teach beginner guitar online, I build custom furniture..."
          rows="3"
          @keydown.ctrl.enter="createMission"
          @keydown.meta.enter="createMission"
          ref="skillInputRef"
          maxlength="300"
        ></textarea>
        <div class="input-footer">
          <span class="char-hint">{{ skillInput.length }}/300</span>
          <span class="key-hint">Ctrl+Enter to launch</span>
        </div>
      </div>

      <!-- What you'll get -->
      <div class="kit-section">
        <h3 class="kit-title">What your team will build</h3>
        <div class="kit-grid">
          <div v-for="item in KIT_ITEMS" :key="item.label" class="kit-item">
            <div class="kit-icon">{{ item.icon }}</div>
            <div class="kit-info">
              <div class="kit-label">{{ item.label }}</div>
              <div class="kit-desc">{{ item.desc }}</div>
            </div>
          </div>
        </div>
      </div>

      <!-- Business setup checklist -->
      <div class="checklist-section">
        <h3 class="kit-title">Business setup checklist <span class="badge-auto">Auto-generated</span></h3>
        <p class="checklist-sub">Your agents will produce a personalized step-by-step guide covering these — and check off what's relevant for your skill.</p>
        <div class="checklist-grid">
          <div v-for="step in SETUP_STEPS" :key="step" class="checklist-item">
            <div class="check-box">
              <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><polyline points="20 6 9 17 4 12"/></svg>
            </div>
            <span>{{ step }}</span>
          </div>
        </div>
      </div>

      <!-- Submit -->
      <div class="submit-area">
        <div v-if="error" class="error-msg">{{ error }}</div>
        <button
          class="submit-btn"
          :disabled="!skillInput.trim() || creating"
          @click="createMission"
        >
          <template v-if="creating">
            <span class="spinner"></span> Building your team brief…
          </template>
          <template v-else>
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>
            Build My Business Kit
          </template>
        </button>
        <p class="submit-note">Your 8 specialists will start immediately — market researcher, product strategist, engineer, marketer, and more.</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const missions = ref([])
const loading = ref(true)
const showCreate = ref(false)
const skillInput = ref('')
const creating = ref(false)
const error = ref('')
const skillInputRef = ref(null)

const miniAvatars = [
  { letter: 'A', color: '#58a6ff' }, { letter: 'M', color: '#f0883e' },
  { letter: 'J', color: '#a371f7' }, { letter: 'S', color: '#3fb950' },
  { letter: 'R', color: '#79c0ff' }, { letter: 'C', color: '#d2a8ff' },
  { letter: 'T', color: '#f778ba' }, { letter: 'O', color: '#ffa657' },
]
const cardAvatars = miniAvatars.slice(0, 5)

const DELIVERABLE_TAGS = ['Landing page', 'Pricing', 'Social calendar', 'Pitch deck', 'Checklist']

const KIT_ITEMS = [
  { icon: '🌐', label: 'Landing Page Copy',       desc: 'Headline, value prop, features, FAQ and strong CTA — ready to paste into any site builder.' },
  { icon: '💰', label: '3 Pricing Tiers',          desc: 'Starter, Pro, and Premium with price points, inclusions, and positioning rationale.' },
  { icon: '📅', label: '30-Day Social Calendar',   desc: 'Daily post ideas for Instagram, TikTok, and X with caption copy and hashtag strategy.' },
  { icon: '📊', label: 'Pitch Deck Outline',       desc: '10-slide structure for approaching local investors, grants, or craft fairs.' },
  { icon: '🛒', label: 'Storefront Setup Guide',   desc: 'Best platforms for your skill (Etsy, Gumroad, Squarespace…) with listing copy and photo tips.' },
  { icon: '📈', label: 'Sales Tracking System',    desc: 'Weekly/monthly dashboard template with key metrics: revenue, customers, repeat rate.' },
  { icon: '✅', label: 'Business Setup Checklist', desc: 'Personalized step-by-step guide to legally set up your business, get paid, and go live.' },
  { icon: '📧', label: 'Email Templates',           desc: 'Inquiry response, quote, booking confirmation, follow-up, and review request.' },
]

const SETUP_STEPS = [
  'Get an EIN (free at IRS.gov)',
  'Choose LLC vs. Sole Proprietor',
  'Register your business with your state',
  'Create a business email address',
  'Buy a domain name',
  'Open a business bank account',
  'Set up payment processing (Stripe, Square, etc.)',
  'Create business social media profiles',
  'Set up basic bookkeeping',
  'Get any required local permits or licenses',
]

function buildGoal(skill) {
  return `I want to turn my skill into a profitable side hustle. My skill: "${skill}".

Produce a complete, ready-to-use business kit with the following 8 deliverables — all tailored specifically to this skill:

1. LANDING PAGE COPY: Write complete landing page copy including a compelling headline, value proposition, 3–5 feature/benefit sections, social proof placeholders, FAQ (5 questions), and a strong call-to-action. Optimize for conversion.

2. PRICING TIERS: Design 3 tiers (Starter, Pro, Premium) with specific price points appropriate for this skill and local market, what is included in each, and a positioning note for when to recommend each tier to a customer.

3. 30-DAY SOCIAL CONTENT CALENDAR: Create a 30-day plan with daily post ideas for Instagram, TikTok, and X. Include actual caption copy for 10 sample posts, a hashtag strategy, and content themes by week.

4. PITCH DECK OUTLINE: Produce a 10-slide pitch deck outline (slide title + bullet points per slide) suitable for a small business grant, local accelerator, or investor conversation.

5. STOREFRONT SETUP GUIDE: Recommend the best 2–3 platforms for selling this specific skill (e.g. Etsy, Gumroad, Shopify, Squarespace, Fiverr). For each, write product listing copy, explain pricing structure, and list photo/media requirements.

6. SALES TRACKING SYSTEM: Design a simple weekly and monthly tracking dashboard with the key metrics (revenue, number of customers, repeat customer rate, average order value, best-performing channel). Include a basic CRM approach for following up with past customers.

7. BUSINESS SETUP CHECKLIST: Write a personalized, step-by-step checklist covering: getting an EIN, choosing business structure (LLC vs sole proprietor with pros/cons for this use case), state registration steps, setting up a business email, buying a domain name, opening a business bank account, setting up payment processing, creating social profiles, and obtaining any relevant permits or licenses for this specific type of business.

8. EMAIL TEMPLATES: Write 5 ready-to-send email templates: (a) inquiry response, (b) quote delivery, (c) booking confirmation, (d) follow-up 2 weeks after service, (e) review request.

Be specific to the skill described above. Use real platform names, realistic pricing for the market, and concrete actionable steps throughout. Do not be generic.`
}

function openCreate() {
  showCreate.value = true
  skillInput.value = ''
  error.value = ''
  setTimeout(() => skillInputRef.value?.focus(), 100)
}

onMounted(async () => {
  await loadMissions()
})

async function loadMissions() {
  loading.value = true
  try {
    const res = await fetch('/api/missions')
    if (!res.ok) throw new Error(`HTTP ${res.status}`)
    const data = await res.json()
    missions.value = data.missions || []
  } catch (e) {
    console.error('Failed to load missions:', e)
  } finally {
    loading.value = false
  }
}

async function createMission() {
  if (!skillInput.value.trim() || creating.value) return
  creating.value = true
  error.value = ''
  try {
    const goal = buildGoal(skillInput.value.trim())
    const res = await fetch('/api/missions', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ goal })
    })
    if (!res.ok) throw new Error(`Failed to create mission (${res.status})`)
    const data = await res.json()
    if (data.id) router.push(`/missions/${data.id}`)
  } catch (e) {
    error.value = 'Failed to start. Please try again.'
  } finally {
    creating.value = false
  }
}

function statusLabel(s) {
  return {
    gathering_info: 'Researching',
    planning: 'Planning kit',
    awaiting_approval: 'Ready to review',
    executing: 'Building',
    completed: 'Kit complete',
  }[s] || s
}

function timeAgo(d) {
  if (!d) return ''
  const diff = Math.floor((Date.now() - new Date(d)) / 1000)
  if (diff < 60) return 'just now'
  if (diff < 3600) return `${Math.floor(diff / 60)}m ago`
  if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`
  return `${Math.floor(diff / 86400)}d ago`
}
</script>

<style scoped>
/* ─── Page shell ─────────────────────────────────────────────────────────── */
.missions-page {
  min-height: calc(100vh - var(--topbar-h, 56px));
  background: #0a0e17;
  color: #c9d1d9;
  padding: 40px 24px;
  position: relative;
  font-family: 'Inter', sans-serif;
}

.particles-bg {
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 0;
}
.glow {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  opacity: 0.06;
}
.glow-1 { width: 600px; height: 600px; top: -200px; left: -200px; background: #58a6ff; }
.glow-2 { width: 500px; height: 500px; bottom: -200px; right: -200px; background: #a371f7; }

.missions-container,
.create-container {
  max-width: 900px;
  margin: 0 auto;
  position: relative;
  z-index: 1;
}

/* ─── Brand tag ──────────────────────────────────────────────────────────── */
.brand-tag {
  display: inline-block;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 1.5px;
  text-transform: uppercase;
  color: #f0883e;
  background: rgba(240,136,62,0.1);
  border: 1px solid rgba(240,136,62,0.2);
  border-radius: 6px;
  padding: 3px 10px;
  margin-bottom: 10px;
}

/* ─── List header ────────────────────────────────────────────────────────── */
.missions-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 32px;
}
.page-title { font-size: 28px; font-weight: 800; color: #e6edf3; margin: 0 0 4px; }
.page-subtitle { font-size: 14px; color: #8b949e; margin: 0; }

.new-mission-btn {
  display: flex; align-items: center; gap: 8px;
  padding: 10px 20px;
  background: linear-gradient(135deg, #f0883e, #e8652a);
  border: none; border-radius: 12px;
  color: #fff; font-weight: 700; font-size: 14px; cursor: pointer;
  transition: all 0.2s; white-space: nowrap; flex-shrink: 0;
  box-shadow: 0 4px 16px rgba(240,136,62,0.25);
}
.new-mission-btn:hover { transform: translateY(-1px); box-shadow: 0 6px 20px rgba(240,136,62,0.35); }

/* ─── Loading ────────────────────────────────────────────────────────────── */
.loading-ring { display: flex; justify-content: center; padding: 80px 0; }
.ring {
  width: 40px; height: 40px; border-radius: 50%;
  border: 3px solid rgba(255,255,255,0.06);
  border-top-color: #f0883e;
  animation: spin 0.8s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

/* ─── Empty state ────────────────────────────────────────────────────────── */
.empty-state { text-align: center; padding: 80px 24px; }
.empty-visual { margin-bottom: 28px; }
.empty-orbit {
  width: 120px; height: 120px; border-radius: 50%;
  border: 2px dashed rgba(255,255,255,0.06);
  position: relative; margin: 0 auto;
  animation: slowSpin 20s linear infinite;
}
.orbit-avatar {
  position: absolute; width: 28px; height: 28px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: 11px; font-weight: 700; color: #fff;
  top: 50%; left: 50%;
  animation: orbitItem 4s ease-in-out infinite alternate;
}
.orbit-avatar:nth-child(1) { transform: translate(-50%, -50%) translateY(-60px); }
.orbit-avatar:nth-child(2) { transform: translate(-50%, -50%) translateX(60px); }
.orbit-avatar:nth-child(3) { transform: translate(-50%, -50%) translateY(60px); }
.orbit-avatar:nth-child(4) { transform: translate(-50%, -50%) translateX(-60px); }
.orbit-avatar:nth-child(5) { transform: translate(-50%, -50%) translate(42px,-42px); }
.orbit-avatar:nth-child(6) { transform: translate(-50%, -50%) translate(42px,42px); }
.orbit-avatar:nth-child(7) { transform: translate(-50%, -50%) translate(-42px,42px); }
.orbit-avatar:nth-child(8) { transform: translate(-50%, -50%) translate(-42px,-42px); }
@keyframes slowSpin { to { transform: rotate(360deg); } }
@keyframes orbitItem { from { opacity: 0.4; } to { opacity: 1; } }

.empty-state h2 { font-size: 24px; font-weight: 700; color: #e6edf3; margin: 0 0 10px; }
.empty-state p { color: #8b949e; max-width: 400px; margin: 0 auto 28px; line-height: 1.6; }

.create-first-btn {
  display: inline-flex; align-items: center; gap: 8px;
  padding: 12px 28px;
  background: linear-gradient(135deg, #f0883e, #e8652a);
  border: none; border-radius: 12px;
  color: #fff; font-weight: 700; font-size: 15px; cursor: pointer;
  transition: all 0.2s;
  box-shadow: 0 4px 20px rgba(240,136,62,0.3);
}
.create-first-btn:hover { transform: translateY(-2px); box-shadow: 0 8px 28px rgba(240,136,62,0.4); }

/* ─── Mission cards ──────────────────────────────────────────────────────── */
.missions-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 16px; }
.glass-card {
  background: rgba(255,255,255,0.03);
  border: 1px solid rgba(255,255,255,0.07);
  border-radius: 16px;
  backdrop-filter: blur(12px);
}
.mission-card {
  padding: 20px;
  cursor: pointer;
  transition: all 0.2s;
}
.mission-card:hover {
  border-color: rgba(240,136,62,0.2);
  background: rgba(240,136,62,0.03);
  transform: translateY(-2px);
  box-shadow: 0 8px 30px rgba(0,0,0,0.3);
}

.card-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }
.card-status {
  display: flex; align-items: center; gap: 6px;
  font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px;
  color: #8b949e;
}
.status-dot { width: 6px; height: 6px; border-radius: 50%; background: #30363d; }
.card-status.executing .status-dot { background: #3fb950; animation: pulse 1.5s infinite; }
.card-status.planning .status-dot { background: #a371f7; animation: pulse 1.5s infinite; }
.card-status.gathering_info .status-dot { background: #58a6ff; animation: pulse 1.5s infinite; }
.card-status.completed .status-dot { background: #3fb950; }
.card-status.awaiting_approval .status-dot { background: #f0883e; animation: pulse 1.5s infinite; }
.card-time { font-size: 11px; color: #484f58; }
.card-goal {
  font-size: 14px; font-weight: 600; color: #e6edf3;
  margin: 0 0 12px;
  display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical;
  overflow: hidden; line-height: 1.5;
}

.card-deliverables { display: flex; flex-wrap: wrap; gap: 5px; margin-bottom: 14px; }
.del-tag {
  font-size: 10px; padding: 2px 8px;
  background: rgba(240,136,62,0.08);
  border: 1px solid rgba(240,136,62,0.15);
  border-radius: 20px;
  color: #f0883e;
}

.card-progress { margin-bottom: 14px; }
.progress-bar { height: 3px; background: rgba(255,255,255,0.06); border-radius: 2px; overflow: hidden; margin-bottom: 4px; }
.progress-fill { height: 100%; width: 40%; background: linear-gradient(90deg, #f0883e, #ffa657); border-radius: 2px; animation: progressPulse 2s ease-in-out infinite; }
@keyframes progressPulse { 0%, 100% { width: 30%; } 50% { width: 55%; } }
.progress-label { font-size: 10px; color: #8b949e; }

.card-bottom { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
.card-agents { display: flex; align-items: center; gap: 8px; }
.mini-avatar {
  width: 22px; height: 22px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: 9px; font-weight: 700; color: #fff;
  margin-left: -6px; border: 2px solid #0a0e17;
}
.mini-avatar:first-child { margin-left: 0; }
.agent-label { font-size: 10px; color: #484f58; margin-left: 4px; }

.view-kit-btn {
  display: flex; align-items: center; gap: 5px;
  background: linear-gradient(135deg, #f0883e, #ffa657);
  border: none; color: #0d1117;
  padding: 5px 12px; border-radius: 6px;
  cursor: pointer; font-size: 11px; font-weight: 700;
  transition: opacity 0.2s;
  flex-shrink: 0;
}
.view-kit-btn:hover { opacity: 0.85; }

/* ─── Create flow ────────────────────────────────────────────────────────── */
.back-btn {
  display: flex; align-items: center; gap: 6px;
  background: none; border: none; color: #8b949e; cursor: pointer;
  font-size: 13px; padding: 6px 0; margin-bottom: 28px;
  transition: color 0.2s;
}
.back-btn:hover { color: #e6edf3; }

.create-hero { margin-bottom: 32px; }
.create-title { font-size: 36px; font-weight: 800; color: #e6edf3; margin: 0 0 10px; }
.create-subtitle { font-size: 15px; color: #8b949e; line-height: 1.6; max-width: 520px; margin: 0; }

/* ─── Skill input ────────────────────────────────────────────────────────── */
.skill-input-wrapper {
  background: rgba(255,255,255,0.02);
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 16px;
  padding: 20px;
  margin-bottom: 32px;
  transition: border-color 0.2s;
}
.skill-input-wrapper:focus-within {
  border-color: rgba(240,136,62,0.4);
  background: rgba(240,136,62,0.02);
}
.skill-input-label {
  font-size: 11px; font-weight: 700; text-transform: uppercase;
  letter-spacing: 1px; color: #484f58; margin-bottom: 12px;
}
.skill-input {
  width: 100%; background: none; border: none;
  color: #e6edf3; font-size: 18px; font-family: inherit;
  line-height: 1.5; resize: none; outline: none;
}
.skill-input::placeholder { color: #484f58; }
.input-footer {
  display: flex; justify-content: space-between; align-items: center;
  margin-top: 12px; padding-top: 10px;
  border-top: 1px solid rgba(255,255,255,0.04);
}
.char-hint { font-size: 11px; color: #484f58; }
.key-hint { font-size: 11px; color: #484f58; }

/* ─── Kit grid ───────────────────────────────────────────────────────────── */
.kit-section { margin-bottom: 32px; }
.kit-title {
  font-size: 14px; font-weight: 700; color: #e6edf3;
  margin: 0 0 16px; display: flex; align-items: center; gap: 10px;
}
.badge-auto {
  font-size: 10px; padding: 2px 8px;
  background: rgba(63,185,80,0.1);
  border: 1px solid rgba(63,185,80,0.2);
  border-radius: 20px; color: #3fb950; font-weight: 600;
}
.kit-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 12px;
}
.kit-item {
  display: flex; gap: 12px; align-items: flex-start;
  padding: 14px 16px;
  background: rgba(255,255,255,0.02);
  border: 1px solid rgba(255,255,255,0.06);
  border-radius: 12px;
  transition: border-color 0.2s;
}
.kit-item:hover { border-color: rgba(240,136,62,0.15); }
.kit-icon { font-size: 22px; flex-shrink: 0; line-height: 1; margin-top: 1px; }
.kit-label { font-size: 13px; font-weight: 600; color: #e6edf3; margin-bottom: 3px; }
.kit-desc { font-size: 11px; color: #8b949e; line-height: 1.5; }

/* ─── Checklist ──────────────────────────────────────────────────────────── */
.checklist-section { margin-bottom: 36px; }
.checklist-sub { font-size: 13px; color: #8b949e; margin: -8px 0 16px; line-height: 1.5; }
.checklist-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 8px;
}
.checklist-item {
  display: flex; align-items: center; gap: 10px;
  padding: 10px 14px;
  background: rgba(255,255,255,0.02);
  border: 1px solid rgba(255,255,255,0.05);
  border-radius: 10px;
  font-size: 12px; color: #8b949e;
}
.check-box {
  width: 18px; height: 18px; border-radius: 5px;
  background: rgba(63,185,80,0.1);
  border: 1px solid rgba(63,185,80,0.25);
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
  color: #3fb950;
}

/* ─── Submit area ────────────────────────────────────────────────────────── */
.submit-area { text-align: center; padding-bottom: 60px; }
.error-msg {
  color: #f85149; font-size: 13px; margin-bottom: 14px;
  padding: 10px 16px; background: rgba(248,81,73,0.07);
  border: 1px solid rgba(248,81,73,0.15); border-radius: 10px;
}
.submit-btn {
  display: inline-flex; align-items: center; gap: 10px;
  padding: 16px 40px;
  background: linear-gradient(135deg, #f0883e, #e8652a);
  border: none; border-radius: 14px;
  color: #fff; font-weight: 700; font-size: 17px; cursor: pointer;
  transition: all 0.2s;
  box-shadow: 0 6px 24px rgba(240,136,62,0.3);
}
.submit-btn:disabled { opacity: 0.4; cursor: not-allowed; transform: none; }
.submit-btn:not(:disabled):hover { transform: translateY(-2px); box-shadow: 0 10px 32px rgba(240,136,62,0.4); }
.submit-note { font-size: 12px; color: #484f58; margin-top: 14px; }

.spinner {
  width: 16px; height: 16px; border-radius: 50%;
  border: 2px solid rgba(255,255,255,0.3);
  border-top-color: #fff;
  animation: spin 0.7s linear infinite;
  flex-shrink: 0;
}

@keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.3; } }

@media (max-width: 640px) {
  .missions-container { padding: 0 12px; }
  .missions-header { flex-direction: column; gap: 12px; align-items: flex-start; padding: 20px 0 16px; }
  .page-title { font-size: 24px; }
  .missions-grid { grid-template-columns: 1fr; }
  .create-container { padding: 20px 12px; }
  .submit-btn { width: 100%; justify-content: center; padding: 14px 24px; font-size: 15px; }
  .new-mission-btn { width: 100%; justify-content: center; }
}
</style>
