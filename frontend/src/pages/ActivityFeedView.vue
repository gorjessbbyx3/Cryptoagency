<template>
  <div class="activity-page">
    <div class="particles-bg">
      <div class="glow glow-1"></div>
      <div class="glow glow-2"></div>
    </div>

    <div class="activity-container">
      <div class="activity-header">
        <div>
          <h1 class="page-title">Activity</h1>
          <p class="page-subtitle">Live updates from your AI agents across all missions</p>
        </div>
        <div class="header-controls">
          <button
            v-for="f in filters"
            :key="f.id"
            class="filter-btn"
            :class="{ active: activeFilter === f.id }"
            @click="activeFilter = f.id"
          >{{ f.label }}</button>
        </div>
      </div>

      <div class="feed-layout">
        <div class="feed-main">
          <div v-if="loading" class="loading-state">
            <div class="loading-dots"><span></span><span></span><span></span></div>
            <p>Loading activity...</p>
          </div>

          <div v-else-if="filteredEvents.length === 0" class="empty-feed">
            <p>No activity yet. Launch a mission to see your agents in action.</p>
          </div>

          <div v-else class="timeline">
            <div
              v-for="(event, idx) in filteredEvents"
              :key="event.id"
              class="timeline-item"
              :class="{ 'animate-in': true }"
              :style="{ animationDelay: `${idx * 0.05}s` }"
            >
              <div class="timeline-marker">
                <div class="marker-dot" :style="{ background: event.agent?.color || '#58a6ff' }"></div>
                <div v-if="idx < filteredEvents.length - 1" class="marker-line"></div>
              </div>
              <div class="timeline-content">
                <div class="event-header">
                  <div class="event-agent">
                    <div class="agent-dot" :style="{ background: event.agent?.color || '#58a6ff' }">
                      {{ event.agent?.avatar || 'A' }}
                    </div>
                    <span class="agent-name">{{ event.agent?.name || 'Agent' }}</span>
                    <span class="event-action">{{ event.action }}</span>
                  </div>
                  <span class="event-time">{{ timeAgo(event.timestamp) }}</span>
                </div>
                <div class="event-body" v-if="event.detail" :class="[event.type === 'debate' ? 'event-debate' : '', event.type === 'breakthrough' ? 'event-breakthrough' : '', event.type === 'blocker' ? 'event-blocker' : '']">
                  {{ event.detail }}
                </div>
                <div class="event-mission" v-if="event.mission" @click="$router.push(`/missions/${event.mission.id}`)">
                  <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>
                  {{ event.mission.goal }}
                </div>
                <div v-if="event.type === 'debate'" class="event-debate-tag">
                  <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>
                  Debate
                  <span v-if="event.confidence" class="confidence-chip">{{ event.confidence }}%</span>
                </div>
                <div v-if="event.type === 'breakthrough'" class="event-breakthrough-tag">
                  <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>
                  Breakthrough
                  <span v-if="event.confidence" class="confidence-chip high">{{ event.confidence }}%</span>
                </div>
                <div v-if="event.type === 'blocker'" class="event-blocker-tag">
                  <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="4.93" y1="4.93" x2="19.07" y2="19.07"/></svg>
                  Blocker
                  <span v-if="event.blocked_by">blocked by {{ event.blocked_by }}</span>
                </div>
                <div v-if="event.type === 'workflow_created'" class="event-workflow-tag">
                  <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>
                  Workflow auto-generated
                </div>
                <div v-if="event.type === 'collaboration'" class="event-collab-tag">
                  <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/></svg>
                  Shared with {{ event.shared_with }}
                </div>
              </div>
            </div>
          </div>
        </div>

        <div class="feed-sidebar">
          <div class="sidebar-card">
            <h3 class="sidebar-title">Active Now</h3>
            <div class="active-agents">
              <div v-for="a in activeAgents" :key="a.id" class="active-agent">
                <div class="active-dot" :style="{ background: a.color }">{{ a.avatar }}</div>
                <div class="active-info">
                  <div class="active-name">{{ a.name }}</div>
                  <div class="active-task">{{ a.currentTask }}</div>
                </div>
                <div class="pulse-dot"></div>
              </div>
              <div v-if="activeAgents.length === 0" class="no-active">
                All agents idle
              </div>
            </div>
          </div>

          <div class="sidebar-card">
            <h3 class="sidebar-title">Recent Missions</h3>
            <div class="sidebar-missions">
              <div
                v-for="m in recentMissions"
                :key="m.id"
                class="sidebar-mission"
                @click="$router.push(`/missions/${m.id}`)"
              >
                <div class="mission-status-pip" :class="m.status"></div>
                <div class="mission-label">{{ m.goal }}</div>
              </div>
              <div v-if="recentMissions.length === 0" class="no-missions">No missions yet</div>
            </div>
          </div>

          <div class="sidebar-card stats-card">
            <h3 class="sidebar-title">Today</h3>
            <div class="day-stats">
              <div class="day-stat">
                <span class="day-stat-num">{{ todayStats.tasks }}</span>
                <span class="day-stat-label">Tasks done</span>
              </div>
              <div class="day-stat">
                <span class="day-stat-num">{{ todayStats.messages }}</span>
                <span class="day-stat-label">Messages</span>
              </div>
              <div class="day-stat">
                <span class="day-stat-num">{{ todayStats.workflows }}</span>
                <span class="day-stat-label">Workflows</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, onUnmounted } from 'vue'

const loading = ref(true)
const activeFilter = ref('all')
const events = ref([])
const missions = ref([])
let pollInterval = null

const filters = [
  { id: 'all', label: 'All' },
  { id: 'progress', label: 'Progress' },
  { id: 'decisions', label: 'Decisions' },
  { id: 'collaboration', label: 'Collaboration' },
  { id: 'debates', label: 'Debates' },
  { id: 'blockers', label: 'Blockers' },
]

const agentMap = ref({})

const filteredEvents = computed(() => {
  if (activeFilter.value === 'all') return events.value
  return events.value.filter(e => e.category === activeFilter.value)
})

const activeAgents = computed(() => {
  const executing = missions.value.filter(m => m.status === 'executing')
  if (executing.length === 0) return []
  // Show agents that have recent activity
  const seen = new Map()
  events.value.slice(0, 10).forEach(e => {
    if (e.agent?.id && !seen.has(e.agent.id)) {
      seen.set(e.agent.id, e.agent)
    }
  })
  return Array.from(seen.values())
    .slice(0, 5)
    .map(a => ({
      ...a,
      currentTask: getAgentTask(a.id),
    }))
})

const recentMissions = computed(() => missions.value.slice(0, 5))

const todayStats = computed(() => {
  const today = new Date().toDateString()
  const todayEvents = events.value.filter(e => new Date(e.timestamp).toDateString() === today)
  return {
    tasks: todayEvents.filter(e => e.type === 'task_complete').length,
    messages: todayEvents.filter(e => e.type === 'message').length,
    workflows: todayEvents.filter(e => e.type === 'workflow_created').length,
  }
})

function getAgentTask(agentId) {
  const recent = events.value.find(e => e.agent?.id === agentId)
  return recent?.action || 'Working...'
}

onMounted(async () => {
  await Promise.all([loadAgents(), loadActivity(), loadMissions()])
  // Poll for updates every 10 seconds
  pollInterval = setInterval(async () => {
    await Promise.all([loadActivity(), loadMissions()])
  }, 10000)
})

onUnmounted(() => {
  if (pollInterval) clearInterval(pollInterval)
})

async function loadAgents() {
  try {
    const res = await fetch('/api/missions/team/agents')
    if (res.ok) {
      const data = await res.json()
      const map = {}
      for (const a of (data.agents || [])) {
        map[a.id] = a
      }
      agentMap.value = map
    }
  } catch { /* ignore */ }
}

async function loadActivity() {
  try {
    const res = await fetch('/api/activity')
    if (res.ok) {
      const data = await res.json()
      events.value = (data.events || []).map(e => ({
        ...e,
        agent: e.agent_id ? agentMap.value[e.agent_id] || { avatar: '?', name: e.agent_name || 'Agent', color: '#58a6ff' } : e.agent,
      }))
    } else {
      events.value = []
    }
  } catch {
    events.value = []
  } finally {
    loading.value = false
  }
}

async function loadMissions() {
  try {
    const res = await fetch('/api/missions')
    if (res.ok) {
      const data = await res.json()
      missions.value = data.missions || []
    }
  } catch { /* ignore */ }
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
.activity-page {
  min-height: calc(100vh - var(--topbar-h, 56px));
  background: #0a0e17;
  color: #c9d1d9;
  padding: 40px 24px;
  position: relative;
  font-family: 'Inter', sans-serif;
}

.particles-bg { position: fixed; inset: 0; pointer-events: none; z-index: 0; }
.glow { position: absolute; border-radius: 50%; filter: blur(100px); }
.glow-1 { width: 500px; height: 500px; background: rgba(88,166,255,0.06); top: -100px; left: -100px; animation: glowDrift 15s ease-in-out infinite; }
.glow-2 { width: 400px; height: 400px; background: rgba(163,113,247,0.05); bottom: -100px; right: -100px; animation: glowDrift 18s ease-in-out infinite reverse; }
@keyframes glowDrift { 0%, 100% { transform: translate(0, 0); } 50% { transform: translate(30px, 20px); } }

.activity-container { max-width: 1200px; margin: 0 auto; position: relative; z-index: 1; }

.activity-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 32px;
  flex-wrap: wrap;
  gap: 16px;
}

.page-title {
  font-size: 32px;
  font-weight: 800;
  background: linear-gradient(135deg, #aaffcd, #99eaf9);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  margin: 0 0 6px;
}

.page-subtitle { color: #8b949e; font-size: 15px; margin: 0; }

.header-controls { display: flex; gap: 6px; align-items: center; }

.filter-btn {
  padding: 7px 16px;
  background: rgba(255,255,255,0.03);
  border: 1px solid rgba(255,255,255,0.08);
  color: #8b949e;
  border-radius: 20px;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s;
}

.filter-btn:hover { background: rgba(255,255,255,0.06); color: #c9d1d9; }
.filter-btn.active { background: rgba(88,166,255,0.1); border-color: rgba(88,166,255,0.3); color: #58a6ff; }

.feed-layout { display: flex; gap: 24px; align-items: flex-start; }
.feed-main { flex: 1; min-width: 0; }
.feed-sidebar { width: 300px; flex-shrink: 0; display: flex; flex-direction: column; gap: 16px; position: sticky; top: 80px; }

.loading-state { display: flex; flex-direction: column; align-items: center; gap: 12px; color: #8b949e; padding: 60px; }
.loading-dots { display: flex; gap: 6px; }
.loading-dots span { width: 10px; height: 10px; border-radius: 50%; background: #30363d; animation: loadBounce 1.4s ease-in-out infinite; }
.loading-dots span:nth-child(2) { animation-delay: 0.2s; }
.loading-dots span:nth-child(3) { animation-delay: 0.4s; }
@keyframes loadBounce { 0%, 80%, 100% { transform: scale(0.6); opacity: 0.4; } 40% { transform: scale(1); opacity: 1; } }

.empty-feed { text-align: center; padding: 60px 20px; color: #8b949e; font-size: 15px; }

/* Timeline */
.timeline { display: flex; flex-direction: column; }

.timeline-item {
  display: flex;
  gap: 16px;
  animation: slideIn 0.4s ease-out both;
}

@keyframes slideIn { from { opacity: 0; transform: translateY(12px); } to { opacity: 1; transform: translateY(0); } }

.timeline-marker { display: flex; flex-direction: column; align-items: center; width: 20px; flex-shrink: 0; padding-top: 4px; }
.marker-dot { width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; box-shadow: 0 0 8px rgba(88,166,255,0.3); }
.marker-line { width: 2px; flex: 1; background: rgba(255,255,255,0.06); min-height: 20px; }

.timeline-content {
  flex: 1;
  padding-bottom: 24px;
  min-width: 0;
}

.event-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; }

.event-agent { display: flex; align-items: center; gap: 8px; }

.agent-dot {
  width: 24px;
  height: 24px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 10px;
  color: #fff;
  flex-shrink: 0;
}

.agent-name { font-size: 14px; font-weight: 600; color: #e6edf3; }
.event-action { font-size: 14px; color: #8b949e; }
.event-time { font-size: 12px; color: #484f58; white-space: nowrap; }

.event-body {
  font-size: 14px;
  color: #8b949e;
  line-height: 1.5;
  margin-bottom: 8px;
  padding: 12px 16px;
  background: rgba(255,255,255,0.02);
  border: 1px solid rgba(255,255,255,0.04);
  border-radius: 12px;
}

.event-mission {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #58a6ff;
  cursor: pointer;
  padding: 4px 10px;
  background: rgba(88,166,255,0.08);
  border-radius: 8px;
  transition: all 0.2s;
  max-width: 100%;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.event-mission:hover { background: rgba(88,166,255,0.15); }

.event-workflow-tag, .event-collab-tag {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 11px;
  padding: 3px 10px;
  border-radius: 8px;
  margin-top: 6px;
}

.event-workflow-tag { color: #3fb950; background: rgba(63,185,80,0.1); }
.event-collab-tag { color: #a371f7; background: rgba(163,113,247,0.1); }
.event-debate-tag { color: #f0883e; background: rgba(240,136,62,0.1); }
.event-breakthrough-tag { color: #f5c542; background: rgba(245,197,66,0.1); }
.event-blocker-tag { color: #f85149; background: rgba(248,81,73,0.1); }

.event-debate { border-left: 3px solid rgba(240,136,62,0.5); }
.event-breakthrough { border-left: 3px solid rgba(245,197,66,0.5); }
.event-blocker { border-left: 3px solid rgba(248,81,73,0.5); }

.confidence-chip {
  font-size: 10px;
  padding: 1px 6px;
  border-radius: 10px;
  background: rgba(255,255,255,0.08);
  margin-left: 4px;
}
.confidence-chip.high { color: #3fb950; background: rgba(63,185,80,0.15); }

/* Sidebar cards */
.sidebar-card {
  background: rgba(255,255,255,0.03);
  border: 1px solid rgba(255,255,255,0.06);
  border-radius: 16px;
  padding: 20px;
  backdrop-filter: blur(10px);
}

.sidebar-title {
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 1.2px;
  color: #484f58;
  margin: 0 0 14px;
  font-weight: 700;
}

.active-agents { display: flex; flex-direction: column; gap: 10px; }

.active-agent { display: flex; align-items: center; gap: 10px; }

.active-dot {
  width: 28px;
  height: 28px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 11px;
  color: #fff;
  flex-shrink: 0;
}

.active-info { flex: 1; min-width: 0; }
.active-name { font-size: 13px; font-weight: 600; color: #e6edf3; }
.active-task { font-size: 11px; color: #8b949e; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }

.pulse-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #3fb950;
  animation: pulse 1.5s ease-in-out infinite;
  flex-shrink: 0;
}

.no-active, .no-missions { font-size: 13px; color: #484f58; }

.sidebar-missions { display: flex; flex-direction: column; gap: 8px; }

.sidebar-mission {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 10px;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.2s;
}

.sidebar-mission:hover { background: rgba(255,255,255,0.04); }

.mission-status-pip {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
}

.mission-status-pip.gathering_info { background: #58a6ff; }
.mission-status-pip.planning { background: #a371f7; }
.mission-status-pip.awaiting_approval { background: #f0883e; }
.mission-status-pip.executing { background: #3fb950; animation: pulse 1.5s ease-in-out infinite; }
.mission-status-pip.completed { background: #8b949e; }

.mission-label {
  font-size: 13px;
  color: #c9d1d9;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex: 1;
}

.day-stats { display: flex; gap: 12px; }
.day-stat { flex: 1; text-align: center; }
.day-stat-num { display: block; font-size: 22px; font-weight: 700; color: #e6edf3; }
.day-stat-label { font-size: 11px; color: #484f58; }

@keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.3; } }

@media (max-width: 900px) {
  .feed-layout { flex-direction: column; }
  .feed-sidebar { width: 100%; position: static; flex-direction: row; flex-wrap: wrap; }
  .sidebar-card { flex: 1; min-width: 250px; }
}

@media (max-width: 768px) {
  .activity-header { flex-direction: column; }
  .header-controls { flex-wrap: wrap; }
}
</style>
