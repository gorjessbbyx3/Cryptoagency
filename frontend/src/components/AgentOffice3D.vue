<template>
  <div class="office-split" :style="{ height: embedHeight }">
    <div class="scene-column">
      <div class="embed-controls">
        <div class="scene-info">
          <span class="hq-badge">CRYPTO VAULT</span>
          <span class="agent-count">{{ teamAgents.length }} agents</span>
          <span class="walk-count" v-if="walkingCount > 0"> · {{ walkingCount }} moving</span>
          <span class="phase-label" v-if="missionPhase">· {{ missionPhase }}</span>
        </div>
        <div class="zoom-controls">
          <button @click="zoomIn" class="zoom-btn" title="Zoom in">+</button>
          <button @click="zoomOut" class="zoom-btn" title="Zoom out">−</button>
          <button @click="resetZoom" class="zoom-btn zoom-reset" title="Reset">⊙</button>
        </div>
      </div>

      <div class="office3d-viewport" ref="viewport" @wheel.prevent="onWheel">
        <div class="office3d-scene" :style="sceneStyle">

          <div class="floor-base">
            <div class="floor-grid">
              <div v-for="i in 192" :key="'ft'+i" class="floor-cell"></div>
            </div>
            <div class="hallway-h top-hallway"></div>
            <div class="hallway-h bottom-hallway"></div>
            <div class="hallway-v left-hallway"></div>
            <div class="hallway-v right-hallway"></div>
          </div>

          <div class="hq-banner">
            <div class="hq-banner-bg">
              <svg class="hq-logo" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <rect x="3" y="3" width="8" height="8" rx="2" fill="#f0883e"/>
                <rect x="13" y="3" width="8" height="8" rx="2" fill="#f0883e" opacity="0.6"/>
                <rect x="3" y="13" width="8" height="8" rx="2" fill="#f0883e" opacity="0.6"/>
                <rect x="13" y="13" width="8" height="8" rx="2" fill="#f0883e" opacity="0.35"/>
              </svg>
              <span class="hq-banner-text">Crypto Vault HQ</span>
            </div>
          </div>

          <div class="outer-walls">
            <div class="wall-top"></div>
            <div class="wall-left"></div>
            <div class="wall-right"></div>
            <div class="wall-bottom"></div>
          </div>

          <div class="room command-center" :class="{ active: isConferencePhase }">
            <div class="conf-label" v-if="isConferencePhase">TEAM PLANNING SESSION</div>
            <div class="conf-table">
              <div class="conf-table-top">
                <div class="conf-centerpiece"></div>
              </div>
            </div>
            <div class="whiteboard">
              <div class="wb-frame">
                <div class="wb-surface">
                  <div class="wb-title">{{ missionPhase || 'Ready' }}</div>
                  <div class="wb-scribbles">
                    <div class="wb-line wb-l1"></div>
                    <div class="wb-line wb-l2"></div>
                    <div class="wb-line wb-l3"></div>
                    <div class="wb-bullet wb-b1"></div>
                    <div class="wb-bullet wb-b2"></div>
                    <div class="wb-bullet wb-b3"></div>
                    <div class="wb-box"></div>
                    <div class="wb-arrow"></div>
                  </div>
                  <div class="wb-marker"></div>
                </div>
                <div class="wb-tray"></div>
              </div>
            </div>
            <div class="cc-status" v-if="isConferencePhase">
              <div class="cc-pulse"></div>
              <span>LIVE SESSION</span>
            </div>
          </div>

          <div class="room presentation-room" :class="{ active: hasPresentation }" @click.stop="openPresentation">
            <div class="pres-back-wall">
              <span class="pres-label">PRESENTATIONS</span>
            </div>
            <div class="room-side-wall left-wall"></div>
            <div class="room-side-wall right-wall"></div>
            <div class="pres-glass-front">
              <div class="glass-panel"></div>
              <div class="pres-doorway"></div>
              <div class="glass-panel"></div>
            </div>
            <div class="pres-interior">
              <div class="pres-screen" :class="{ on: hasPresentation }">
                <div class="pres-screen-content" v-if="activePresentation">
                  <div class="pres-title">{{ activePresentation.title }}</div>
                  <div class="pres-preview-lines">
                    <div v-for="(w, i) in presLineWidths" :key="i" class="pres-line" :style="{ width: w + '%' }"></div>
                  </div>
                </div>
                <div class="pres-screen-idle" v-else>
                  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#484f58" stroke-width="1.5"><rect x="2" y="3" width="20" height="14" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg>
                </div>
              </div>
              <div class="pres-podium">
                <div class="podium-body"></div>
                <div class="podium-top"></div>
              </div>
              <div class="pres-seats">
                <div v-for="i in 4" :key="'ps'+i" class="pres-chair">
                  <div class="chair-back"></div>
                  <div class="chair-seat"></div>
                </div>
              </div>
            </div>
            <div class="pres-notify" v-if="hasPresentation">
              <div class="pres-notify-dot"></div>
              <span>{{ activePresentation?.title || 'Preview Ready' }}</span>
            </div>
          </div>

          <div v-for="(pos, idx) in OFFICE_POSITIONS" :key="'room'+idx"
            class="room dept-room"
            :class="[
              deptClass(idx),
              { active: officeAgentActive(idx), focused: focusedAgent === officeAgentId(idx) },
              idx < 4 ? 'top-row' : 'bottom-row'
            ]"
            :style="{ left: pos.roomX + 'px', top: pos.roomY + 'px', '--dept-color': deptColor(idx), '--dept-glow': deptGlow(idx) }"
            @click="focusAgent(officeAgentId(idx))"
          >
            <div class="room-back-wall" :style="{ background: deptColor(idx) }">
              <span class="wall-dept-label">{{ deptName(idx) }}</span>
            </div>

            <div class="room-side-wall left-wall"></div>
            <div class="room-side-wall right-wall"></div>
            <div class="room-glass-front">
              <div class="glass-panel"></div>
              <div class="room-doorway"></div>
              <div class="glass-panel"></div>
            </div>

            <div class="room-interior">
              <div class="wall-screen" :class="{ active: officeAgentActive(idx) }">
                <div class="screen-content" :class="deptClass(idx)"></div>
              </div>

              <div class="office-desk">
                <div class="desk-l-top"></div>
                <div class="desk-l-side"></div>
                <div class="desk-monitor">
                  <div class="monitor-screen" :class="{ on: officeAgentActive(idx) }"></div>
                  <div class="monitor-stand"></div>
                </div>
                <div class="desk-items">
                  <div class="desk-keyboard"></div>
                  <div class="desk-mouse"></div>
                </div>
              </div>

              <div class="office-chair-wrapper">
                <div class="office-chair">
                  <div class="chair-cushion"></div>
                  <div class="chair-base"></div>
                </div>
              </div>

              <div class="room-plant">
                <div class="pot"></div>
                <div class="leaves">🌿</div>
              </div>
            </div>

            <div class="office-agent-name" :style="{ color: deptColor(idx) }">
              {{ officeAgentShortName(idx) }}
            </div>
            <div class="office-agent-role">{{ officeAgentRole(idx) }}</div>
            <div class="current-task-badge" v-if="agentCurrentTask(officeAgentId(idx))">
              ▶ {{ agentCurrentTask(officeAgentId(idx)) }}
            </div>

            <div class="office-crown" v-if="officeAgentId(idx) === electedLeaderId">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="#FFD700" stroke="#FFD700" stroke-width="1"><path d="M2 4l3 12h14l3-12-6 7-4-9-4 9-6-7z"/><rect x="5" y="18" width="14" height="3" rx="1"/></svg>
            </div>
            <div class="office-progress" v-if="agentProgress(officeAgentId(idx)) != null">
              <div class="office-progress-fill" :style="{ width: agentProgress(officeAgentId(idx)) + '%', background: deptColor(idx) }"></div>
            </div>
          </div>

          <div class="room observer-deck">
            <div class="you-seat">
              <div class="you-avatar">👤</div>
              <div class="you-label">You</div>
            </div>
          </div>

          <div
            v-for="walker in walkers"
            :key="walker.id"
            class="agent-walker"
            :class="{
              'is-walking': walker.state === 'walking',
              'is-talking': walker.state === 'talking',
              'is-idle': walker.state === 'idle',
              'is-seated': walker.state === 'seated',
              'is-presenting': walker.state === 'presenting',
              'is-focused': focusedAgent === walker.id
            }"
            :style="walkerStyle(walker)"
            @click.stop="focusAgent(walker.id)"
          >
            <div class="walker-billboard">
              <div class="agent-body-wrap" v-html="getBodySvg(walker.id, walker.color)"></div>
              <div class="walker-name" :style="{ color: walker.color }">{{ walker.shortName }}</div>
              <div class="speech-bubble" v-if="walker.bubble" :class="walker.bubbleType">
                <span>{{ walker.bubble }}</span>
              </div>
              <div class="thinking-dots" v-if="walker.thinking">
                <span></span><span></span><span></span>
              </div>
            </div>
            <div class="walker-shadow"></div>
          </div>
        </div>
      </div>

      <transition name="slide-up">
        <div class="agent-info-panel" v-if="focusedAgent && focusedWalker" @click.self="focusedAgent = null">
          <div class="info-card">
            <button class="info-close" @click="focusedAgent = null">✕</button>
            <div class="info-dept-bar" :style="{ background: getDeptColorById(focusedWalker.id) }">
              {{ getDeptNameById(focusedWalker.id) }}
            </div>
            <div class="info-header">
              <div class="info-face" v-html="getBodySvg(focusedWalker.id, focusedWalker.color, 64)"></div>
              <div>
                <h3 :style="{ color: focusedWalker.color }">{{ focusedWalker.shortName }}</h3>
                <div class="info-role">{{ focusedWalker.role }}</div>
                <div class="info-leader-badge" v-if="focusedWalker.id === electedLeaderId">⭐ Project Lead</div>
              </div>
            </div>
            <div class="info-status-row">
              <div class="info-status-dot" :class="focusedWalker.state"></div>
              <span>{{ stateLabel(focusedWalker.state) }}</span>
              <span class="info-progress" v-if="agentProgress(focusedWalker.id) != null">{{ agentProgress(focusedWalker.id) }}%</span>
            </div>
            <div class="info-last-msg" v-if="lastMessage(focusedWalker.id)">
              <div class="info-label">Latest</div>
              <p>{{ lastMessage(focusedWalker.id)?.substring(0, 220) }}{{ (lastMessage(focusedWalker.id)?.length || 0) > 220 ? '...' : '' }}</p>
            </div>
            <div class="info-description" v-if="focusedWalker.description">
              <div class="info-label">About</div>
              <p>{{ focusedWalker.description }}</p>
            </div>
          </div>
        </div>
      </transition>

      <transition name="slide-up">
        <div class="presentation-overlay" v-if="showPresPanel" @click.self="showPresPanel = false">
          <div class="pres-panel">
            <button class="pres-close" @click="showPresPanel = false">✕</button>
            <div class="pres-panel-header">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#f0883e" stroke-width="2"><rect x="2" y="3" width="20" height="14" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg>
              <h3>Agent Presentations</h3>
            </div>
            <div class="pres-panel-body" v-if="presentations.length">
              <div v-for="pres in presentations" :key="pres.key" class="pres-card"
                :class="{ selected: selectedPresentation === pres.key }"
                @click="selectedPresentation = selectedPresentation === pres.key ? null : pres.key"
              >
                <div class="pres-card-head">
                  <div class="pres-card-avatar" :style="{ background: pres.agentColor }">{{ pres.agentInitial }}</div>
                  <div>
                    <div class="pres-card-title">{{ pres.title }}</div>
                    <div class="pres-card-agent">{{ pres.agentName }}</div>
                  </div>
                </div>
                <div class="pres-card-content" v-if="selectedPresentation === pres.key">
                  <p>{{ pres.content }}</p>
                  <div class="pres-card-actions" v-if="pres.options && pres.options.length">
                    <div class="pres-option" v-for="(opt, oi) in pres.options" :key="oi">
                      <span class="pres-option-label">Option {{ oi + 1 }}:</span> {{ opt }}
                    </div>
                  </div>
                </div>
              </div>
            </div>
            <div class="pres-empty" v-else>
              <p>No presentations yet. Agents will present deliverable previews and options here as they work.</p>
            </div>
          </div>
        </div>
      </transition>
    </div>

    <div class="log-column">
      <div class="log-header">
        <span class="log-title">Activity Feed</span>
        <span class="log-count">{{ filteredMessages.length }}</span>
      </div>
      <div class="log-filters">
        <button class="filter-chip" :class="{ active: !logFilter }" @click="logFilter = null">All</button>
        <button v-for="agent in teamAgents" :key="'f'+agent.id" class="filter-chip"
          :class="{ active: logFilter === agent.id }"
          :style="logFilter === agent.id ? { background: agent.color + '22', borderColor: agent.color, color: agent.color } : {}"
          @click="logFilter = logFilter === agent.id ? null : agent.id"
        >{{ agent.name.split('—')[0].trim() }}</button>
      </div>
      <div class="log-messages" ref="logContainer">
        <div v-if="filteredMessages.length === 0" class="log-empty">No messages yet</div>
        <div v-for="msg in filteredMessages" :key="msg.id" class="log-entry" :class="{ 'is-system': msg.role === 'system' }">
          <div class="log-chip" v-if="msg.role === 'agent'" :style="{ background: getAgentColor(msg.agent_name) }">{{ getAgentInitial(msg.agent_name) }}</div>
          <div class="log-chip log-chip-system" v-else-if="msg.role === 'system'">⚙</div>
          <div class="log-chip log-chip-user" v-else>👤</div>
          <div class="log-body">
            <div class="log-name" v-if="msg.role === 'agent'" :style="{ color: getAgentColor(msg.agent_name) }">
              {{ getAgentShortName(msg.agent_name) }}
              <span class="log-task" v-if="msg.metadata?.current_task">· {{ msg.metadata.current_task }}</span>
            </div>
            <div class="log-name log-name-system" v-else-if="msg.role === 'system'">System</div>
            <div class="log-name log-name-user" v-else>You</div>
            <p class="log-text">{{ msg.content?.substring(0, 200) }}{{ (msg.content?.length || 0) > 200 ? '…' : '' }}</p>
            <span class="log-time">{{ relativeTime(msg.created_at) }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, reactive, watch, nextTick } from 'vue'

const props = defineProps({
  missionId: { type: [String, Number], default: null },
  embedHeight: { type: String, default: '580px' }
})

const mission = ref(null)
const messages = ref([])
const teamAgents = ref([])
const zoom = ref(0.75)
const focusedAgent = ref(null)
const walkers = reactive([])
const logFilter = ref(null)
const logContainer = ref(null)
const showPresPanel = ref(false)
const selectedPresentation = ref(null)

let pollInterval = null
let tickInterval = null
let initialTickTimeout = null
let walkSchedulers = []
let prevMsgCount = 0

const OFFICE_POSITIONS = [
  { roomX: 20,  roomY: 30,  deskX: 83,  deskY: 120, doorX: 109, doorY: 228 },
  { roomX: 215, roomY: 30,  deskX: 278, deskY: 120, doorX: 304, doorY: 228 },
  { roomX: 410, roomY: 30,  deskX: 473, deskY: 120, doorX: 499, doorY: 228 },
  { roomX: 605, roomY: 30,  deskX: 668, deskY: 120, doorX: 694, doorY: 228 },
  { roomX: 20,  roomY: 540, deskX: 83,  deskY: 630, doorX: 109, doorY: 538 },
  { roomX: 215, roomY: 540, deskX: 278, deskY: 630, doorX: 304, doorY: 538 },
  { roomX: 410, roomY: 540, deskX: 473, deskY: 630, doorX: 499, doorY: 538 },
  { roomX: 605, roomY: 540, deskX: 668, deskY: 630, doorX: 694, doorY: 538 },
]

const CONF_SEATS = [
  { x: 262, y: 310 }, { x: 312, y: 310 }, { x: 362, y: 310 }, { x: 412, y: 310 },
  { x: 262, y: 410 }, { x: 312, y: 410 }, { x: 362, y: 410 }, { x: 412, y: 410 },
]

const HALLWAY_Y_TOP = 268
const HALLWAY_Y_BOT = 498

const DEPARTMENTS = {
  chain_commander: { name: 'EXEC SUITE',    icon: '👑', color: '#2d5a8e', glow: 'rgba(45,90,142,0.15)' },
  eth_analyst:     { name: 'ETHEREUM',      icon: '⟠',  color: '#c47a2a', glow: 'rgba(196,122,42,0.15)' },
  btc_sentinel:    { name: 'BITCOIN',       icon: '₿',  color: '#b8862a', glow: 'rgba(184,134,42,0.18)' },
  sol_guardian:    { name: 'SOLANA',        icon: '◎',  color: '#7b4daa', glow: 'rgba(123,77,170,0.15)' },
  polygon_warden:  { name: 'LAYER 2',       icon: '🔷', color: '#3a7ca5', glow: 'rgba(58,124,165,0.15)' },
  defi_auditor:    { name: 'SECURITY',      icon: '🛡',  color: '#8b6daf', glow: 'rgba(139,109,175,0.15)' },
  bridge_broker:   { name: 'CROSS-CHAIN',   icon: '🌉', color: '#2d8a4e', glow: 'rgba(45,138,78,0.15)' },
  yield_oracle:    { name: 'YIELD',         icon: '📈', color: '#c4445a', glow: 'rgba(196,68,90,0.15)' },
}

const DEPT_ORDER = [
  'chain_commander', 'eth_analyst', 'btc_sentinel', 'sol_guardian',
  'polygon_warden', 'defi_auditor', 'bridge_broker', 'yield_oracle'
]

function deptInfo(idx) {
  const id = officeAgentId(idx)
  return DEPARTMENTS[id] || DEPARTMENTS[DEPT_ORDER[idx]] || { name: 'DEPT', icon: '🏢', color: '#8b949e', glow: 'rgba(139,148,158,0.12)' }
}
function deptName(idx) { return deptInfo(idx).name }
function deptColor(idx) { return deptInfo(idx).color }
function deptGlow(idx) { return deptInfo(idx).glow }
function deptClass(idx) {
  const id = officeAgentId(idx) || DEPT_ORDER[idx]
  return 'dept-' + (id || '').replace(/_/g, '-')
}
function getDeptColorById(id) { return DEPARTMENTS[id]?.color || '#8b949e' }
function getDeptNameById(id) { return DEPARTMENTS[id]?.name || 'DEPARTMENT' }

const agentMsgCursor = {}

function getAgentBubble(agentId) {
  const agentMsgs = messages.value.filter(m => m.agent_name === agentId && m.content?.trim())
  if (!agentMsgs.length) return null
  if (!agentMsgCursor[agentId]) agentMsgCursor[agentId] = 0
  const idx = agentMsgCursor[agentId] % agentMsgs.length
  agentMsgCursor[agentId] = (idx + 1) % agentMsgs.length
  const raw = agentMsgs[idx].content.trim()
  if (raw.length <= 80) return raw
  const cut = raw.substring(0, 80)
  const lastBreak = Math.max(cut.lastIndexOf('. '), cut.lastIndexOf('! '), cut.lastIndexOf('? '), cut.lastIndexOf(', '))
  return (lastBreak > 30 ? cut.substring(0, lastBreak + 1) : cut) + '…'
}

function getBubbleTypeFromContent(text) {
  if (!text) return 'normal'
  const t = text.toLowerCase()
  if (/block|issue|error|fail|problem|concern|risk|stuck|can't|cannot/.test(t)) return 'debate'
  if (/complet|done|finish|success|ready|deployed|shipped|pass/.test(t)) return 'reaction'
  if (/found|discover|insight|data shows|research|analysis|market/.test(t)) return 'info'
  return 'normal'
}

const sceneStyle = computed(() => ({
  transform: `rotateX(50deg) scale(${zoom.value})`,
  transformOrigin: 'center center',
  transformStyle: 'preserve-3d',
}))

const electedLeaderId = computed(() => {
  const ctx = mission.value?.context
  if (!ctx) return 'team_leader'
  try {
    const context = typeof ctx === 'string' ? JSON.parse(ctx) : ctx
    return context?.elected_leader || 'team_leader'
  } catch { return 'team_leader' }
})

const isConferencePhase = computed(() => {
  if (!mission.value) return false
  return ['planning', 'gathering_info', 'awaiting_approval'].includes(mission.value.status)
})

const presLineWidths = [72, 88, 65, 80]

const missionPhase = computed(() => {
  const s = mission.value?.status
  if (!s) return ''
  const labels = { gathering_info: 'Briefing', planning: 'Planning', awaiting_approval: 'Review', executing: 'Executing', completed: 'Done' }
  return labels[s] || s
})

const walkingCount = computed(() => walkers.filter(w => w.state === 'walking').length)
const focusedWalker = computed(() => walkers.find(w => w.id === focusedAgent.value))

const filteredMessages = computed(() => {
  const last60 = messages.value.slice(-60)
  if (!logFilter.value) return last60
  return last60.filter(m => m.agent_name === logFilter.value)
})

const presentations = computed(() => {
  const pres = []
  const seen = new Set()
  for (let i = messages.value.length - 1; i >= 0; i--) {
    const m = messages.value[i]
    if (!m.metadata?.deliverable_key || seen.has(m.metadata.deliverable_key)) continue
    seen.add(m.metadata.deliverable_key)
    const agent = teamAgents.value.find(a => a.id === m.agent_name)
    pres.push({
      key: m.metadata.deliverable_key,
      title: m.metadata.deliverable_title || m.metadata.current_task || m.metadata.deliverable_key,
      agentName: agent?.name?.split('—')[0]?.trim() || m.agent_name,
      agentInitial: agent?.avatar || '?',
      agentColor: agent?.color || '#8b949e',
      content: m.content?.substring(0, 500) || '',
      options: m.metadata.options || null,
    })
  }
  return pres.reverse()
})

const activePresentation = computed(() => presentations.value.length ? presentations.value[presentations.value.length - 1] : null)
const hasPresentation = computed(() => presentations.value.length > 0)

function getAgentColor(agentId) {
  const a = teamAgents.value.find(a => a.id === agentId)
  return a?.color || '#8b949e'
}
function getAgentShortName(agentId) {
  const a = teamAgents.value.find(a => a.id === agentId)
  return a ? a.name.split('—')[0].trim() : agentId || 'Agent'
}
function getAgentInitial(agentId) {
  const a = teamAgents.value.find(a => a.id === agentId)
  return a?.avatar || '?'
}

function relativeTime(ts) {
  if (!ts) return ''
  const d = new Date(ts)
  const now = Date.now()
  const diff = Math.floor((now - d.getTime()) / 1000)
  if (diff < 10) return 'now'
  if (diff < 60) return `${diff}s ago`
  if (diff < 3600) return `${Math.floor(diff / 60)}m ago`
  if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`
  return d.toLocaleDateString()
}

function agentAtIndex(idx) { return teamAgents.value[idx] || null }
function officeAgentId(idx) { return agentAtIndex(idx)?.id || null }
function officeAgentRole(idx) {
  const r = agentAtIndex(idx)?.role || ''
  return r.split('&')[0].trim().substring(0, 28)
}
function officeAgentShortName(idx) {
  const n = agentAtIndex(idx)?.name || ''
  return n.split('—')[0].trim()
}
function officeAgentActive(idx) {
  const id = officeAgentId(idx)
  if (!id || !mission.value) return false
  if (['executing', 'planning'].includes(mission.value.status)) return messages.value.some(m => m.agent_name === id)
  return false
}

function agentProgress(agentId) {
  for (let i = messages.value.length - 1; i >= 0; i--) {
    const m = messages.value[i]
    if (m.agent_name === agentId && m.metadata?.progress != null) return m.metadata.progress
  }
  return null
}

function agentCurrentTask(agentId) {
  for (let i = messages.value.length - 1; i >= 0; i--) {
    const m = messages.value[i]
    if (m.agent_name === agentId && m.metadata?.current_task) {
      const task = m.metadata.current_task
      return task.length > 38 ? task.substring(0, 38) + '…' : task
    }
  }
  return null
}

function lastMessage(agentId) {
  for (let i = messages.value.length - 1; i >= 0; i--) {
    if (messages.value[i].agent_name === agentId) return messages.value[i].content
  }
  return null
}

function focusAgent(id) { focusedAgent.value = focusedAgent.value === id ? null : id }
function stateLabel(state) {
  return { idle: 'At desk', walking: 'Walking…', talking: 'In conversation', seated: 'In meeting', presenting: 'Presenting' }[state] || state
}

function openPresentation() {
  showPresPanel.value = true
}

function walkerStyle(walker) {
  const isMoving = walker.state === 'walking'
  return {
    left: walker.x + 'px', top: walker.y + 'px',
    transition: isMoving
      ? `left ${walker.walkMs}ms cubic-bezier(0.4,0,0.2,1), top ${walker.walkMs}ms cubic-bezier(0.4,0,0.2,1)`
      : 'left 0.6s ease, top 0.6s ease',
    zIndex: isMoving ? 30 : (walker.state === 'talking' ? 30 : 10),
    '--agent-color': walker.color,
    transform: 'translateZ(22px)',
    transformStyle: 'preserve-3d',
  }
}

const BODY_DATA = {
  chain_commander: {
    skin: '#F5CBA7', hair: '#1C0F0A', shirt: '#1a3a5c', tie: '#58a6ff', pants: '#0d1a2a',
    style: 'suit', hairStyle: 'short', accessory: 'tie',
    cheeks: '#E8A080', eyeColor: '#3a6090',
  },
  eth_analyst: {
    skin: '#D4A76A', hair: '#8B4513', shirt: '#5c3a1a', tie: null, pants: '#3a2510',
    style: 'blazer', hairStyle: 'curly', accessory: 'glasses',
    cheeks: '#C09060', eyeColor: '#6B4513',
  },
  btc_sentinel: {
    skin: '#C68642', hair: '#1a1a2e', shirt: '#1a2a1a', tie: null, pants: '#0d1a0d',
    style: 'hoodie', hairStyle: 'buzz', accessory: 'headphones',
    cheeks: '#B07030', eyeColor: '#1a1a2e',
  },
  sol_guardian: {
    skin: '#FDDBB4', hair: '#7B3F9E', shirt: '#3a1a5c', tie: null, pants: '#1a0d2e',
    style: 'modern', hairStyle: 'styled', accessory: 'star',
    cheeks: '#F0B090', eyeColor: '#5B3080',
  },
  polygon_warden: {
    skin: '#E8BEA8', hair: '#D4980A', shirt: '#2a2a2a', tie: null, pants: '#1a1a1a',
    style: 'polo', hairStyle: 'hat', accessory: 'badge',
    cheeks: '#D09880', eyeColor: '#8B6914',
  },
  defi_auditor: {
    skin: '#B5784C', hair: '#2E4053', shirt: '#1a2a3a', tie: null, pants: '#0d1520',
    style: 'vest', hairStyle: 'long', accessory: 'shield',
    cheeks: '#A06838', eyeColor: '#2E4053',
  },
  bridge_broker: {
    skin: '#FDD2C1', hair: '#C0392B', shirt: '#5c1a2a', tie: null, pants: '#2a0d15',
    style: 'blouse', hairStyle: 'flowing', accessory: 'earrings',
    cheeks: '#F0A0A0', eyeColor: '#2E7D32',
  },
  yield_oracle: {
    skin: '#8D5524', hair: '#1C1C1C', shirt: '#1a1a1a', tie: null, pants: '#0d0d0d',
    style: 'suit', hairStyle: 'fade', accessory: 'glasses',
    cheeks: '#7D4514', eyeColor: '#1C1C1C',
  },
  team_leader: {
    skin: '#F5CBA7', hair: '#1C0F0A', shirt: '#1a3a5c', tie: '#58a6ff', pants: '#0d1a2a',
    style: 'suit', hairStyle: 'short', accessory: 'tie',
    cheeks: '#E8A080', eyeColor: '#3a6090',
  },
  market_researcher: {
    skin: '#D4A76A', hair: '#8B4513', shirt: '#5c3a1a', tie: null, pants: '#3a2510',
    style: 'blazer', hairStyle: 'curly', accessory: 'glasses',
    cheeks: '#C09060', eyeColor: '#6B4513',
  },
  product_strategist: {
    skin: '#FDDBB4', hair: '#7B3F9E', shirt: '#3a1a5c', tie: null, pants: '#1a0d2e',
    style: 'modern', hairStyle: 'styled', accessory: 'star',
    cheeks: '#F0B090', eyeColor: '#5B3080',
  },
  core_engineer: {
    skin: '#C68642', hair: '#1a1a2e', shirt: '#1a2a1a', tie: null, pants: '#0d1a0d',
    style: 'hoodie', hairStyle: 'buzz', accessory: 'headphones',
    cheeks: '#B07030', eyeColor: '#1a1a2e',
  },
  integration_engineer: {
    skin: '#E8BEA8', hair: '#D4980A', shirt: '#2a2a2a', tie: null, pants: '#1a1a1a',
    style: 'polo', hairStyle: 'hat', accessory: 'badge',
    cheeks: '#D09880', eyeColor: '#8B6914',
  },
  tester_compliance: {
    skin: '#B5784C', hair: '#2E4053', shirt: '#1a2a3a', tie: null, pants: '#0d1520',
    style: 'vest', hairStyle: 'long', accessory: 'shield',
    cheeks: '#A06838', eyeColor: '#2E4053',
  },
  sales_marketing: {
    skin: '#FDD2C1', hair: '#C0392B', shirt: '#5c1a2a', tie: null, pants: '#2a0d15',
    style: 'blouse', hairStyle: 'flowing', accessory: 'earrings',
    cheeks: '#F0A0A0', eyeColor: '#2E7D32',
  },
  fundraising_ops: {
    skin: '#8D5524', hair: '#1C1C1C', shirt: '#1a1a1a', tie: null, pants: '#0d0d0d',
    style: 'suit', hairStyle: 'fade', accessory: 'glasses',
    cheeks: '#7D4514', eyeColor: '#1C1C1C',
  },
}

function getBodySvg(agentId, color, size = 48) {
  const data = BODY_DATA[agentId]
  if (!data) {
    const r = size / 48
    return `<svg viewBox="0 0 48 80" width="${size}" height="${Math.round(size*80/48)}" xmlns="http://www.w3.org/2000/svg">
      <ellipse cx="24" cy="16" rx="12" ry="13" fill="#C68642"/>
      <circle cx="18" cy="14" r="2" fill="#333"/>
      <circle cx="30" cy="14" r="2" fill="#333"/>
      <rect x="8" y="32" width="32" height="22" rx="5" fill="#333"/>
      <rect x="14" y="54" width="8" height="18" rx="3" fill="#2a2a2a"/>
      <rect x="26" y="54" width="8" height="18" rx="3" fill="#2a2a2a"/>
    </svg>`
  }

  const w = size
  const h = Math.round(size * 80 / 48)
  const r = size / 48
  const cheeks = data.cheeks || data.skin
  const eyeColor = data.eyeColor || '#2a1a10'
  let svg = ''

  svg += drawHair(data, r)

  svg += `<ellipse cx="${24*r}" cy="${17*r}" rx="${13*r}" ry="${14*r}" fill="${data.skin}"/>`
  svg += `<ellipse cx="${24*r}" cy="${18*r}" rx="${12*r}" ry="${12*r}" fill="${data.skin}"/>`

  svg += `<ellipse cx="${15*r}" cy="${22*r}" rx="${3.5*r}" ry="${2.5*r}" fill="${cheeks}" opacity="0.25"/>`
  svg += `<ellipse cx="${33*r}" cy="${22*r}" rx="${3.5*r}" ry="${2.5*r}" fill="${cheeks}" opacity="0.25"/>`

  svg += `<rect x="${20*r}" y="${27*r}" width="${8*r}" height="${7*r}" rx="${3*r}" fill="${data.skin}"/>`

  if (data.accessory === 'glasses') {
    svg += `<rect x="${12.5*r}" y="${14*r}" width="${9*r}" height="${7*r}" rx="${2.5*r}" fill="none" stroke="#555" stroke-width="${1.2*r}"/>`
    svg += `<rect x="${26.5*r}" y="${14*r}" width="${9*r}" height="${7*r}" rx="${2.5*r}" fill="none" stroke="#555" stroke-width="${1.2*r}"/>`
    svg += `<line x1="${21.5*r}" y1="${17*r}" x2="${26.5*r}" y2="${17*r}" stroke="#555" stroke-width="${0.8*r}"/>`
    svg += `<line x1="${12.5*r}" y1="${16*r}" x2="${9*r}" y2="${15*r}" stroke="#555" stroke-width="${0.8*r}"/>`
    svg += `<line x1="${35.5*r}" y1="${16*r}" x2="${39*r}" y2="${15*r}" stroke="#555" stroke-width="${0.8*r}"/>`
  }

  svg += `<ellipse cx="${17*r}" cy="${17*r}" rx="${3.5*r}" ry="${3*r}" fill="white"/>`
  svg += `<ellipse cx="${31*r}" cy="${17*r}" rx="${3.5*r}" ry="${3*r}" fill="white"/>`
  svg += `<circle cx="${17.8*r}" cy="${17.5*r}" r="${2*r}" fill="${eyeColor}"/>`
  svg += `<circle cx="${31.8*r}" cy="${17.5*r}" r="${2*r}" fill="${eyeColor}"/>`
  svg += `<circle cx="${18.5*r}" cy="${16.8*r}" r="${0.8*r}" fill="white"/>`
  svg += `<circle cx="${32.5*r}" cy="${16.8*r}" r="${0.8*r}" fill="white"/>`
  svg += `<circle cx="${17.2*r}" cy="${18.2*r}" r="${0.4*r}" fill="white" opacity="0.5"/>`
  svg += `<circle cx="${31.2*r}" cy="${18.2*r}" r="${0.4*r}" fill="white" opacity="0.5"/>`

  svg += `<ellipse cx="${17*r}" cy="${13*r}" rx="${4*r}" ry="${0.8*r}" fill="${data.hair}" opacity="0.3"/>`
  svg += `<ellipse cx="${31*r}" cy="${13*r}" rx="${4*r}" ry="${0.8*r}" fill="${data.hair}" opacity="0.3"/>`

  svg += `<path d="M ${20*r} ${21*r} Q ${24*r} ${22.5*r} ${28*r} ${21*r}" stroke="#B07060" stroke-width="${0.8*r}" fill="none" stroke-linecap="round"/>`

  svg += `<path d="M ${21*r} ${24.5*r} Q ${24*r} ${27*r} ${27*r} ${24.5*r}" stroke="#D08080" stroke-width="${1.2*r}" fill="none" stroke-linecap="round"/>`

  svg += drawBody(data, r)

  svg += `<rect x="${14*r}" y="${54*r}" width="${8*r}" height="${18*r}" rx="${3*r}" fill="${data.pants}"/>`
  svg += `<rect x="${26*r}" y="${54*r}" width="${8*r}" height="${18*r}" rx="${3*r}" fill="${data.pants}"/>`

  svg += `<ellipse cx="${18*r}" cy="${73*r}" rx="${5*r}" ry="${2.5*r}" fill="#2a2a2a"/>`
  svg += `<ellipse cx="${30*r}" cy="${73*r}" rx="${5*r}" ry="${2.5*r}" fill="#2a2a2a"/>`

  if (data.accessory === 'headphones') {
    svg += `<path d="M ${8*r} ${12*r} Q ${8*r} ${1*r} ${24*r} ${1*r} Q ${40*r} ${1*r} ${40*r} ${12*r}" stroke="#555" stroke-width="${2.5*r}" fill="none"/>`
    svg += `<rect x="${4*r}" y="${10*r}" width="${7*r}" height="${9*r}" rx="${3.5*r}" fill="#3fb950" opacity="0.7"/>`
    svg += `<rect x="${37*r}" y="${10*r}" width="${7*r}" height="${9*r}" rx="${3.5*r}" fill="#3fb950" opacity="0.7"/>`
    svg += `<rect x="${5.5*r}" y="${12*r}" width="${4*r}" height="${5*r}" rx="${2*r}" fill="#2d8a4e" opacity="0.4"/>`
    svg += `<rect x="${38.5*r}" y="${12*r}" width="${4*r}" height="${5*r}" rx="${2*r}" fill="#2d8a4e" opacity="0.4"/>`
  }
  if (data.accessory === 'star') {
    svg += `<path d="M ${38*r} ${6*r} L ${39.5*r} ${9*r} L ${43*r} ${9.5*r} L ${40.5*r} ${11.5*r} L ${41.5*r} ${15*r} L ${38*r} ${13*r} L ${34.5*r} ${15*r} L ${35.5*r} ${11.5*r} L ${33*r} ${9.5*r} L ${36.5*r} ${9*r} Z" fill="#FFD700" opacity="0.9"/>`
    svg += `<circle cx="${38*r}" cy="${11*r}" r="${1.5*r}" fill="#FFF8DC" opacity="0.4"/>`
  }
  if (data.accessory === 'earrings') {
    svg += `<circle cx="${8*r}" cy="${22*r}" r="${2*r}" fill="#FFD700" opacity="0.8"/>`
    svg += `<circle cx="${8*r}" cy="${22*r}" r="${1*r}" fill="#FFF8DC" opacity="0.4"/>`
    svg += `<circle cx="${40*r}" cy="${22*r}" r="${2*r}" fill="#FFD700" opacity="0.8"/>`
    svg += `<circle cx="${40*r}" cy="${22*r}" r="${1*r}" fill="#FFF8DC" opacity="0.4"/>`
  }
  if (data.accessory === 'badge') {
    svg += `<rect x="${9*r}" y="${37*r}" width="${7*r}" height="${5*r}" rx="${1.5*r}" fill="#79c0ff" opacity="0.6"/>`
    svg += `<circle cx="${12.5*r}" cy="${39.5*r}" r="${1*r}" fill="white" opacity="0.4"/>`
  }
  if (data.accessory === 'shield') {
    svg += `<path d="M ${38*r} ${36*r} L ${43*r} ${38*r} L ${43*r} ${42*r} Q ${43*r} ${46*r} ${38*r} ${48*r} Q ${33*r} ${46*r} ${33*r} ${42*r} L ${33*r} ${38*r} Z" fill="#3fb950" opacity="0.4" stroke="#3fb950" stroke-width="${0.5*r}"/>`
    svg += `<path d="M ${36*r} ${42*r} L ${38*r} ${44*r} L ${41*r} ${40*r}" stroke="white" stroke-width="${1*r}" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="0.6"/>`
  }

  return `<svg viewBox="0 0 48 80" width="${w}" height="${h}" xmlns="http://www.w3.org/2000/svg">${svg}</svg>`
}

function drawHair(data, r) {
  let svg = ''
  switch (data.hairStyle) {
    case 'short':
      svg += `<path d="M ${7*r} ${14*r} Q ${24*r} ${-2*r} ${41*r} ${14*r} Q ${38*r} ${6*r} ${24*r} ${3*r} Q ${10*r} ${6*r} ${7*r} ${14*r} Z" fill="${data.hair}"/>`
      svg += `<rect x="${13*r}" y="${3*r}" width="${22*r}" height="${9*r}" rx="${3*r}" fill="${data.hair}"/>`
      svg += `<path d="M ${16*r} ${4*r} Q ${24*r} ${1*r} ${32*r} ${4*r}" stroke="${data.hair}" stroke-width="${3*r}" fill="none" opacity="0.6"/>`
      break
    case 'curly':
      svg += `<path d="M ${7*r} ${12*r} Q ${3*r} ${28*r} ${6*r} ${35*r} Q ${4*r} ${38*r} ${8*r} ${40*r}" stroke="${data.hair}" stroke-width="${7*r}" fill="none" stroke-linecap="round"/>`
      svg += `<path d="M ${41*r} ${12*r} Q ${45*r} ${28*r} ${42*r} ${35*r} Q ${44*r} ${38*r} ${40*r} ${40*r}" stroke="${data.hair}" stroke-width="${7*r}" fill="none" stroke-linecap="round"/>`
      svg += `<path d="M ${7*r} ${10*r} Q ${24*r} ${-4*r} ${41*r} ${10*r} L ${41*r} ${20*r} Q ${24*r} ${10*r} ${7*r} ${20*r} Z" fill="${data.hair}"/>`
      svg += `<circle cx="${9*r}" cy="${18*r}" r="${3*r}" fill="${data.hair}" opacity="0.7"/>`
      svg += `<circle cx="${39*r}" cy="${18*r}" r="${3*r}" fill="${data.hair}" opacity="0.7"/>`
      break
    case 'styled':
      svg += `<path d="M ${6*r} ${12*r} Q ${2*r} ${5*r} ${8*r} ${1*r} Q ${14*r} ${-3*r} ${20*r} ${1*r} Q ${24*r} ${-3*r} ${28*r} ${1*r} Q ${34*r} ${-3*r} ${38*r} ${1*r} Q ${44*r} ${5*r} ${42*r} ${12*r}" fill="${data.hair}"/>`
      svg += `<path d="M ${14*r} ${3*r} Q ${20*r} ${-1*r} ${26*r} ${2*r}" stroke="${data.hair}" stroke-width="${4*r}" fill="none" opacity="0.5"/>`
      break
    case 'buzz':
      svg += `<path d="M ${8*r} ${14*r} Q ${24*r} ${1*r} ${40*r} ${14*r} L ${40*r} ${10*r} Q ${24*r} ${3*r} ${8*r} ${10*r} Z" fill="${data.hair}"/>`
      svg += `<ellipse cx="${24*r}" cy="${7*r}" rx="${12*r}" ry="${5*r}" fill="${data.hair}" opacity="0.5"/>`
      break
    case 'hat':
      svg += `<path d="M ${5*r} ${10*r} Q ${24*r} ${-3*r} ${43*r} ${10*r} L ${43*r} ${14*r} L ${5*r} ${14*r} Z" fill="#2a2a2a"/>`
      svg += `<path d="M ${2*r} ${12*r} Q ${24*r} ${3*r} ${46*r} ${12*r} L ${46*r} ${16*r} L ${2*r} ${16*r} Z" fill="#1a1a1a"/>`
      svg += `<path d="M ${5*r} ${14*r} Q ${24*r} ${6*r} ${43*r} ${14*r}" stroke="${data.hair}" stroke-width="${3*r}" fill="none"/>`
      svg += `<rect x="${16*r}" y="${5*r}" width="${16*r}" height="${2*r}" rx="${1*r}" fill="rgba(255,255,255,0.08)"/>`
      break
    case 'long':
      svg += `<path d="M ${7*r} ${14*r} Q ${24*r} ${-3*r} ${41*r} ${14*r} L ${42*r} ${32*r} Q ${38*r} ${36*r} ${34*r} ${33*r} Q ${24*r} ${39*r} ${14*r} ${33*r} Q ${10*r} ${36*r} ${6*r} ${32*r} Z" fill="${data.hair}"/>`
      svg += `<ellipse cx="${24*r}" cy="${7*r}" rx="${15*r}" ry="${8*r}" fill="${data.hair}"/>`
      svg += `<path d="M ${10*r} ${20*r} Q ${8*r} ${28*r} ${9*r} ${32*r}" stroke="${data.hair}" stroke-width="${3*r}" fill="none" opacity="0.4"/>`
      break
    case 'flowing':
      svg += `<path d="M ${6*r} ${10*r} Q ${-2*r} ${4*r} ${4*r} ${-1*r} Q ${12*r} ${-5*r} ${24*r} ${-1*r} Q ${36*r} ${-5*r} ${44*r} ${-1*r} Q ${50*r} ${4*r} ${42*r} ${10*r}" fill="${data.hair}"/>`
      svg += `<path d="M ${6*r} ${10*r} Q ${3*r} ${20*r} ${5*r} ${28*r} Q ${4*r} ${32*r} ${7*r} ${34*r}" stroke="${data.hair}" stroke-width="${8*r}" fill="none" stroke-linecap="round"/>`
      svg += `<path d="M ${42*r} ${10*r} Q ${44*r} ${18*r} ${42*r} ${24*r}" stroke="${data.hair}" stroke-width="${5*r}" fill="none" stroke-linecap="round" opacity="0.6"/>`
      break
    case 'fade':
      svg += `<ellipse cx="${24*r}" cy="${7*r}" rx="${15*r}" ry="${8*r}" fill="${data.hair}"/>`
      svg += `<rect x="${10*r}" y="${5*r}" width="${28*r}" height="${7*r}" rx="${3*r}" fill="${data.hair}" opacity="0.8"/>`
      svg += `<path d="M ${12*r} ${12*r} L ${12*r} ${16*r}" stroke="${data.hair}" stroke-width="${2*r}" opacity="0.3"/>`
      svg += `<path d="M ${36*r} ${12*r} L ${36*r} ${16*r}" stroke="${data.hair}" stroke-width="${2*r}" opacity="0.3"/>`
      break
  }
  return svg
}

function drawBody(data, r) {
  let svg = ''
  const skinShadow = data.skin + '88'
  switch (data.style) {
    case 'suit':
      svg += `<rect x="${8*r}" y="${32*r}" width="${32*r}" height="${24*r}" rx="${5*r}" fill="${data.shirt}"/>`
      svg += `<rect x="${8*r}" y="${32*r}" width="${32*r}" height="${24*r}" rx="${5*r}" fill="rgba(0,0,0,0.15)"/>`
      svg += `<path d="M ${16*r} ${32*r} L ${13*r} ${40*r} L ${22*r} ${40*r} L ${24*r} ${32*r}" fill="rgba(255,255,255,0.06)"/>`
      svg += `<path d="M ${32*r} ${32*r} L ${35*r} ${40*r} L ${26*r} ${40*r} L ${24*r} ${32*r}" fill="rgba(255,255,255,0.06)"/>`
      if (data.tie) {
        svg += `<path d="M ${22.5*r} ${33*r} L ${24*r} ${47*r} L ${25.5*r} ${33*r} L ${24*r} ${31*r} Z" fill="${data.tie}" opacity="0.85"/>`
        svg += `<path d="M ${23*r} ${33*r} L ${24*r} ${36*r} L ${25*r} ${33*r}" fill="rgba(255,255,255,0.1)"/>`
      }
      svg += `<line x1="${24*r}" y1="${32*r}" x2="${24*r}" y2="${50*r}" stroke="rgba(255,255,255,0.04)" stroke-width="${1*r}"/>`
      svg += `<circle cx="${20*r}" cy="${37*r}" r="${1*r}" fill="rgba(255,255,255,0.15)"/>`
      svg += `<circle cx="${20*r}" cy="${43*r}" r="${1*r}" fill="rgba(255,255,255,0.15)"/>`
      svg += `<rect x="${4*r}" y="${34*r}" width="${6*r}" height="${16*r}" rx="${3*r}" fill="${data.shirt}"/>`
      svg += `<rect x="${38*r}" y="${34*r}" width="${6*r}" height="${16*r}" rx="${3*r}" fill="${data.shirt}"/>`
      svg += `<ellipse cx="${7*r}" cy="${52*r}" rx="${3.5*r}" ry="${3.5*r}" fill="${data.skin}"/>`
      svg += `<ellipse cx="${41*r}" cy="${52*r}" rx="${3.5*r}" ry="${3.5*r}" fill="${data.skin}"/>`
      break
    case 'blazer':
      svg += `<rect x="${8*r}" y="${32*r}" width="${32*r}" height="${24*r}" rx="${5*r}" fill="${data.shirt}"/>`
      svg += `<path d="M ${14*r} ${32*r} L ${12*r} ${38*r} L ${21*r} ${38*r} L ${23*r} ${32*r}" fill="rgba(255,255,255,0.07)"/>`
      svg += `<path d="M ${34*r} ${32*r} L ${36*r} ${38*r} L ${27*r} ${38*r} L ${25*r} ${32*r}" fill="rgba(255,255,255,0.07)"/>`
      svg += `<rect x="${21*r}" y="${33*r}" width="${6*r}" height="${10*r}" rx="${2*r}" fill="rgba(255,255,255,0.04)"/>`
      svg += `<rect x="${4*r}" y="${34*r}" width="${6*r}" height="${16*r}" rx="${3*r}" fill="${data.shirt}"/>`
      svg += `<rect x="${38*r}" y="${34*r}" width="${6*r}" height="${16*r}" rx="${3*r}" fill="${data.shirt}"/>`
      svg += `<ellipse cx="${7*r}" cy="${52*r}" rx="${3.5*r}" ry="${3.5*r}" fill="${data.skin}"/>`
      svg += `<ellipse cx="${41*r}" cy="${52*r}" rx="${3.5*r}" ry="${3.5*r}" fill="${data.skin}"/>`
      break
    case 'modern':
      svg += `<rect x="${8*r}" y="${32*r}" width="${32*r}" height="${24*r}" rx="${5*r}" fill="${data.shirt}"/>`
      svg += `<path d="M ${18*r} ${32*r} Q ${24*r} ${37*r} ${30*r} ${32*r}" fill="rgba(255,255,255,0.06)"/>`
      svg += `<circle cx="${15*r}" cy="${40*r}" r="${1.5*r}" fill="#FFD700" opacity="0.35"/>`
      svg += `<circle cx="${15*r}" cy="${46*r}" r="${1.2*r}" fill="#FFD700" opacity="0.25"/>`
      svg += `<rect x="${4*r}" y="${34*r}" width="${6*r}" height="${16*r}" rx="${3*r}" fill="${data.shirt}"/>`
      svg += `<rect x="${38*r}" y="${34*r}" width="${6*r}" height="${16*r}" rx="${3*r}" fill="${data.shirt}"/>`
      svg += `<ellipse cx="${7*r}" cy="${52*r}" rx="${3.5*r}" ry="${3.5*r}" fill="${data.skin}"/>`
      svg += `<ellipse cx="${41*r}" cy="${52*r}" rx="${3.5*r}" ry="${3.5*r}" fill="${data.skin}"/>`
      break
    case 'hoodie':
      svg += `<rect x="${8*r}" y="${32*r}" width="${32*r}" height="${24*r}" rx="${5*r}" fill="${data.shirt}"/>`
      svg += `<path d="M ${17*r} ${30*r} Q ${15*r} ${35*r} ${17*r} ${39*r} Q ${24*r} ${44*r} ${31*r} ${39*r} Q ${33*r} ${35*r} ${31*r} ${30*r}" fill="${data.shirt}" stroke="rgba(63,185,80,0.35)" stroke-width="${1*r}"/>`
      svg += `<line x1="${20*r}" y1="${40*r}" x2="${24*r}" y2="${49*r}" stroke="rgba(63,185,80,0.2)" stroke-width="${1*r}" stroke-linecap="round"/>`
      svg += `<line x1="${28*r}" y1="${40*r}" x2="${24*r}" y2="${49*r}" stroke="rgba(63,185,80,0.2)" stroke-width="${1*r}" stroke-linecap="round"/>`
      svg += `<rect x="${19*r}" y="${42*r}" width="${10*r}" height="${6*r}" rx="${2*r}" fill="rgba(63,185,80,0.08)"/>`
      svg += `<rect x="${4*r}" y="${34*r}" width="${6*r}" height="${16*r}" rx="${3*r}" fill="${data.shirt}"/>`
      svg += `<rect x="${38*r}" y="${34*r}" width="${6*r}" height="${16*r}" rx="${3*r}" fill="${data.shirt}"/>`
      svg += `<ellipse cx="${7*r}" cy="${52*r}" rx="${3.5*r}" ry="${3.5*r}" fill="${data.skin}"/>`
      svg += `<ellipse cx="${41*r}" cy="${52*r}" rx="${3.5*r}" ry="${3.5*r}" fill="${data.skin}"/>`
      break
    case 'polo':
      svg += `<rect x="${8*r}" y="${32*r}" width="${32*r}" height="${24*r}" rx="${5*r}" fill="${data.shirt}"/>`
      svg += `<path d="M ${19*r} ${30*r} L ${19*r} ${37*r} Q ${24*r} ${39*r} ${29*r} ${37*r} L ${29*r} ${30*r}" fill="none" stroke="rgba(255,255,255,0.1)" stroke-width="${1*r}"/>`
      svg += `<circle cx="${24*r}" cy="${34*r}" r="${1*r}" fill="rgba(255,255,255,0.12)"/>`
      svg += `<circle cx="${24*r}" cy="${37*r}" r="${1*r}" fill="rgba(255,255,255,0.08)"/>`
      svg += `<rect x="${4*r}" y="${34*r}" width="${6*r}" height="${14*r}" rx="${3*r}" fill="${data.shirt}"/>`
      svg += `<rect x="${38*r}" y="${34*r}" width="${6*r}" height="${14*r}" rx="${3*r}" fill="${data.shirt}"/>`
      svg += `<ellipse cx="${7*r}" cy="${50*r}" rx="${3.5*r}" ry="${3.5*r}" fill="${data.skin}"/>`
      svg += `<ellipse cx="${41*r}" cy="${50*r}" rx="${3.5*r}" ry="${3.5*r}" fill="${data.skin}"/>`
      break
    case 'vest':
      svg += `<rect x="${8*r}" y="${32*r}" width="${32*r}" height="${24*r}" rx="${5*r}" fill="#253545"/>`
      svg += `<rect x="${12*r}" y="${32*r}" width="${24*r}" height="${24*r}" rx="${3*r}" fill="${data.shirt}"/>`
      svg += `<path d="M ${14*r} ${32*r} L ${12*r} ${37*r} L ${20*r} ${37*r} L ${22*r} ${32*r} Z" fill="rgba(255,255,255,0.04)"/>`
      svg += `<rect x="${22*r}" y="${34*r}" width="${4*r}" height="${8*r}" rx="${1*r}" fill="rgba(255,255,255,0.03)"/>`
      svg += `<rect x="${4*r}" y="${34*r}" width="${6*r}" height="${16*r}" rx="${3*r}" fill="#253545"/>`
      svg += `<rect x="${38*r}" y="${34*r}" width="${6*r}" height="${16*r}" rx="${3*r}" fill="#253545"/>`
      svg += `<ellipse cx="${7*r}" cy="${52*r}" rx="${3.5*r}" ry="${3.5*r}" fill="${data.skin}"/>`
      svg += `<ellipse cx="${41*r}" cy="${52*r}" rx="${3.5*r}" ry="${3.5*r}" fill="${data.skin}"/>`
      break
    case 'blouse':
      svg += `<rect x="${8*r}" y="${32*r}" width="${32*r}" height="${24*r}" rx="${5*r}" fill="${data.shirt}"/>`
      svg += `<path d="M ${18*r} ${30*r} Q ${13*r} ${35*r} ${15*r} ${40*r}" stroke="rgba(255,255,255,0.08)" stroke-width="${0.8*r}" fill="none"/>`
      svg += `<path d="M ${30*r} ${30*r} Q ${35*r} ${35*r} ${33*r} ${40*r}" stroke="rgba(255,255,255,0.08)" stroke-width="${0.8*r}" fill="none"/>`
      svg += `<path d="M ${20*r} ${32*r} Q ${24*r} ${35*r} ${28*r} ${32*r}" fill="rgba(255,255,255,0.04)"/>`
      svg += `<rect x="${4*r}" y="${34*r}" width="${6*r}" height="${16*r}" rx="${3*r}" fill="${data.shirt}"/>`
      svg += `<rect x="${38*r}" y="${34*r}" width="${6*r}" height="${16*r}" rx="${3*r}" fill="${data.shirt}"/>`
      svg += `<ellipse cx="${7*r}" cy="${52*r}" rx="${3.5*r}" ry="${3.5*r}" fill="${data.skin}"/>`
      svg += `<ellipse cx="${41*r}" cy="${52*r}" rx="${3.5*r}" ry="${3.5*r}" fill="${data.skin}"/>`
      break
    default:
      svg += `<rect x="${8*r}" y="${32*r}" width="${32*r}" height="${24*r}" rx="${5*r}" fill="${data.shirt}"/>`
      svg += `<rect x="${4*r}" y="${34*r}" width="${6*r}" height="${16*r}" rx="${3*r}" fill="${data.shirt}"/>`
      svg += `<rect x="${38*r}" y="${34*r}" width="${6*r}" height="${16*r}" rx="${3*r}" fill="${data.shirt}"/>`
      svg += `<ellipse cx="${7*r}" cy="${52*r}" rx="${3.5*r}" ry="${3.5*r}" fill="${data.skin}"/>`
      svg += `<ellipse cx="${41*r}" cy="${52*r}" rx="${3.5*r}" ry="${3.5*r}" fill="${data.skin}"/>`
  }
  return svg
}

function initWalkers(agents) {
  walkers.splice(0)
  agents.forEach((agent, idx) => {
    const pos = OFFICE_POSITIONS[idx] || OFFICE_POSITIONS[0]
    const isConf = isConferencePhase.value
    const seat = CONF_SEATS[idx]
    const startX = isConf && seat ? seat.x - 24 : pos.deskX - 24
    const startY = isConf && seat ? seat.y - 44 : pos.deskY - 44

    walkers.push({
      id: agent.id, color: agent.color,
      shortName: agent.name.split('—')[0].trim(),
      role: agent.role, description: agent.description || '',
      avatar: agent.avatar,
      x: startX, y: startY,
      homeX: pos.deskX - 24, homeY: pos.deskY - 44,
      confX: seat ? seat.x - 24 : pos.deskX - 24,
      confY: seat ? seat.y - 44 : pos.deskY - 44,
      doorX: pos.doorX - 24, doorY: pos.doorY - 44,
      homeIdx: idx, state: isConf ? 'seated' : 'idle',
      bubble: null, bubbleType: 'normal', thinking: false, walkMs: 2500,
    })
  })
}

function moveToConferenceTable() {
  walkers.forEach((walker) => {
    if (walker.state === 'walking') return
    walker.state = 'walking'
    walker.walkMs = 1500
    walker.x = walker.confX
    walker.y = walker.confY
    const t = setTimeout(() => { walker.state = 'seated' }, 1600)
    walkSchedulers.push(t)
  })
}

function moveToDesks() {
  walkers.forEach((walker) => {
    if (walker.state === 'walking') return
    walker.state = 'walking'
    walker.walkMs = 1500
    walker.x = walker.homeX
    walker.y = walker.homeY
    const t = setTimeout(() => { walker.state = 'idle' }, 1600)
    walkSchedulers.push(t)
  })
}

watch(isConferencePhase, (newVal, oldVal) => {
  if (newVal && !oldVal) {
    clearAllSchedulers()
    moveToConferenceTable()
  } else if (!newVal && oldVal) {
    moveToDesks()
    const t = setTimeout(() => scheduleAllWalks(), 2000)
    walkSchedulers.push(t)
  }
})

function scheduleAllWalks() {
  if (isConferencePhase.value) return
  clearAllSchedulers()
  walkers.forEach((walker, i) => {
    const delay = 2000 + i * 1200 + Math.random() * 3000
    const t = setTimeout(() => walkLoop(walker.id), delay)
    walkSchedulers.push(t)
  })
}

function walkWithWaypoints(walker, targetX, targetY, targetIdx, callback) {
  const myIdx = walker.homeIdx
  const myPos = OFFICE_POSITIONS[myIdx]
  const isTopRoom = myIdx < 4
  const isTargetTopRoom = targetIdx < 4
  const myDoorX = myPos.doorX - 24
  const myDoorY = myPos.doorY - 44
  const myHallwayY = isTopRoom ? HALLWAY_Y_TOP - 44 : HALLWAY_Y_BOT - 44

  const waypoints = []

  if (walker.state === 'idle' || walker.state === 'seated') {
    waypoints.push({ x: myDoorX, y: myDoorY, ms: 600 })
  }

  waypoints.push({ x: myDoorX, y: myHallwayY, ms: 400 })

  if (isTopRoom !== isTargetTopRoom) {
    const sideX = myIdx % 4 < 2 ? 10 : 770
    waypoints.push({ x: sideX, y: myHallwayY, ms: 400 + Math.abs(myDoorX - sideX) * 0.4 })
    const targetHallwayY = isTargetTopRoom ? HALLWAY_Y_TOP - 44 : HALLWAY_Y_BOT - 44
    waypoints.push({ x: sideX, y: targetHallwayY, ms: 600 })
    waypoints.push({ x: targetX, y: targetHallwayY, ms: 400 + Math.abs(targetX - sideX) * 0.4 })
  } else {
    waypoints.push({ x: targetX, y: myHallwayY, ms: 500 + Math.abs(targetX - myDoorX) * 0.5 })
  }

  waypoints.push({ x: targetX, y: targetY, ms: 400 })

  let totalDelay = 0
  walker.state = 'walking'

  waypoints.forEach((wp) => {
    const ms = wp.ms
    const t = setTimeout(() => {
      walker.walkMs = ms
      walker.x = wp.x
      walker.y = wp.y
    }, totalDelay)
    walkSchedulers.push(t)
    totalDelay += ms + 50
  })

  walker.walkMs = waypoints[0]?.ms || 600

  const tCb = setTimeout(callback, totalDelay)
  walkSchedulers.push(tCb)
  return totalDelay
}

function walkHome(walker, callback) {
  const myIdx = walker.homeIdx
  const myPos = OFFICE_POSITIONS[myIdx]
  const isTopRoom = myIdx < 4
  const myDoorX = myPos.doorX - 24
  const myDoorY = myPos.doorY - 44
  const myHallwayY = isTopRoom ? HALLWAY_Y_TOP - 44 : HALLWAY_Y_BOT - 44

  const waypoints = [
    { x: walker.x, y: myHallwayY, ms: 400 },
    { x: myDoorX, y: myHallwayY, ms: 500 + Math.abs(walker.x - myDoorX) * 0.5 },
    { x: myDoorX, y: myDoorY, ms: 400 },
    { x: walker.homeX, y: walker.homeY, ms: 500 },
  ]

  let totalDelay = 0
  walker.state = 'walking'

  waypoints.forEach((wp) => {
    const ms = wp.ms
    const t = setTimeout(() => {
      walker.walkMs = ms
      walker.x = wp.x
      walker.y = wp.y
    }, totalDelay)
    walkSchedulers.push(t)
    totalDelay += ms + 50
  })

  walker.walkMs = waypoints[0]?.ms || 400

  const tCb = setTimeout(callback, totalDelay)
  walkSchedulers.push(tCb)
  return totalDelay
}

function walkLoop(agentId) {
  if (isConferencePhase.value) return
  const walker = walkers.find(w => w.id === agentId)
  if (!walker) return

  const others = walkers.filter(w => w.id !== agentId && (w.state === 'idle'))
  if (others.length === 0) {
    const t = setTimeout(() => walkLoop(agentId), 4000 + Math.random() * 6000)
    walkSchedulers.push(t)
    return
  }
  const target = others[Math.floor(Math.random() * others.length)]
  const tIdx = target.homeIdx
  const targetPos = OFFICE_POSITIONS[tIdx]
  const targetDoorX = targetPos.doorX - 24
  const targetDoorY = targetPos.doorY - 44

  walkWithWaypoints(walker, targetDoorX, targetDoorY + 20, tIdx, () => {
    walker.state = 'talking'
    const walkerMsg = getAgentBubble(walker.id)
    walker.bubble = walkerMsg
    walker.bubbleType = getBubbleTypeFromContent(walkerMsg)

    const t2 = setTimeout(() => {
      const targetMsg = getAgentBubble(target.id)
      target.bubble = targetMsg
      target.bubbleType = getBubbleTypeFromContent(targetMsg)
    }, 700 + Math.random() * 400)
    walkSchedulers.push(t2)

    const talkDuration = 2500 + Math.random() * 2500
    const t3 = setTimeout(() => {
      walker.bubble = null
      target.bubble = null
      walkHome(walker, () => {
        walker.state = 'idle'
        const t5 = setTimeout(() => walkLoop(agentId), 5000 + Math.random() * 9000)
        walkSchedulers.push(t5)
      })
    }, talkDuration)
    walkSchedulers.push(t3)
  })
}

function clearAllSchedulers() {
  walkSchedulers.forEach(t => clearTimeout(t))
  walkSchedulers = []
}

function zoomIn() { zoom.value = Math.min(zoom.value + 0.1, 2) }
function zoomOut() { zoom.value = Math.max(zoom.value - 0.1, 0.35) }
function resetZoom() { zoom.value = 0.75 }
function onWheel(e) { e.deltaY < 0 ? zoomIn() : zoomOut() }

function scrollLogToBottom() {
  nextTick(() => {
    if (logContainer.value) logContainer.value.scrollTop = logContainer.value.scrollHeight
  })
}

watch(() => messages.value.length, (newLen) => {
  if (newLen > prevMsgCount) { prevMsgCount = newLen; scrollLogToBottom() }
})

async function tickMission() {
  if (!props.missionId || mission.value?.status !== 'executing') return
  try {
    const res = await fetch(`/api/missions/${props.missionId}/tick`, { method: 'POST' })
    if (res.ok) {
      const data = await res.json()
      if (!data.skipped && data.messages?.length) {
        const existingIds = new Set(messages.value.map(m => m.id))
        const newMsgs = data.messages.filter(m => !existingIds.has(m.id))
        if (newMsgs.length) messages.value = [...messages.value, ...newMsgs]
      }
    }
  } catch { /* silent */ }
}

onMounted(async () => {
  await loadTeam()
  if (props.missionId) {
    await loadMission()
    pollInterval = setInterval(loadMission, 6000)
    tickInterval = setInterval(tickMission, 30000)
    initialTickTimeout = setTimeout(tickMission, 3000)
  }
  if (!isConferencePhase.value) {
    scheduleAllWalks()
  }
  scrollLogToBottom()
})

onUnmounted(() => {
  clearAllSchedulers()
  if (pollInterval) clearInterval(pollInterval)
  if (tickInterval) clearInterval(tickInterval)
  if (initialTickTimeout) clearTimeout(initialTickTimeout)
})

async function loadTeam() {
  try {
    const res = await fetch('/api/wallet/team/agents')
    if (res.ok) { const data = await res.json(); teamAgents.value = data.agents || []; initWalkers(teamAgents.value) }
  } catch { /* silent */ }
}

async function loadMission() {
  if (!props.missionId) return
  try {
    const [mRes, msgRes] = await Promise.all([
      fetch(`/api/missions/${props.missionId}`),
      fetch(`/api/missions/${props.missionId}/messages`)
    ])
    if (mRes.ok) mission.value = await mRes.json()
    if (msgRes.ok) { const data = await msgRes.json(); messages.value = data.messages || [] }
  } catch { /* silent */ }
}
</script>

<style scoped>
.office-split {
  display: flex;
  background: #0c1018;
  overflow: hidden;
  font-family: 'Inter', -apple-system, sans-serif;
  border-radius: 16px;
}
.scene-column {
  flex: 1 1 60%; min-width: 0; display: flex; flex-direction: column; position: relative;
  border-right: 1px solid rgba(255,255,255,0.06);
}
.log-column {
  flex: 0 0 340px; display: flex; flex-direction: column; background: rgba(10,14,20,0.97); min-width: 280px; max-width: 420px;
}
@media (max-width: 900px) {
  .office-split { flex-direction: column; }
  .scene-column { border-right: none; border-bottom: 1px solid rgba(255,255,255,0.06); max-height: 55vh; }
  .log-column { flex: 1; max-width: 100%; }
}

.embed-controls {
  display: flex; align-items: center; justify-content: space-between;
  padding: 8px 14px; border-bottom: 1px solid rgba(255,255,255,0.06); flex-shrink: 0;
  background: linear-gradient(90deg, rgba(240,136,62,0.04), transparent);
}
.hq-badge { font-size: 11px; font-weight: 800; letter-spacing: 2px; color: #f0883e; margin-right: 12px; }
.scene-info { font-size: 12px; color: #484f58; display: flex; align-items: center; gap: 4px; }
.agent-count { color: #8b949e; }
.walk-count { color: #3fb950; }
.phase-label { color: #ffa657; font-weight: 600; font-size: 11px; }

.zoom-controls { display: flex; gap: 4px; }
.zoom-btn {
  width: 26px; height: 26px; border-radius: 7px;
  background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.08);
  color: #c9d1d9; cursor: pointer; font-size: 13px;
  display: flex; align-items: center; justify-content: center; transition: all 0.2s;
}
.zoom-btn:hover { background: rgba(255,255,255,0.1); }

.office3d-viewport {
  flex: 1; overflow: auto; display: flex; align-items: center; justify-content: center;
  padding: 50px 16px 16px;
  background: radial-gradient(ellipse at 50% 35%, #1a2435 0%, #111925 35%, #0c1018 70%);
  perspective: 1400px; perspective-origin: 50% 20%;
}
.office3d-scene {
  width: 810px; height: 800px; position: relative; flex-shrink: 0;
  transition: transform 0.35s ease; transform-style: preserve-3d;
}

.floor-base {
  position: absolute; inset: -20px; z-index: 0; pointer-events: none;
  transform: translateZ(0);
  background: radial-gradient(ellipse at 50% 45%, rgba(30,38,55,0.6) 0%, rgba(12,16,24,0.95) 70%);
}
.floor-grid {
  display: grid; grid-template-columns: repeat(16, 1fr); grid-template-rows: repeat(12, 1fr);
  width: 100%; height: 100%;
}
.floor-cell {
  border: 1px solid rgba(100,140,200,0.06);
  background: rgba(80,120,180,0.015);
  transition: background 0.5s;
}
.floor-cell:nth-child(even) { background: rgba(80,120,180,0.03); }
.floor-cell:nth-child(3n) { background: rgba(100,140,200,0.02); }

.hallway-h {
  position: absolute; left: 20px; right: 20px; height: 60px;
  background: linear-gradient(90deg, rgba(240,136,62,0.02), rgba(200,190,170,0.04), rgba(240,136,62,0.02));
  border-top: 1px solid rgba(200,200,200,0.06);
  border-bottom: 1px solid rgba(200,200,200,0.06);
  box-shadow: inset 0 0 30px rgba(240,136,62,0.02);
}
.top-hallway { top: 254px; }
.bottom-hallway { top: 490px; }
.hallway-v {
  position: absolute; top: 50px; bottom: 50px; width: 40px;
  background: linear-gradient(180deg, rgba(200,190,170,0.01), rgba(200,190,170,0.04), rgba(200,190,170,0.01));
  border-left: 1px solid rgba(200,200,200,0.04);
  border-right: 1px solid rgba(200,200,200,0.04);
}
.left-hallway { left: 0; }
.right-hallway { right: 0; }

.hq-banner {
  position: absolute; left: 50%; top: -8px; transform: translateX(-50%) translateZ(40px);
  z-index: 20;
}
.hq-banner-bg {
  background: linear-gradient(135deg, #1a2438, #0f1623);
  border: 2px solid rgba(240,136,62,0.35);
  border-radius: 12px;
  padding: 8px 28px;
  display: flex; align-items: center; gap: 12px;
  box-shadow: 0 8px 30px rgba(0,0,0,0.6), 0 0 30px rgba(240,136,62,0.1), inset 0 1px 0 rgba(255,255,255,0.05);
}
.hq-logo { width: 22px; height: 22px; }
.hq-banner-text {
  font-size: 16px; font-weight: 800; letter-spacing: 1px; color: #e6edf3;
  text-shadow: 0 0 10px rgba(240,136,62,0.2);
}

.outer-walls {
  position: absolute; inset: 0; z-index: 1; pointer-events: none;
  transform: translateZ(12px); transform-style: preserve-3d;
}
.wall-top {
  position: absolute; top: 12px; left: 10px; right: 10px; height: 3px;
  background: #2a2e38; border-radius: 2px;
  box-shadow: 0 -6px 0 #1a1e28;
}
.wall-left {
  position: absolute; top: 12px; bottom: 12px; left: 10px; width: 3px;
  background: #2a2e38; border-radius: 2px;
}
.wall-right {
  position: absolute; top: 12px; bottom: 12px; right: 10px; width: 3px;
  background: #2a2e38; border-radius: 2px;
}
.wall-bottom {
  position: absolute; bottom: 12px; left: 10px; right: 10px; height: 3px;
  background: #2a2e38; border-radius: 2px;
}

.room {
  position: absolute; z-index: 2; overflow: visible;
  transform: translateZ(16px); transform-style: preserve-3d;
  transition: all 0.3s;
}
.room::after {
  content: '';
  position: absolute; left: 0; right: 0; bottom: -16px;
  height: 16px;
  background: linear-gradient(180deg, rgba(30,35,45,0.9), rgba(15,18,25,0.95));
  border-radius: 0 0 4px 4px;
  transform: rotateX(-90deg); transform-origin: top center;
}

.dept-room {
  width: 178px; height: 200px; cursor: pointer;
  background: linear-gradient(180deg, rgba(25,30,42,0.97) 0%, rgba(18,22,32,0.98) 100%);
  border: 2px solid #2a2e38;
  border-radius: 6px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.3), inset 0 1px 0 rgba(255,255,255,0.03);
}
.dept-room:hover { transform: translateZ(20px); border-color: var(--dept-color); box-shadow: 0 6px 20px rgba(0,0,0,0.4), 0 0 15px var(--dept-glow); }
.dept-room.active {
  box-shadow: 0 0 25px var(--dept-glow), 0 8px 24px rgba(0,0,0,0.4), inset 0 0 20px rgba(255,255,255,0.01);
  border-color: var(--dept-color);
}
.dept-room.focused { border-color: var(--dept-color); box-shadow: 0 0 35px var(--dept-glow), 0 8px 24px rgba(0,0,0,0.4); }

.room-back-wall {
  position: absolute; top: 0; left: 0; right: 0; height: 32px;
  border-radius: 2px 2px 0 0;
  display: flex; align-items: center; justify-content: center;
}
.wall-dept-label {
  font-size: 10px; font-weight: 800; letter-spacing: 2px; color: rgba(255,255,255,0.9);
  text-shadow: 0 1px 3px rgba(0,0,0,0.4);
}

.room-side-wall {
  position: absolute; top: 0; bottom: 0; width: 3px;
  background: #2a2e38;
}
.left-wall { left: 0; }
.right-wall { right: 0; }

.room-glass-front {
  position: absolute; bottom: 0; left: 4px; right: 4px; height: 2px;
  display: flex; gap: 24px; justify-content: center; align-items: center;
}
.glass-panel {
  flex: 1; height: 100%;
  background: rgba(180,220,255,0.15);
  border-radius: 1px;
  box-shadow: 0 0 4px rgba(180,220,255,0.05);
}
.room-doorway {
  width: 24px; height: 2px;
  background: transparent;
  flex-shrink: 0;
}

.room-interior {
  position: absolute; top: 34px; left: 6px; right: 6px; bottom: 8px;
  overflow: hidden;
  background: radial-gradient(ellipse at 50% 20%, rgba(255,255,255,0.02), transparent 70%);
}

.wall-screen {
  position: absolute; top: 2px; left: 50%; transform: translateX(-50%);
  width: 70px; height: 32px;
  background: #0a0e14;
  border: 2px solid #3a3e48;
  border-radius: 3px;
  overflow: hidden;
}
.wall-screen.active { border-color: var(--dept-color); box-shadow: 0 0 10px var(--dept-glow); }

.screen-content {
  width: 100%; height: 100%; opacity: 0.5;
}
.screen-content.dept-team-leader {
  background: linear-gradient(135deg, #1a3050 25%, transparent 25%, transparent 50%, #1a3050 50%, #1a3050 75%, transparent 75%);
  background-size: 8px 8px;
}
.screen-content.dept-market-researcher {
  background: linear-gradient(0deg, rgba(196,122,42,0.3) 20%, rgba(196,122,42,0.1) 20%, rgba(196,122,42,0.1) 50%, rgba(196,122,42,0.2) 50%, rgba(196,122,42,0.2) 80%, rgba(196,122,42,0.15) 80%);
}
.screen-content.dept-product-strategist {
  background: repeating-linear-gradient(90deg, rgba(123,77,170,0.2) 0 6px, rgba(255,215,0,0.15) 6px 10px, rgba(247,120,186,0.15) 10px 14px);
}
.screen-content.dept-core-engineer {
  background: repeating-linear-gradient(0deg, rgba(63,185,80,0.15) 0 2px, transparent 2px 5px);
}
.screen-content.dept-integration-engineer {
  background: radial-gradient(circle at 30% 50%, rgba(58,124,165,0.3), transparent 50%),
              radial-gradient(circle at 70% 50%, rgba(212,152,10,0.2), transparent 50%);
}
.screen-content.dept-tester-compliance {
  background: repeating-linear-gradient(0deg, rgba(139,109,175,0.1) 0 3px, rgba(63,185,80,0.1) 3px 4px, transparent 4px 7px);
}
.screen-content.dept-sales-marketing {
  background: conic-gradient(rgba(196,68,90,0.3), rgba(255,166,87,0.2), rgba(63,185,80,0.2), rgba(88,166,255,0.2), rgba(196,68,90,0.3));
}
.screen-content.dept-fundraising-ops {
  background: linear-gradient(45deg, rgba(184,134,42,0.15) 0 30%, rgba(63,185,80,0.1) 30% 50%, rgba(184,134,42,0.2) 50% 80%, rgba(196,68,90,0.1) 80%);
}

.office-desk {
  position: absolute; bottom: 4px; left: 6px;
}
.desk-l-top {
  width: 80px; height: 10px;
  background: linear-gradient(180deg, #9B8365, #7B6B55, #6B5B45);
  border-radius: 2px;
  box-shadow: 0 2px 6px rgba(0,0,0,0.4), inset 0 1px 0 rgba(255,255,255,0.08);
}
.desk-l-side {
  width: 10px; height: 30px;
  background: linear-gradient(90deg, #8B7355, #6B5B45);
  border-radius: 0 0 2px 2px;
  box-shadow: 2px 0 6px rgba(0,0,0,0.3);
}

.desk-monitor {
  position: absolute; top: -22px; left: 14px;
}
.monitor-screen {
  width: 32px; height: 20px;
  background: linear-gradient(135deg, #0a0e16, #0f1520);
  border: 1.5px solid #3a3e48;
  border-radius: 3px;
  box-shadow: 0 0 3px rgba(0,0,0,0.3);
}
.monitor-screen.on {
  background: linear-gradient(135deg, #0f1a2a, #142240);
  border-color: #4a6080;
  box-shadow: 0 0 8px rgba(88,166,255,0.2), 0 0 20px rgba(88,166,255,0.06);
  animation: screenGlow 3s ease-in-out infinite;
}
@keyframes screenGlow {
  0%, 100% { box-shadow: 0 0 8px rgba(88,166,255,0.2), 0 0 20px rgba(88,166,255,0.06); }
  50% { box-shadow: 0 0 12px rgba(88,166,255,0.3), 0 0 30px rgba(88,166,255,0.1); }
}
.monitor-stand {
  width: 8px; height: 5px; margin: 0 auto;
  background: linear-gradient(180deg, #666, #444);
  border-radius: 0 0 2px 2px;
}

.desk-items {
  position: absolute; top: -4px; left: 52px;
}
.desk-keyboard {
  width: 22px; height: 7px;
  background: linear-gradient(180deg, #444850, #3a3e48);
  border-radius: 1px;
  box-shadow: 0 1px 2px rgba(0,0,0,0.3);
}
.desk-mouse {
  width: 6px; height: 8px;
  background: linear-gradient(180deg, #4a4e58, #3a3e48);
  border-radius: 3px;
  position: absolute; left: 26px; top: 0;
  box-shadow: 0 1px 2px rgba(0,0,0,0.2);
}

.office-chair-wrapper {
  position: absolute; bottom: 18px; left: 46px;
}
.office-chair { position: relative; }
.chair-cushion {
  width: 20px; height: 15px;
  background: linear-gradient(135deg, #222838, #1a1e28);
  border: 1px solid #2e3240;
  border-radius: 4px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.3);
}
.chair-base {
  width: 14px; height: 4px; margin: 1px auto 0;
  background: linear-gradient(180deg, #444, #333);
  border-radius: 0 0 3px 3px;
}

.room-plant {
  position: absolute; bottom: 2px; right: 4px;
}
.pot {
  width: 14px; height: 10px;
  background: linear-gradient(180deg, #9B6E4C, #7B5838, #6B4830);
  border-radius: 2px 2px 4px 4px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.3);
}
.leaves {
  font-size: 16px;
  position: absolute; top: -16px; left: -3px;
  filter: saturate(0.7) brightness(0.85);
}

.office-agent-name {
  position: absolute; top: 200px; left: 4px;
  font-size: 10px; font-weight: 700;
  text-shadow: 0 1px 2px rgba(0,0,0,0.6);
}
.office-agent-role {
  position: absolute; top: 213px; left: 4px;
  font-size: 7px; color: #8b949e;
}
.current-task-badge {
  position: absolute; top: 224px; left: 4px; right: 4px;
  font-size: 7px; color: #3fb950;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis; opacity: 0.8;
}
.office-crown { position: absolute; top: 34px; right: 8px; filter: drop-shadow(0 0 4px rgba(255,215,0,0.5)); z-index: 5; }
.office-progress {
  position: absolute; bottom: 2px; left: 6px; right: 6px; height: 2px;
  background: rgba(255,255,255,0.06); border-radius: 1px; overflow: hidden;
}
.office-progress-fill { height: 100%; border-radius: 1px; transition: width 0.5s; }

.command-center {
  left: 222px; top: 290px; width: 320px; height: 180px;
  background: linear-gradient(135deg, rgba(200,200,200,0.03), rgba(240,136,62,0.02));
  border: 1px solid rgba(255,255,255,0.04);
  border-radius: 8px;
  transform: translateZ(8px);
}
.command-center::after { display: none; }
.command-center.active {
  box-shadow: 0 0 40px rgba(240,136,62,0.08), inset 0 0 30px rgba(240,136,62,0.02);
  border-color: rgba(240,136,62,0.15);
}

.conf-label {
  position: absolute; top: -14px; left: 50%; transform: translateX(-50%);
  font-size: 8px; font-weight: 800; letter-spacing: 2px; color: #f0883e;
  white-space: nowrap; text-shadow: 0 0 10px rgba(240,136,62,0.3);
}

.conf-table {
  position: absolute; left: 50%; top: 50%; transform: translate(-50%, -50%);
  width: 260px; height: 80px;
}
.conf-table-top {
  position: absolute; inset: 12px 8px;
  background: linear-gradient(135deg, #8B7355, #6B5B45, #8B7355);
  border-radius: 40px;
  box-shadow: 0 4px 16px rgba(0,0,0,0.4), inset 0 1px 0 rgba(255,255,255,0.1);
}
.conf-centerpiece {
  position: absolute; left: 50%; top: 50%; transform: translate(-50%, -50%);
  width: 24px; height: 14px;
  background: rgba(63,185,80,0.15);
  border-radius: 8px;
  border: 1px solid rgba(63,185,80,0.2);
}

.cc-status {
  position: absolute; bottom: 4px; left: 50%; transform: translateX(-50%);
  display: flex; align-items: center; gap: 6px;
  font-size: 8px; font-weight: 700; letter-spacing: 1px; color: #f0883e; white-space: nowrap;
}
.cc-pulse {
  width: 6px; height: 6px; border-radius: 50%;
  background: #f0883e; animation: pulse 1.5s infinite;
  box-shadow: 0 0 6px rgba(240,136,62,0.5);
}

.presentation-room {
  left: 575px; top: 290px; width: 200px; height: 180px;
  background: rgba(25,30,40,0.95);
  border: 2px solid #2a2e38;
  border-radius: 4px;
  cursor: pointer;
}
.presentation-room:hover { border-color: #f0883e; }
.presentation-room.active { border-color: #f0883e; box-shadow: 0 0 20px rgba(240,136,62,0.15); }

.pres-back-wall {
  position: absolute; top: 0; left: 0; right: 0; height: 28px;
  background: linear-gradient(135deg, #2a1a0a, #3a2a1a);
  border-radius: 2px 2px 0 0;
  display: flex; align-items: center; justify-content: center;
}
.pres-label {
  font-size: 9px; font-weight: 800; letter-spacing: 2px; color: rgba(240,136,62,0.9);
}

.pres-glass-front {
  position: absolute; bottom: 0; left: 4px; right: 4px; height: 2px;
  display: flex; gap: 24px; justify-content: center;
}
.pres-doorway {
  width: 28px; height: 2px; background: transparent; flex-shrink: 0;
}

.pres-interior {
  position: absolute; top: 30px; left: 6px; right: 6px; bottom: 8px;
  overflow: hidden;
}

.pres-screen {
  position: absolute; top: 2px; left: 50%; transform: translateX(-50%);
  width: 120px; height: 50px;
  background: #0a0e14;
  border: 2px solid #3a3e48;
  border-radius: 3px;
  overflow: hidden;
  display: flex; align-items: center; justify-content: center;
}
.pres-screen.on {
  border-color: #f0883e;
  box-shadow: 0 0 15px rgba(240,136,62,0.15);
  background: #0d1520;
}

.pres-screen-content {
  padding: 4px 6px; width: 100%;
}
.pres-title {
  font-size: 6px; font-weight: 700; color: #f0883e;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
  margin-bottom: 3px;
}
.pres-preview-lines {
  display: flex; flex-direction: column; gap: 2px;
}
.pres-line {
  height: 2px; background: rgba(255,255,255,0.12); border-radius: 1px;
}

.pres-screen-idle {
  opacity: 0.4;
}

.pres-podium {
  position: absolute; bottom: 20px; left: 16px;
}
.podium-body {
  width: 20px; height: 28px;
  background: linear-gradient(180deg, #6B5B45, #4a3e30);
  border-radius: 2px;
}
.podium-top {
  width: 28px; height: 4px; margin-left: -4px;
  background: #8B7355;
  border-radius: 2px;
}

.pres-seats {
  position: absolute; bottom: 4px; right: 6px;
  display: flex; gap: 4px;
}
.pres-chair .chair-back {
  width: 10px; height: 6px;
  background: #1a1e28;
  border: 1px solid #333;
  border-radius: 2px 2px 0 0;
}
.pres-chair .chair-seat {
  width: 10px; height: 4px;
  background: #222630;
  border: 1px solid #333;
  border-radius: 0 0 2px 2px;
  border-top: none;
}

.pres-notify {
  position: absolute; bottom: -18px; left: 50%; transform: translateX(-50%);
  display: flex; align-items: center; gap: 4px;
  font-size: 7px; font-weight: 700; color: #f0883e;
  white-space: nowrap; max-width: 180px; overflow: hidden; text-overflow: ellipsis;
}
.pres-notify-dot {
  width: 5px; height: 5px; border-radius: 50%;
  background: #f0883e; animation: pulse 1.5s infinite;
  flex-shrink: 0;
}

.observer-deck {
  left: 340px; top: 750px; width: 100px; height: 44px;
  background: linear-gradient(135deg, rgba(240,136,62,0.08), rgba(240,136,62,0.04));
  border: 1px solid rgba(240,136,62,0.25);
  border-radius: 10px;
  display: flex; align-items: center; justify-content: center;
  transform: translateZ(16px);
  box-shadow: 0 2px 12px rgba(240,136,62,0.08), inset 0 0 15px rgba(240,136,62,0.03);
}
.you-seat { display: flex; align-items: center; gap: 8px; }
.you-avatar { font-size: 16px; }
.you-label { font-size: 11px; font-weight: 800; color: #f0883e; letter-spacing: 0.5px; }

.agent-walker {
  position: absolute; z-index: 10;
  display: flex; flex-direction: column; align-items: center;
  cursor: pointer; will-change: left, top;
  transform-style: preserve-3d; transform: translateZ(22px);
}
.walker-billboard {
  transform: rotateX(-50deg); transform-origin: bottom center;
  display: flex; flex-direction: column; align-items: center;
  filter: drop-shadow(0 4px 12px rgba(0,0,0,0.5));
}
.walker-shadow {
  width: 40px; height: 14px;
  background: radial-gradient(ellipse, rgba(0,0,0,0.4) 0%, rgba(0,0,0,0.15) 40%, transparent 70%);
  border-radius: 50%; margin-top: -4px;
  transform: translateZ(-22px);
  transition: transform 0.3s, opacity 0.3s;
}
.agent-walker.is-idle .walker-billboard { animation: idleSway 5s ease-in-out infinite; }
@keyframes idleSway {
  0%, 100% { transform: rotateX(-50deg) translateY(0) rotate(0deg); }
  20% { transform: rotateX(-50deg) translateY(-2px) rotate(0.5deg); }
  50% { transform: rotateX(-50deg) translateY(-3px) rotate(-0.3deg); }
  80% { transform: rotateX(-50deg) translateY(-1px) rotate(0.2deg); }
}
.agent-walker.is-idle .walker-shadow { animation: idleShadow 5s ease-in-out infinite; }
@keyframes idleShadow {
  0%, 100% { transform: translateZ(-22px) scale(1); opacity: 0.35; }
  50% { transform: translateZ(-22px) scale(0.92); opacity: 0.25; }
}
.agent-walker.is-walking .walker-billboard { animation: walkBob 0.32s ease-in-out infinite alternate; }
@keyframes walkBob {
  from { transform: rotateX(-50deg) translateY(0) rotate(-3deg) scaleY(0.97); }
  to { transform: rotateX(-50deg) translateY(-7px) rotate(3deg) scaleY(1.02); }
}
.agent-walker.is-walking .walker-shadow { animation: walkShadow 0.32s ease-in-out infinite alternate; }
@keyframes walkShadow {
  from { transform: translateZ(-22px) scale(1); }
  to { transform: translateZ(-22px) scale(0.8); }
}
.agent-walker.is-talking .walker-billboard { animation: talkBob 1.2s ease-in-out infinite; }
@keyframes talkBob {
  0%, 100% { transform: rotateX(-50deg) scale(1) rotateY(0deg); }
  15% { transform: rotateX(-50deg) scale(1.02) rotateY(5deg); }
  40% { transform: rotateX(-50deg) scale(1.04) rotateY(-3deg); }
  65% { transform: rotateX(-50deg) scale(1.02) rotateY(4deg); }
  85% { transform: rotateX(-50deg) scale(1.01) rotateY(-2deg); }
}
.agent-walker.is-seated .walker-billboard { animation: seatedBreathe 6s ease-in-out infinite; }
@keyframes seatedBreathe {
  0%, 100% { transform: rotateX(-50deg) scale(1) translateY(0); }
  30% { transform: rotateX(-50deg) scale(1.01) translateY(-1px); }
  60% { transform: rotateX(-50deg) scale(1) translateY(0); }
}
.agent-walker.is-presenting .walker-billboard { animation: presentGesture 2s ease-in-out infinite; }
@keyframes presentGesture {
  0%, 100% { transform: rotateX(-50deg) scale(1) translateY(0); }
  20% { transform: rotateX(-50deg) scale(1.06) translateY(-4px) rotateY(3deg); }
  50% { transform: rotateX(-50deg) scale(1.03) translateY(-2px) rotateY(-2deg); }
  75% { transform: rotateX(-50deg) scale(1.05) translateY(-3px) rotateY(2deg); }
}
.agent-walker.is-focused .agent-body-wrap { filter: drop-shadow(0 0 12px var(--agent-color)) drop-shadow(0 0 4px var(--agent-color)); }
.agent-body-wrap { display: block; border-radius: 50%; transition: filter 0.3s; }
.walker-name { font-size: 9px; font-weight: 700; text-align: center; margin-top: 2px; white-space: nowrap; text-shadow: 0 1px 4px rgba(0,0,0,0.8), 0 0 8px rgba(0,0,0,0.4); }

.speech-bubble {
  position: absolute; bottom: calc(100% + 8px); left: 50%; transform: translateX(-50%);
  background: rgba(10,14,20,0.96); border: 1px solid rgba(255,255,255,0.15);
  border-radius: 12px 12px 12px 2px; padding: 6px 10px; font-size: 9px; color: #c9d1d9;
  white-space: nowrap; max-width: 170px; overflow: hidden; text-overflow: ellipsis;
  backdrop-filter: blur(12px); box-shadow: 0 6px 20px rgba(0,0,0,0.5), 0 0 1px rgba(255,255,255,0.1);
  animation: bubblePop 0.35s cubic-bezier(0.34,1.56,0.64,1) both; z-index: 40;
}
.speech-bubble::after { content: ''; position: absolute; bottom: -6px; left: 12px; border: 6px solid transparent; border-top-color: rgba(255,255,255,0.12); }
.speech-bubble.debate { border-color: rgba(240,136,62,0.4); color: #f0883e; box-shadow: 0 6px 20px rgba(0,0,0,0.5), 0 0 8px rgba(240,136,62,0.1); }
.speech-bubble.reaction { border-color: rgba(63,185,80,0.4); color: #3fb950; box-shadow: 0 6px 20px rgba(0,0,0,0.5), 0 0 8px rgba(63,185,80,0.1); }
.speech-bubble.info { border-color: rgba(88,166,255,0.4); color: #79c0ff; box-shadow: 0 6px 20px rgba(0,0,0,0.5), 0 0 8px rgba(88,166,255,0.1); }
@keyframes bubblePop {
  0% { opacity: 0; transform: translateX(-50%) scale(0.5) translateY(8px); }
  60% { opacity: 1; transform: translateX(-50%) scale(1.05) translateY(-2px); }
  100% { opacity: 1; transform: translateX(-50%) scale(1) translateY(0); }
}

.thinking-dots { display: flex; gap: 3px; justify-content: center; margin-top: 3px; }
.thinking-dots span { width: 4px; height: 4px; border-radius: 50%; background: #a371f7; animation: dotBounce 1.4s ease-in-out infinite; }
.thinking-dots span:nth-child(2) { animation-delay: 0.2s; }
.thinking-dots span:nth-child(3) { animation-delay: 0.4s; }
@keyframes dotBounce { 0%, 80%, 100% { transform: scale(0.6); } 40% { transform: scale(1.3); } }

.agent-info-panel {
  position: absolute; inset: 0; background: rgba(0,0,0,0.6); z-index: 100;
  display: flex; align-items: center; justify-content: center; backdrop-filter: blur(8px);
}
.info-card {
  background: linear-gradient(135deg, #0d1117, #111820);
  border: 1px solid rgba(255,255,255,0.1); border-radius: 20px;
  padding: 0 28px 28px; width: 380px; max-height: 82vh; overflow-y: auto;
  position: relative; box-shadow: 0 20px 60px rgba(0,0,0,0.5);
}
.info-dept-bar {
  margin: 0 -28px 20px; padding: 6px 28px;
  border-radius: 20px 20px 0 0;
  font-size: 8px; font-weight: 800; letter-spacing: 2px; color: #fff;
}
.info-close { position: absolute; top: 12px; right: 16px; background: none; border: none; color: #fff; cursor: pointer; font-size: 14px; z-index: 2; opacity: 0.7; }
.info-close:hover { opacity: 1; }
.info-header { display: flex; gap: 16px; align-items: center; margin-bottom: 18px; }
.info-face { flex-shrink: 0; }
.info-header h3 { margin: 0; font-size: 18px; font-weight: 700; }
.info-role { font-size: 12px; color: #8b949e; margin-top: 2px; }
.info-leader-badge { font-size: 10px; color: #FFD700; font-weight: 700; margin-top: 4px; }
.info-status-row { display: flex; align-items: center; gap: 8px; padding: 10px 14px; background: rgba(255,255,255,0.03); border-radius: 12px; margin-bottom: 16px; font-size: 13px; color: #8b949e; }
.info-status-dot { width: 8px; height: 8px; border-radius: 50%; background: #30363d; flex-shrink: 0; }
.info-status-dot.idle { background: #30363d; }
.info-status-dot.walking { background: #58a6ff; animation: pulse 1s infinite; }
.info-status-dot.talking { background: #3fb950; animation: pulse 0.8s infinite; }
.info-status-dot.seated { background: #ffa657; }
.info-status-dot.presenting { background: #f0883e; animation: pulse 0.8s infinite; }
.info-progress { margin-left: auto; font-weight: 700; color: #58a6ff; }
.info-label { font-size: 9px; font-weight: 700; text-transform: uppercase; letter-spacing: 1px; color: #484f58; margin-bottom: 6px; }
.info-last-msg { margin-bottom: 14px; }
.info-last-msg p, .info-description p { font-size: 13px; color: #c9d1d9; line-height: 1.6; margin: 0; }
.info-description { padding: 12px 14px; background: rgba(255,255,255,0.02); border-radius: 10px; border: 1px solid rgba(255,255,255,0.04); }

.slide-up-enter-active, .slide-up-leave-active { transition: all 0.3s ease; }
.slide-up-enter-from { opacity: 0; transform: translateY(20px); }
.slide-up-leave-to { opacity: 0; transform: translateY(20px); }

@keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.3; } }

.presentation-overlay {
  position: absolute; inset: 0; background: rgba(0,0,0,0.6); z-index: 100;
  display: flex; align-items: center; justify-content: center; backdrop-filter: blur(8px);
}
.pres-panel {
  background: linear-gradient(135deg, #0d1117, #111820);
  border: 1px solid rgba(240,136,62,0.2); border-radius: 20px;
  padding: 24px; width: 440px; max-height: 80vh; overflow-y: auto;
  position: relative; box-shadow: 0 20px 60px rgba(0,0,0,0.5);
}
.pres-close { position: absolute; top: 12px; right: 16px; background: none; border: none; color: #fff; cursor: pointer; font-size: 14px; z-index: 2; opacity: 0.7; }
.pres-close:hover { opacity: 1; }
.pres-panel-header {
  display: flex; align-items: center; gap: 10px; margin-bottom: 20px;
}
.pres-panel-header h3 { margin: 0; font-size: 16px; font-weight: 700; color: #e6edf3; }

.pres-card {
  background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.06);
  border-radius: 12px; padding: 14px; margin-bottom: 10px;
  cursor: pointer; transition: all 0.2s;
}
.pres-card:hover { border-color: rgba(240,136,62,0.3); }
.pres-card.selected { border-color: #f0883e; background: rgba(240,136,62,0.06); }
.pres-card-head { display: flex; align-items: center; gap: 10px; }
.pres-card-avatar {
  width: 28px; height: 28px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: 12px; color: white; flex-shrink: 0;
}
.pres-card-title { font-size: 13px; font-weight: 700; color: #e6edf3; }
.pres-card-agent { font-size: 11px; color: #8b949e; }

.pres-card-content {
  margin-top: 12px; padding-top: 12px; border-top: 1px solid rgba(255,255,255,0.06);
}
.pres-card-content p { font-size: 12px; color: #c9d1d9; line-height: 1.6; margin: 0 0 10px; }
.pres-card-actions { display: flex; flex-direction: column; gap: 6px; }
.pres-option {
  padding: 8px 12px; background: rgba(255,255,255,0.03);
  border: 1px solid rgba(255,255,255,0.06); border-radius: 8px;
  font-size: 11px; color: #c9d1d9; cursor: pointer; transition: all 0.2s;
}
.pres-option:hover { border-color: #f0883e; background: rgba(240,136,62,0.06); }
.pres-option-label { font-weight: 700; color: #f0883e; }

.pres-empty {
  text-align: center; padding: 30px 20px;
}
.pres-empty p { font-size: 13px; color: #8b949e; line-height: 1.6; margin: 0; }

.log-header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 12px 16px; border-bottom: 1px solid rgba(255,255,255,0.06);
}
.log-title { font-size: 13px; font-weight: 700; color: #e6edf3; }
.log-count { font-size: 11px; color: #484f58; background: rgba(255,255,255,0.05); padding: 2px 8px; border-radius: 10px; }

.log-filters {
  display: flex; gap: 4px; padding: 8px 12px; overflow-x: auto; flex-shrink: 0;
  border-bottom: 1px solid rgba(255,255,255,0.04);
}
.log-filters::-webkit-scrollbar { height: 0; }
.filter-chip {
  font-size: 10px; padding: 3px 8px; border-radius: 12px;
  border: 1px solid rgba(255,255,255,0.08); background: rgba(255,255,255,0.03);
  color: #8b949e; cursor: pointer; white-space: nowrap; transition: all 0.2s;
}
.filter-chip:hover { background: rgba(255,255,255,0.06); }
.filter-chip.active { background: rgba(240,136,62,0.15); border-color: #f0883e; color: #f0883e; }

.log-messages { flex: 1; overflow-y: auto; padding: 8px 12px; }
.log-messages::-webkit-scrollbar { width: 4px; }
.log-messages::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.1); border-radius: 2px; }
.log-empty { text-align: center; color: #484f58; font-size: 12px; padding: 40px 0; }

.log-entry {
  display: flex; gap: 8px; padding: 8px 6px;
  border-bottom: 1px solid rgba(255,255,255,0.03); transition: background 0.2s;
}
.log-entry:hover { background: rgba(255,255,255,0.02); }
.log-entry.is-system { opacity: 0.6; }

.log-chip {
  width: 24px; height: 24px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: 10px; font-weight: 700; color: white; flex-shrink: 0; margin-top: 2px;
}
.log-chip-system { background: #30363d; font-size: 11px; }
.log-chip-user { background: rgba(240,136,62,0.3); font-size: 11px; }

.log-body { flex: 1; min-width: 0; }
.log-name { font-size: 11px; font-weight: 700; margin-bottom: 2px; }
.log-name-system { color: #484f58; }
.log-name-user { color: #f0883e; }
.log-task { font-weight: 400; font-size: 9px; color: #484f58; }
.log-text { font-size: 12px; color: #c9d1d9; line-height: 1.5; margin: 0; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.log-time { font-size: 9px; color: #484f58; margin-top: 2px; display: block; }

.whiteboard {
  position: absolute; top: 4px; right: 10px;
}
.wb-frame {
  display: flex; flex-direction: column; align-items: center;
}
.wb-surface {
  width: 90px; height: 56px;
  background: linear-gradient(180deg, #f5f3ee, #ebe8e0, #e5e2da);
  border: 2px solid #8B7355;
  border-radius: 3px;
  position: relative;
  overflow: hidden;
  box-shadow: 0 3px 10px rgba(0,0,0,0.35), inset 0 0 0 1px rgba(255,255,255,0.3), 0 0 15px rgba(255,255,255,0.03);
}
.wb-title {
  position: absolute; top: 3px; left: 5px;
  font-size: 6px; font-weight: 800; color: #2a5090;
  letter-spacing: 0.5px; text-transform: uppercase;
}
.wb-scribbles { position: absolute; inset: 0; }
.wb-line {
  position: absolute; height: 1px; border-radius: 1px;
}
.wb-l1 { top: 16px; left: 5px; width: 40px; background: #2a7050; }
.wb-l2 { top: 22px; left: 5px; width: 32px; background: #2a7050; opacity: 0.7; }
.wb-l3 { top: 28px; left: 5px; width: 50px; background: #c04040; }
.wb-bullet {
  position: absolute; width: 3px; height: 3px; border-radius: 50%;
}
.wb-b1 { top: 35px; left: 5px; background: #f0883e; }
.wb-b2 { top: 35px; left: 12px; background: #58a6ff; }
.wb-b3 { top: 35px; left: 19px; background: #3fb950; }
.wb-box {
  position: absolute; top: 14px; right: 8px; width: 24px; height: 18px;
  border: 1px solid #4a6090; border-radius: 2px;
}
.wb-arrow {
  position: absolute; top: 36px; right: 12px; width: 20px; height: 1px;
  background: #c04040;
}
.wb-arrow::after {
  content: ''; position: absolute; right: 0; top: -3px;
  border: 3px solid transparent; border-left: 4px solid #c04040;
}
.wb-marker {
  position: absolute; bottom: 3px; right: 3px;
  width: 14px; height: 3px;
  background: linear-gradient(90deg, #c04040, #a03030);
  border-radius: 1px;
  transform: rotate(-20deg);
}
.wb-tray {
  width: 60px; height: 4px;
  background: linear-gradient(180deg, #8B7355, #6B5B45);
  border-radius: 0 0 2px 2px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.2);
}

@media (max-width: 640px) {
  .office-split { border-radius: 0; }
  .scene-column { max-height: 50vh; }
  .log-column { flex: 0 0 auto; max-height: 45vh; }
  .embed-controls { padding: 6px 10px; }
  .hq-badge { font-size: 9px; letter-spacing: 1px; }
  .scene-info { font-size: 10px; }
  .zoom-controls { gap: 2px; }
  .zoom-btn { width: 22px; height: 22px; font-size: 11px; }
  .office3d-viewport { padding: 30px 4px 4px; }
  .office3d-scene { transform: scale(0.48); transform-origin: top left; }
  .info-card { width: calc(100vw - 32px); padding: 0 16px 20px; }
  .pres-panel { width: calc(100vw - 32px); padding: 16px; }
  .log-filters { padding: 6px 8px; }
  .filter-chip { font-size: 9px; padding: 2px 6px; }
  .log-entry { padding: 6px 4px; }
  .log-text { font-size: 11px; }
}

@media (prefers-reduced-motion: reduce) {
  .walker-billboard, .walk-count, .cc-pulse, .you-presence, .pres-notify-dot { animation: none !important; }
}
</style>
