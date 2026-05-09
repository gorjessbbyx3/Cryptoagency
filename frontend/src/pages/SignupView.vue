<template>
  <div class="auth-page">
    <div class="auth-bg">
      <div class="glow g1"></div>
      <div class="glow g2"></div>
      <div class="glow g3"></div>
    </div>

    <div class="auth-layout">
      <div class="auth-hero">
        <div class="hero-logo">
          <svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="url(#sgGrad)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <defs><linearGradient id="sgGrad" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" style="stop-color:#f0883e"/><stop offset="100%" style="stop-color:#ffa657"/></linearGradient></defs>
            <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>
          </svg>
          <span class="hero-brand">Crypto Vault</span>
        </div>
        <h2 class="hero-tagline">Manage Your Crypto<br><span class="accent">With AI Agents</span></h2>
        <p class="hero-desc">8 AI agents monitor your entire crypto portfolio — wallets, staking, bridges, and DeFi positions across every chain.</p>

        <div class="proof-cards">
          <div class="proof">
            <div class="proof-num">8</div>
            <div class="proof-label">AI Agents</div>
          </div>
          <div class="proof">
            <div class="proof-num">1K</div>
            <div class="proof-label">Addresses</div>
          </div>
          <div class="proof">
            <div class="proof-num">∞</div>
            <div class="proof-label">Networks</div>
          </div>
        </div>

        <div class="hero-agents">
          <div v-for="a in agents" :key="a.letter" class="agent-pip" :style="{ background: a.color }">{{ a.letter }}</div>
          <span class="agent-label">Meet your AI team</span>
        </div>
      </div>

      <div class="auth-card">
        <h1 class="auth-title">Create your account</h1>
        <p class="auth-subtitle">Create your Crypto Vault account</p>

        <form @submit.prevent="handleSignup" class="auth-form">
          <div class="form-group">
            <label for="displayName">Name</label>
            <div class="input-wrap">
              <svg class="input-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
              <input id="displayName" v-model="displayName" type="text" placeholder="Your name" autocomplete="name" />
            </div>
          </div>

          <div class="form-group">
            <label for="email">Email</label>
            <div class="input-wrap">
              <svg class="input-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/></svg>
              <input id="email" v-model="email" type="email" placeholder="you@example.com" required autocomplete="email" />
            </div>
          </div>

          <div class="form-group">
            <label for="password">Password</label>
            <div class="input-wrap">
              <svg class="input-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>
              <input id="password" v-model="password" type="password" placeholder="At least 6 characters" required minlength="6" autocomplete="new-password" />
            </div>
          </div>

          <p v-if="error" class="auth-error">{{ error }}</p>

          <button type="submit" class="auth-btn" :disabled="loading">
            <span v-if="loading" class="btn-spinner"></span>
            {{ loading ? 'Creating account...' : 'Get Started Free' }}
          </button>
        </form>

        <p class="auth-switch">
          Already have an account?
          <router-link to="/login">Sign in</router-link>
        </p>

        <div class="powered-by">Crypto Vault · AI Wallet Management</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { signupUser } from '../utils/auth'

const router = useRouter()
const displayName = ref('')
const email = ref('')
const password = ref('')
const error = ref('')
const loading = ref(false)

const agents = [
  { letter: 'A', color: '#58a6ff' }, { letter: 'M', color: '#f0883e' },
  { letter: 'J', color: '#a371f7' }, { letter: 'S', color: '#3fb950' },
  { letter: 'R', color: '#79c0ff' }, { letter: 'C', color: '#d2a8ff' },
  { letter: 'T', color: '#f778ba' }, { letter: 'O', color: '#ffa657' },
]

async function handleSignup() {
  error.value = ''
  loading.value = true
  try {
    await signupUser(email.value, password.value, displayName.value)
    router.push('/')
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.auth-page {
  min-height: 100vh;
  background: #060a13;
  position: relative;
  overflow: hidden;
  font-family: 'Inter', -apple-system, sans-serif;
}

.auth-bg { position: fixed; inset: 0; pointer-events: none; z-index: 0; }
.glow { position: absolute; border-radius: 50%; filter: blur(100px); }
.g1 { width: 500px; height: 500px; background: rgba(240,136,62,0.08); top: -150px; left: -100px; }
.g2 { width: 400px; height: 400px; background: rgba(63,185,80,0.05); bottom: -100px; right: -100px; }
.g3 { width: 300px; height: 300px; background: rgba(247,120,186,0.04); top: 50%; left: 40%; }

.auth-layout {
  position: relative; z-index: 1;
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 80px;
  padding: 40px;
  max-width: 1100px;
  margin: 0 auto;
}

.auth-hero {
  flex: 1;
  max-width: 460px;
}

.hero-logo {
  display: flex; align-items: center; gap: 10px; margin-bottom: 32px;
}
.hero-brand {
  font-size: 20px; font-weight: 800;
  background: linear-gradient(135deg, #f0883e, #ffa657);
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}

.hero-tagline {
  font-size: 44px; font-weight: 800; color: #e6edf3;
  line-height: 1.1; margin: 0 0 16px; letter-spacing: -1.5px;
}
.accent {
  background: linear-gradient(135deg, #f0883e, #ffa657, #ff6b35);
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}

.hero-desc {
  font-size: 16px; color: #8b949e; line-height: 1.6; margin: 0 0 28px;
}

.proof-cards {
  display: flex; gap: 12px; margin-bottom: 28px;
}
.proof {
  flex: 1;
  padding: 14px;
  background: rgba(255,255,255,0.03);
  border: 1px solid rgba(255,255,255,0.06);
  border-radius: 12px;
  text-align: center;
}
.proof-num { font-size: 28px; font-weight: 800; color: #f0883e; line-height: 1; }
.proof-label { font-size: 11px; color: #8b949e; margin-top: 4px; text-transform: uppercase; letter-spacing: 0.5px; }

.hero-agents {
  display: flex; align-items: center; gap: 6px;
}
.agent-pip {
  width: 28px; height: 28px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: 11px; font-weight: 700; color: white;
  border: 2px solid #060a13;
  margin-right: -8px;
}
.agent-label { font-size: 13px; color: #8b949e; margin-left: 16px; }

.auth-card {
  width: 100%; max-width: 400px;
  background: rgba(13,17,23,0.8);
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 20px;
  padding: 40px 36px;
  backdrop-filter: blur(20px);
  box-shadow: 0 16px 64px rgba(0,0,0,0.5), 0 0 0 1px rgba(255,255,255,0.03);
}

.auth-title {
  font-size: 24px; font-weight: 700; color: #e6edf3;
  margin: 0 0 6px; text-align: center;
}

.auth-subtitle {
  text-align: center; color: #8b949e; margin: 0 0 28px; font-size: 14px;
}

.auth-form {
  display: flex; flex-direction: column; gap: 18px;
}

.form-group {
  display: flex; flex-direction: column; gap: 6px;
}

.form-group label {
  color: #c9d1d9; font-size: 13px; font-weight: 600;
}

.input-wrap {
  position: relative;
}

.input-icon {
  position: absolute; left: 12px; top: 50%; transform: translateY(-50%);
  color: #484f58; pointer-events: none;
}

.form-group input {
  width: 100%; box-sizing: border-box;
  padding: 11px 14px 11px 38px;
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 10px;
  color: #e6edf3; font-size: 14px;
  outline: none; transition: all 0.2s;
}

.form-group input:focus {
  border-color: #f0883e;
  box-shadow: 0 0 0 3px rgba(240,136,62,0.1);
}

.form-group input::placeholder { color: #484f58; }

.auth-error {
  color: #f85149; font-size: 13px; margin: 0;
  padding: 8px 12px;
  background: rgba(248,81,73,0.1);
  border: 1px solid rgba(248,81,73,0.2);
  border-radius: 8px;
}

.auth-btn {
  display: flex; align-items: center; justify-content: center; gap: 8px;
  padding: 12px;
  background: linear-gradient(135deg, #e06030, #f0883e, #ffa657);
  color: #fff; border: none; border-radius: 10px;
  font-size: 15px; font-weight: 700;
  cursor: pointer; transition: all 0.2s;
  box-shadow: 0 4px 16px rgba(240,136,62,0.25);
}
.auth-btn:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 6px 24px rgba(240,136,62,0.35);
}
.auth-btn:disabled { opacity: 0.6; cursor: not-allowed; transform: none; }

.btn-spinner {
  width: 16px; height: 16px; border-radius: 50%;
  border: 2px solid rgba(255,255,255,0.3); border-top-color: #fff;
  animation: spin 0.7s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

.auth-switch {
  text-align: center; color: #8b949e; font-size: 13px; margin-top: 20px;
}
.auth-switch a {
  color: #f0883e; text-decoration: none; font-weight: 600;
}
.auth-switch a:hover { text-decoration: underline; }

.powered-by {
  text-align: center; font-size: 11px; color: #484f58; margin-top: 20px;
  padding-top: 16px; border-top: 1px solid rgba(255,255,255,0.04);
}
.powered-by a {
  color: #f0883e; text-decoration: none; font-weight: 600;
}
.powered-by a:hover { text-decoration: underline; }

@media (max-width: 860px) {
  .auth-layout { flex-direction: column; gap: 40px; padding: 32px 20px; }
  .auth-hero { max-width: none; text-align: center; }
  .hero-tagline { font-size: 32px; }
  .proof-cards { justify-content: center; }
  .hero-agents { justify-content: center; }
  .auth-card { max-width: 420px; }
}

@media (max-width: 480px) {
  .auth-layout { padding: 24px 14px; }
  .auth-card { padding: 28px 20px; }
  .hero-tagline { font-size: 28px; }
  .hero-desc { font-size: 14px; }
  .proof-cards { gap: 8px; }
  .proof { padding: 10px; }
  .proof-num { font-size: 22px; }
}
</style>
