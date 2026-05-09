<template>
  <div class="office3d-page">
    <div class="office3d-header">
      <div class="header-left">
        <button class="back-link" @click="$router.push(missionId ? `/missions/${missionId}` : '/missions')">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="15 18 9 12 15 6"/></svg>
          {{ missionId ? 'Mission Chat' : 'Missions' }}
        </button>
        <h2 class="page-title">AI Team Office</h2>
        <div class="mission-badge" v-if="mission">
          <span class="status-dot" :class="mission.status"></span>
          {{ mission.goal?.substring(0, 60) }}{{ mission.goal?.length > 60 ? '...' : '' }}
        </div>
      </div>
      <div class="header-right">
        <button class="kit-link" @click="$router.push(`/missions/${missionId}/kit`)" v-if="missionId">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>
          View Kit →
        </button>
      </div>
    </div>

    <AgentOffice3D :missionId="missionId" embedHeight="calc(100vh - 56px)" />
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import AgentOffice3D from '../components/AgentOffice3D.vue'

const route = useRoute()
const missionId = computed(() => route.params.id)
const mission = ref(null)

onMounted(async () => {
  if (missionId.value) {
    try {
      const res = await fetch(`/api/missions/${missionId.value}`)
      if (res.ok) mission.value = await res.json()
    } catch (e) {
      console.error('Failed to load mission:', e)
    }
  }
})
</script>

<style scoped>
.office3d-page {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: #0a0e17;
  overflow: hidden;
}

.office3d-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  height: 56px;
  background: rgba(13, 17, 23, 0.95);
  border-bottom: 1px solid #21262d;
  backdrop-filter: blur(12px);
  flex-shrink: 0;
  z-index: 20;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 14px;
}

.back-link {
  display: flex;
  align-items: center;
  gap: 6px;
  background: none;
  border: none;
  color: #8b949e;
  cursor: pointer;
  font-size: 13px;
  padding: 6px 10px;
  border-radius: 8px;
  transition: all 0.2s;
}
.back-link:hover { color: #e6edf3; background: rgba(255,255,255,0.05); }

.page-title {
  font-size: 15px;
  font-weight: 700;
  color: #e6edf3;
  margin: 0;
}

.mission-badge {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 4px 12px;
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.06);
  border-radius: 20px;
  font-size: 12px;
  color: #8b949e;
  max-width: 350px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.status-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #484f58;
  flex-shrink: 0;
}
.status-dot.executing { background: #3fb950; box-shadow: 0 0 6px rgba(63,185,80,0.6); }
.status-dot.planning { background: #ffa657; }
.status-dot.awaiting_approval { background: #58a6ff; }
.status-dot.completed { background: #a371f7; }

.header-right { display: flex; align-items: center; gap: 10px; }

.kit-link {
  display: flex;
  align-items: center;
  gap: 6px;
  background: linear-gradient(135deg, #f0883e, #ffa657);
  border: none;
  color: #0d1117;
  padding: 6px 14px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 13px;
  font-weight: 700;
  transition: opacity 0.2s;
}
.kit-link:hover { opacity: 0.9; }
</style>
