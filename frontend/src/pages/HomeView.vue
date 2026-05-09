<template>
  <div class="home-root">
    <header class="topbar">
      <div class="topbar-brand">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#f0883e" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
          <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
          <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
        </svg>
        <span class="brand-name">Crypto Vault</span>
      </div>
      <div class="topbar-right">
        <div class="user-pill" v-if="authState.user" @click.stop="showUserMenu = !showUserMenu" ref="userMenuRef">
          <span class="user-initial">{{ userInitial }}</span>
          <span class="user-email-label">{{ authState.user?.display_name || authState.user?.email?.split('@')[0] }}</span>
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"/></svg>
        </div>
        <div class="user-dropdown" v-if="showUserMenu" @click.stop>
          <div class="user-dropdown-email">{{ authState.user?.email }}</div>
          <button class="logout-btn" @click="handleLogout">Sign Out</button>
        </div>
      </div>
    </header>

    <div class="office-area">
      <AgentOffice3D embed-height="100%" />
    </div>

    <WalletPanel />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import AgentOffice3D from '../components/AgentOffice3D.vue'
import WalletPanel from '../components/WalletPanel.vue'
import { authState, logoutUser } from '../utils/auth'

const router = useRouter()
const showUserMenu = ref(false)
const userMenuRef = ref(null)

const userInitial = computed(() => {
  if (authState.user?.display_name) return authState.user.display_name[0].toUpperCase()
  if (authState.user?.email) return authState.user.email[0].toUpperCase()
  return '?'
})

async function handleLogout() {
  showUserMenu.value = false
  await logoutUser()
  router.push('/login')
}

function handleOutsideClick(e) {
  if (userMenuRef.value && !userMenuRef.value.contains(e.target)) {
    showUserMenu.value = false
  }
}

onMounted(() => document.addEventListener('click', handleOutsideClick))
onUnmounted(() => document.removeEventListener('click', handleOutsideClick))
</script>

<style scoped>
.home-root {
  display: flex;
  flex-direction: column;
  height: 100vh;
  overflow: hidden;
  background: #080c14;
  position: relative;
}

.topbar {
  height: 48px;
  min-height: 48px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 16px;
  background: rgba(8, 12, 20, 0.97);
  border-bottom: 1px solid rgba(240, 136, 62, 0.2);
  backdrop-filter: blur(12px);
  z-index: 50;
  position: relative;
  flex-shrink: 0;
}

.topbar-brand {
  display: flex;
  align-items: center;
  gap: 8px;
}

.brand-name {
  font-size: 15px;
  font-weight: 800;
  color: #e6edf3;
  letter-spacing: 0.3px;
}

.topbar-right {
  position: relative;
}

.user-pill {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px 4px 4px;
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.08);
  cursor: pointer;
  transition: all 0.2s;
  color: #8b949e;
  font-size: 12px;
}

.user-pill:hover {
  background: rgba(255, 255, 255, 0.08);
  color: #c9d1d9;
}

.user-initial {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: linear-gradient(135deg, #f0883e, #ffa657);
  color: #0d1117;
  font-size: 11px;
  font-weight: 800;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.user-email-label {
  max-width: 100px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

@media (max-width: 480px) {
  .user-email-label { display: none; }
}

.user-dropdown {
  position: absolute;
  top: calc(100% + 6px);
  right: 0;
  background: #161b22;
  border: 1px solid rgba(255,255,255,0.1);
  border-radius: 12px;
  padding: 8px;
  min-width: 180px;
  box-shadow: 0 8px 30px rgba(0,0,0,0.5);
  z-index: 200;
}

.user-dropdown-email {
  font-size: 11px;
  color: #484f58;
  padding: 4px 8px 8px;
  border-bottom: 1px solid rgba(255,255,255,0.06);
  margin-bottom: 6px;
  word-break: break-all;
}

.logout-btn {
  width: 100%;
  text-align: left;
  background: none;
  border: none;
  color: #f85149;
  font-size: 13px;
  padding: 6px 8px;
  border-radius: 6px;
  cursor: pointer;
  transition: background 0.2s;
}

.logout-btn:hover {
  background: rgba(248, 81, 73, 0.1);
}

.office-area {
  flex: 1;
  min-height: 0;
  position: relative;
  overflow: hidden;
}

.office-area :deep(.office-split) {
  border-radius: 0;
  height: 100%;
}
</style>
