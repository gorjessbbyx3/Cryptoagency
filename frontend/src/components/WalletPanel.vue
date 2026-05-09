<template>
  <div class="wallet-overlay">
    <button class="toggle-fab" @click="togglePanel" :class="{ open: panelState !== 'closed' }" title="Crypto Vault">
      <svg v-if="panelState === 'closed'" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
        <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
      </svg>
      <svg v-else width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
    </button>

    <transition name="panel-slide">
      <div v-if="panelState !== 'closed'" class="wallet-panel" :class="panelState">
        <div class="panel-header">
          <div class="panel-title">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#f0883e" stroke-width="2.5"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>
            Crypto Vault
          </div>
          <div class="panel-header-actions">
            <button class="icon-btn" @click="panelState = panelState === 'minimized' ? 'open' : 'minimized'" :title="panelState === 'minimized' ? 'Expand' : 'Minimize'">
              <svg v-if="panelState !== 'minimized'" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="4 14 10 14 10 20"/><polyline points="20 10 14 10 14 4"/><line x1="14" y1="10" x2="21" y2="3"/><line x1="3" y1="21" x2="10" y2="14"/></svg>
              <svg v-else width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="15 3 21 3 21 9"/><polyline points="9 21 3 21 3 15"/><line x1="21" y1="3" x2="14" y2="10"/><line x1="3" y1="21" x2="10" y2="14"/></svg>
            </button>
            <button class="icon-btn" @click="panelState = 'closed'" title="Close">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
            </button>
          </div>
        </div>

        <div class="panel-body" v-if="panelState === 'open'">
          <div class="chat-section" :class="{ collapsed: chatCollapsed }">
            <div class="chat-toggle-row" @click="chatCollapsed = !chatCollapsed">
              <span class="chat-toggle-label">
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#f0883e" stroke-width="2"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>
                Chat with Agents
              </span>
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" :style="{ transform: chatCollapsed ? 'rotate(-90deg)' : 'rotate(0)', transition: 'transform 0.2s' }"><polyline points="6 9 12 15 18 9"/></svg>
            </div>
            <div class="chat-messages" ref="chatMessagesRef" v-show="!chatCollapsed">
              <div v-if="chatHistory.length === 0" class="chat-empty">
                <p>Ask your AI agents about wallet management, networks, security, or portfolio strategy.</p>
              </div>
              <div v-for="(msg, i) in chatHistory" :key="i" class="chat-msg" :class="msg.role">
                <div v-if="msg.role === 'assistant'" class="chat-agent-badge" :style="{ background: getAgentColor(msg.agent_id) }">
                  {{ getAgentInitial(msg.agent_id) }}
                </div>
                <div v-if="msg.type === 'plan'" class="plan-card">
                  <div class="plan-card-header">
                    <span class="plan-card-title">⚡ Mission Plan</span>
                    <span class="plan-card-status" :class="msg.plan._status">{{ planStatusLabel(msg.plan._status) }}</span>
                  </div>
                  <div class="plan-card-summary">{{ msg.plan.summary }}</div>
                  <div v-if="msg.plan.reasoning" class="plan-card-reasoning">{{ msg.plan.reasoning }}</div>
                  <div v-if="msg.plan.warnings?.length" class="plan-warnings">
                    <div v-for="(w, wi) in msg.plan.warnings" :key="wi" class="plan-warning">⚠ {{ w }}</div>
                  </div>
                  <div v-if="msg.plan.steps?.length" class="plan-steps">
                    <div v-for="step in msg.plan.steps" :key="step.id" class="plan-step" :class="step._status">
                      <div class="plan-step-header">
                        <div class="plan-step-dot" :style="{ background: getAgentColor(step.agent_id) }">{{ getAgentInitial(step.agent_id) }}</div>
                        <div class="plan-step-action">{{ stepActionLabel(step.action) }}</div>
                        <div class="plan-step-status" :style="{ color: stepStatusColor(step._status) }">{{ stepStatusLabel(step._status) }}</div>
                      </div>
                      <div class="plan-step-label">{{ step.label }}</div>
                      <div class="plan-step-params">
                        <span v-if="step.params.chain_symbol" class="param-chip">{{ step.params.chain_symbol }}</span>
                        <span v-if="step.params.from_index !== undefined" class="param-chip">from #{{ step.params.from_index }}</span>
                        <span v-if="step.params.to_index !== undefined" class="param-chip">to #{{ step.params.to_index }}</span>
                        <span v-if="step.params.from_indices" class="param-chip">{{ step.params.from_indices.length }} wallets</span>
                        <span v-if="step.params.to_address" class="param-chip param-addr">{{ formatTo(step.params.to_address) }}</span>
                        <span v-if="step.params.amount_native" class="param-chip param-amt">{{ step.params.amount_native }} {{ step.params.chain_symbol }}</span>
                        <span v-if="step.params.to_token_symbol" class="param-chip">→ {{ step.params.to_token_symbol }}</span>
                      </div>
                      <div v-if="step._tx_hash" class="plan-step-result">
                        <a :href="step._explorer_url" target="_blank" rel="noopener" class="tx-link">tx {{ step._tx_hash.slice(0, 10) }}…</a>
                      </div>
                      <div v-if="step._error" class="plan-step-error">{{ step._error }}</div>
                    </div>
                  </div>
                  <div v-if="msg.plan._status === 'pending'" class="plan-card-actions">
                    <button class="plan-btn cancel" @click="cancelPlan(msg)">Cancel</button>
                    <button class="plan-btn approve" @click="executePlan(msg)" :disabled="!seedPhrase || msg.plan.steps?.length === 0">
                      <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" style="vertical-align:-1px;margin-right:4px"><polyline points="20 6 9 17 4 12"/></svg>
                      Approve & Execute
                    </button>
                  </div>
                  <div v-else-if="msg.plan._status === 'executing'" class="plan-card-progress">Executing… do not close this panel</div>
                </div>
                <div v-else class="chat-bubble" v-html="renderMarkdown(msg.content)"></div>
              </div>
              <div v-if="chatLoading" class="chat-msg assistant">
                <div class="chat-agent-badge" style="background:#58a6ff">A</div>
                <div class="chat-bubble chat-thinking"><span></span><span></span><span></span></div>
              </div>
            </div>
            <div class="chat-input-row" v-show="!chatCollapsed">
              <button
                class="goal-toggle"
                :class="{ active: goalMode }"
                @click="goalMode = !goalMode"
                :title="goalMode ? 'Goal mode ON — agents will propose a plan' : 'Goal mode OFF — regular chat'"
              >
                <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/></svg>
              </button>
              <input
                v-model="chatInput"
                @keydown.enter.prevent="sendChat"
                :placeholder="goalMode ? 'Set a goal — e.g. consolidate dust into wallet #0' : 'Ask about wallets, networks, security...'"
                class="chat-input"
                :disabled="chatLoading"
              />
              <button class="chat-send-btn" @click="sendChat" :disabled="chatLoading || !chatInput.trim()">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/></svg>
              </button>
            </div>
          </div>

          <div class="tab-bar">
            <button v-for="tab in tabs" :key="tab.id" class="tab-btn" :class="{ active: activeTab === tab.id }" @click="activeTab = tab.id">
              <span class="tab-icon">{{ tab.icon }}</span>
              <span class="tab-label">{{ tab.label }}</span>
            </button>
          </div>

          <div class="tab-content">
            <div v-if="activeTab === 'seed'" class="tab-pane">
              <div class="security-banner">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#3fb950" stroke-width="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
                Your seed phrase never leaves this device
              </div>
              <div class="field-group">
                <label class="field-label">Seed Phrase (12 or 24 words)</label>
                <div class="seed-input-wrap">
                  <textarea
                    v-model="seedPhrase"
                    :type="showSeed ? 'text' : 'password'"
                    class="seed-textarea"
                    :class="{ masked: !showSeed }"
                    placeholder="Enter your seed phrase words separated by spaces..."
                    rows="3"
                    autocomplete="off"
                    spellcheck="false"
                  ></textarea>
                  <button class="show-hide-btn" @click="showSeed = !showSeed" :title="showSeed ? 'Hide' : 'Show'">
                    <svg v-if="showSeed" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"/><line x1="1" y1="1" x2="23" y2="23"/></svg>
                    <svg v-else width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>
                  </button>
                </div>
                <div class="seed-word-count" v-if="seedPhrase.trim()">
                  {{ seedPhrase.trim().split(/\s+/).filter(w => w).length }} words
                  <span v-if="seedValid" class="valid-badge">✓ Valid</span>
                  <span v-else-if="seedPhrase.trim().split(/\s+/).filter(w => w).length >= 12" class="invalid-badge">⚠ Check words</span>
                </div>
              </div>
              <div class="field-group">
                <label class="field-label">Wallet Count</label>
                <div class="slider-row">
                  <input type="range" v-model.number="walletCount" min="1" max="1000" class="slider" />
                  <span class="slider-val">{{ walletCount }}</span>
                </div>
              </div>
              <div class="chain-badges">
                <span class="chain-badge evm">EVM</span>
                <span class="chain-badge sol">Solana</span>
                <span class="chain-badge tron">Tron</span>
                <span class="chain-badge-note">Native derivation across all 3 chain families</span>
              </div>
              <button class="action-btn primary" @click="loadWallets" :disabled="!seedPhrase.trim() || loading">
                <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" style="margin-right:6px;vertical-align:-2px"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>
                {{ loading ? 'Deriving wallets…' : 'Deploy Agent Swarm' }}
              </button>
              <button class="action-btn ghost" @click="clearSeed" v-if="seedPhrase">Clear Seed</button>
              <div class="seed-note">
                Drops your seed → derives wallets across EVM, Solana &amp; Tron → each AI agent autonomously scans its assigned networks and reports findings.
              </div>
            </div>

            <div v-if="activeTab === 'wallets'" class="tab-pane">
              <div v-if="wallets.length === 0" class="empty-state">
                <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#30363d" stroke-width="1.5"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>
                <p>No wallets loaded yet.<br>Go to the Seed tab to load your wallets.</p>
              </div>
              <div v-else>
                <div class="balance-card">
                  <div class="balance-card-top">
                    <select v-model.number="selectedNetworkId" class="net-select" @change="fetchBalances">
                      <option v-for="net in supportedNetworks" :key="net.id" :value="net.id">{{ net.name }} ({{ net.symbol }})</option>
                      <option v-if="supportedNetworks.length === 0" :value="0" disabled>No supported networks</option>
                    </select>
                    <button class="refresh-btn" @click="fetchBalances" :disabled="balanceLoading || !selectedNetwork" :title="'Refresh balances'">
                      <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" :class="{ spinning: balanceLoading }"><polyline points="23 4 23 10 17 10"/><polyline points="1 20 1 14 7 14"/><path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"/></svg>
                    </button>
                  </div>
                  <div class="balance-total">
                    <span class="balance-total-label">Total</span>
                    <span class="balance-total-val">{{ totalBalanceFormatted }} <span class="balance-symbol">{{ selectedNetwork?.symbol || '—' }}</span></span>
                  </div>
                  <div v-if="balanceError" class="balance-error">{{ balanceError }}</div>
                </div>
                <div class="wallets-header">
                  <span class="wallets-count">{{ wallets.length }} addresses · {{ walletsWithBalance }} funded</span>
                  <button class="small-btn" @click="exportWallets">Export CSV</button>
                </div>
                <div class="wallet-search">
                  <input v-model="walletSearch" placeholder="Search addresses..." class="search-input" />
                </div>
                <div class="wallet-list">
                  <div v-for="w in filteredWallets" :key="w.index" class="wallet-item" :class="{ funded: balances[w.index]?.value > 0 }">
                    <span class="wallet-index">#{{ w.index }}</span>
                    <div class="wallet-main">
                      <span class="wallet-addr">{{ shortAddr(w.address) }}</span>
                      <span class="wallet-balance" :class="{ has: balances[w.index]?.value > 0, loading: balances[w.index]?.loading }">
                        <template v-if="balances[w.index]?.loading">…</template>
                        <template v-else-if="balances[w.index]?.error">err</template>
                        <template v-else-if="balances[w.index]">{{ formatBal(balances[w.index].value) }} {{ selectedNetwork?.symbol }}</template>
                        <template v-else>—</template>
                      </span>
                    </div>
                    <button class="copy-btn" @click="copyAddr(w.address)" title="Copy address">
                      <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2" ry="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>
                    </button>
                    <a v-if="selectedNetwork?.explorer_url" :href="explorerUrl(w.address)" target="_blank" rel="noopener" class="copy-btn" title="View on explorer">
                      <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/></svg>
                    </a>
                  </div>
                </div>
                <div class="wallets-note">Showing {{ currentChainType.toUpperCase() }} wallets · pick a network above to switch chains</div>
              </div>
            </div>

            <div v-if="activeTab === 'swarm'" class="tab-pane">
              <div v-if="!derived" class="empty-state">
                <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#30363d" stroke-width="1.5"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>
                <p>No swarm deployed yet.<br>Drop your seed in the Seed tab to deploy your AI agents.</p>
              </div>
              <div v-else>
                <div class="swarm-header">
                  <div>
                    <div class="swarm-title">Agent Swarm</div>
                    <div class="swarm-sub">{{ Object.values(swarmStatus).filter(s => s.state === 'done').length }}/{{ cryptoAgents.length }} agents reported</div>
                  </div>
                  <button class="small-btn" @click="deploySwarm" :disabled="swarmRunning">
                    {{ swarmRunning ? 'Scanning…' : 'Re-scan' }}
                  </button>
                </div>

                <div class="agent-cards">
                  <div v-for="agent in cryptoAgents" :key="agent.id" class="agent-card" :class="swarmStatus[agent.id]?.state">
                    <div class="agent-card-header">
                      <div class="agent-card-dot" :style="{ background: agent.color }">{{ agent.avatar || agent.id[0].toUpperCase() }}</div>
                      <div class="agent-card-info">
                        <div class="agent-card-name" :style="{ color: agent.color }">{{ agent.name.split('—')[0].trim() }}</div>
                        <div class="agent-card-role">{{ agent.role }}</div>
                      </div>
                      <div class="agent-card-status" :style="{ color: agentStatusColor(swarmStatus[agent.id]?.state) }">
                        <span class="status-dot" :style="{ background: agentStatusColor(swarmStatus[agent.id]?.state), boxShadow: swarmStatus[agent.id]?.state === 'scanning' ? '0 0 8px ' + agentStatusColor(swarmStatus[agent.id]?.state) : 'none' }"></span>
                        {{ agentStatusLabel(swarmStatus[agent.id]?.state || 'idle') }}
                      </div>
                    </div>
                    <div class="agent-card-nets" v-if="swarmStatus[agent.id]?.networks?.length">
                      <span v-for="n in swarmStatus[agent.id].networks" :key="n.id" class="net-pill">{{ n.symbol }}</span>
                    </div>
                    <div v-if="swarmStatus[agent.id]?.state === 'scanning'" class="agent-progress">
                      <div class="agent-progress-bar" :style="{ width: ((swarmStatus[agent.id].scanned / Math.max(1, swarmStatus[agent.id].total)) * 100) + '%' }"></div>
                      <span class="agent-progress-label">{{ swarmStatus[agent.id].scanned }}/{{ swarmStatus[agent.id].total }} scanned</span>
                    </div>
                    <div v-else-if="swarmStatus[agent.id]?.state === 'done'" class="agent-findings">
                      <div v-if="swarmStatus[agent.id].findings.funded === 0 && swarmStatus[agent.id].errors === 0" class="agent-finding-empty">
                        No funded addresses found · {{ swarmStatus[agent.id].scanned }} scanned cleanly
                      </div>
                      <div v-else-if="swarmStatus[agent.id].findings.funded === 0 && swarmStatus[agent.id].errors > 0" class="agent-finding-error">
                        ⚠ {{ swarmStatus[agent.id].errors }} of {{ swarmStatus[agent.id].scanned }} balance checks failed.
                        <span v-if="swarmStatus[agent.id].lastError" class="agent-finding-error-detail">Last error — {{ swarmStatus[agent.id].lastError }}</span>
                        <div class="agent-finding-error-fix">RPC may be CORS-blocked or rate-limited. Edit the network in the Networks tab.</div>
                      </div>
                      <div v-else>
                        <div class="agent-finding-row">
                          <span class="agent-finding-label">Funded</span>
                          <span class="agent-finding-val">{{ swarmStatus[agent.id].findings.funded }} addresses</span>
                        </div>
                        <div class="agent-finding-row" v-for="(line, i) in agentTotalsList(swarmStatus[agent.id])" :key="i">
                          <span class="agent-finding-label">Holding</span>
                          <span class="agent-finding-val accent">{{ line }}</span>
                        </div>
                        <div v-if="swarmStatus[agent.id].errors > 0" class="agent-finding-warn">
                          ⚠ {{ swarmStatus[agent.id].errors }} balance check{{ swarmStatus[agent.id].errors === 1 ? '' : 's' }} failed
                        </div>
                      </div>
                    </div>
                    <div v-else-if="swarmStatus[agent.id]?.state === 'skipped'" class="agent-skipped">
                      No networks assigned — go to Agents tab to assign.
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div v-if="activeTab === 'networks'" class="tab-pane">
              <div class="section-header">
                <span class="section-title">Networks</span>
                <button class="small-btn" @click="showAddNetwork = !showAddNetwork">
                  {{ showAddNetwork ? 'Cancel' : '+ Add Network' }}
                </button>
              </div>

              <div v-if="showAddNetwork" class="add-network-form">
                <input v-model="newNet.name" placeholder="Network name (e.g. Avalanche)" class="form-input" />
                <input v-model="newNet.symbol" placeholder="Symbol (e.g. AVAX)" class="form-input" />
                <input v-model="newNet.chain_id" placeholder="Chain ID (e.g. 43114)" class="form-input" />
                <input v-model="newNet.rpc_url" placeholder="RPC URL (optional)" class="form-input" />
                <input v-model="newNet.explorer_url" placeholder="Explorer URL (optional)" class="form-input" />
                <select v-model="newNet.network_type" class="select-input">
                  <option value="evm">EVM Compatible</option>
                  <option value="bitcoin">Bitcoin</option>
                  <option value="solana">Solana</option>
                  <option value="other">Other</option>
                </select>
                <button class="action-btn primary" @click="addNetwork" :disabled="!newNet.name || !newNet.symbol">Add Network</button>
              </div>

              <div class="network-list">
                <div v-if="networks.length === 0 && !networksLoading" class="empty-state">
                  <p>No networks yet. Add your first network above.</p>
                </div>
                <div v-for="net in networks" :key="net.id" class="network-item">
                  <div class="net-icon" :style="{ background: netColor(net.network_type) }">
                    {{ net.symbol[0] }}
                  </div>
                  <div class="net-info">
                    <div class="net-name">{{ net.name }}</div>
                    <div class="net-meta">{{ net.symbol }} {{ net.chain_id ? `· Chain ${net.chain_id}` : '' }} · {{ net.network_type }}</div>
                  </div>
                  <button class="delete-btn" @click="deleteNetwork(net.id)" title="Remove">×</button>
                </div>
              </div>
            </div>

            <div v-if="activeTab === 'agents'" class="tab-pane">
              <div class="section-header">
                <span class="section-title">Agent Assignments</span>
                <button class="small-btn" @click="saveAllAssignments" :disabled="savingAssignments">
                  {{ savingAssignments ? 'Saving…' : 'Save All' }}
                </button>
              </div>
              <p class="section-desc">Assign networks to each agent. Agents can manage multiple networks.</p>

              <div v-if="networks.length === 0" class="empty-state">
                <p>Add networks first in the Networks tab.</p>
              </div>

              <div v-for="agent in cryptoAgents" :key="agent.id" class="agent-assign-row">
                <div class="agent-assign-header">
                  <div class="agent-dot" :style="{ background: agent.color }"></div>
                  <div class="agent-assign-info">
                    <div class="agent-assign-name" :style="{ color: agent.color }">{{ agent.name.split('—')[0].trim() }}</div>
                    <div class="agent-assign-role">{{ agent.role }}</div>
                  </div>
                </div>
                <div class="network-chips">
                  <label v-for="net in networks" :key="net.id" class="net-chip" :class="{ selected: isAssigned(agent.id, net.id) }">
                    <input type="checkbox" :checked="isAssigned(agent.id, net.id)" @change="toggleAssignment(agent.id, net.id)" style="display:none" />
                    {{ net.symbol }}
                  </label>
                  <span v-if="networks.length === 0" class="no-networks-hint">No networks</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div class="minimized-tabs" v-if="panelState === 'minimized'">
          <button v-for="tab in tabs" :key="tab.id" class="mini-tab" @click="activeTab = tab.id; panelState = 'open'">
            <span class="mini-tab-icon">{{ tab.icon }}</span>
          </button>
        </div>
      </div>
    </transition>

    <div v-if="copiedAddr" class="copy-toast">Copied!</div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick, watch } from 'vue'
import { apiFetch } from '../utils/auth'

const panelState = ref('closed')
const activeTab = ref('seed')
const chatCollapsed = ref(false)
const chatInput = ref('')
const chatHistory = ref([])
const chatLoading = ref(false)
const chatMessagesRef = ref(null)
const goalMode = ref(false)

const seedPhrase = ref('')
const showSeed = ref(false)
const walletCount = ref(10)
const wallets = ref([]) // currently displayed list (depends on selected network's chain type)
const walletsByChain = ref({ evm: [], solana: [], tron: [], bitcoin: [] })
const derived = ref(false)
const loading = ref(false)
const walletSearch = ref('')
const copiedAddr = ref(false)

const swarmStatus = ref({}) // agent_id → { state, networks, findings:{funded,totalsBySymbol}, error }
const swarmRunning = ref(false)
const swarmStartedAt = ref(null)

const networks = ref([])
const networksLoading = ref(false)
const showAddNetwork = ref(false)
const newNet = ref({ name: '', symbol: '', chain_id: '', rpc_url: '', explorer_url: '', network_type: 'evm' })

const selectedNetworkId = ref(null)
const balances = ref({})
const balanceLoading = ref(false)
const balanceError = ref('')

const assignments = ref({})
const savingAssignments = ref(false)
const cryptoAgents = ref([])

const tabs = [
  { id: 'seed', label: 'Seed', icon: '🔑' },
  { id: 'swarm', label: 'Swarm', icon: '⚡' },
  { id: 'wallets', label: 'Wallets', icon: '👛' },
  { id: 'networks', label: 'Networks', icon: '🌐' },
  { id: 'agents', label: 'Agents', icon: '🤖' },
]

const AGENT_COLORS = {
  chain_commander: '#58a6ff',
  eth_analyst: '#f0883e',
  btc_sentinel: '#ffa657',
  sol_guardian: '#a371f7',
  polygon_warden: '#79c0ff',
  defi_auditor: '#d2a8ff',
  bridge_broker: '#f778ba',
  yield_oracle: '#ffa657',
}

function getAgentColor(id) { return AGENT_COLORS[id] || '#8b949e' }
function getAgentInitial(id) {
  const a = cryptoAgents.value.find(a => a.id === id)
  return a?.avatar || id?.[0]?.toUpperCase() || 'A'
}

function togglePanel() {
  panelState.value = panelState.value === 'closed' ? 'open' : 'closed'
}

function renderMarkdown(text) {
  if (!text) return ''
  return text
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.+?)\*/g, '<em>$1</em>')
    .replace(/\n/g, '<br>')
}

async function sendChat() {
  const msg = chatInput.value.trim()
  if (!msg || chatLoading.value) return
  chatHistory.value.push({ role: 'user', content: msg })
  chatInput.value = ''
  chatLoading.value = true
  scrollChat()
  try {
    if (goalMode.value) {
      await sendGoal(msg)
    } else {
      const res = await apiFetch('/api/wallet/chat', {
        method: 'POST',
        body: JSON.stringify({
          message: msg,
          history: chatHistory.value.slice(-8).map(m => ({ role: m.role, content: m.content }))
        })
      })
      const data = await res.json()
      chatHistory.value.push({ role: 'assistant', content: data.reply, agent_id: data.agent_id })
    }
  } catch {
    chatHistory.value.push({ role: 'assistant', content: 'Connection error. Please try again.', agent_id: 'chain_commander' })
  } finally {
    chatLoading.value = false
    scrollChat()
  }
}

async function sendGoal(goalText) {
  // Build a balance lookup keyed by `${chain_type}:${networkName}:${address}`
  // sourced from the most recent swarm scan (covers every assigned chain) PLUS
  // any live balances for the currently-selected network in the Wallets tab.
  const balanceMap = new Map()
  for (const status of Object.values(swarmStatus.value)) {
    if (!status || typeof status !== 'object' || !status.findings) continue
    for (const f of (status.findings.fundedAddresses || [])) {
      balanceMap.set(`${f.network}:${f.address}`, f.value)
    }
  }
  if (selectedNetwork.value) {
    for (const w of (walletsByChain.value[selectedNetwork.value.network_type] || [])) {
      const b = balances.value[w.index]
      if (b && typeof b.value === 'number') {
        balanceMap.set(`${selectedNetwork.value.name}:${w.address}`, b.value)
      }
    }
  }

  const walletSnapshot = []
  // Funded wallets first so they fit in the snapshot cap
  const fundedRows = []
  const otherRows = []
  for (const net of supportedNetworks.value) {
    const list = walletsByChain.value[net.network_type] || []
    for (const w of list) {
      const bal = balanceMap.get(`${net.name}:${w.address}`) || 0
      const row = {
        index: w.index,
        address: w.address,
        chain_type: net.network_type,
        symbol: net.symbol,
        network_name: net.name,
        balance: bal,
      }
      ;(bal > 0 ? fundedRows : otherRows).push(row)
    }
  }
  walletSnapshot.push(...fundedRows.slice(0, 40))
  walletSnapshot.push(...otherRows.slice(0, Math.max(0, 60 - walletSnapshot.length)))

  const res = await apiFetch('/api/wallet/goal', {
    method: 'POST',
    body: JSON.stringify({
      goal: goalText,
      wallets: walletSnapshot,
      networks: supportedNetworks.value.map(n => ({ name: n.name, symbol: n.symbol, chain_id: n.chain_id, network_type: n.network_type })),
      history: chatHistory.value.slice(-6).filter(m => !m.type).map(m => ({ role: m.role, content: m.content }))
    })
  })
  const data = await res.json()
  const plan = data.plan || {}
  // Annotate steps with status fields for the UI
  ;(plan.steps || []).forEach(s => { s._status = 'pending' })
  plan._status = 'pending'
  chatHistory.value.push({
    role: 'assistant',
    type: 'plan',
    agent_id: plan.agent_id || 'chain_commander',
    content: plan.summary || 'Plan',
    plan,
  })
}

function planStatusLabel(s) {
  return { pending: 'awaiting approval', executing: 'in progress', complete: 'complete', cancelled: 'cancelled', failed: 'failed' }[s] || s
}
function stepActionLabel(a) {
  return { send: 'SEND', swap: 'SWAP', consolidate: 'CONSOLIDATE' }[a] || a?.toUpperCase()
}
function stepStatusLabel(s) {
  if (!s) return 'pending'
  return { pending: 'pending', executing: 'executing', sent: 'sent', complete: 'sent', failed: 'failed', skipped: 'skipped' }[s] || s
}
function stepStatusColor(s) {
  return { pending: '#8b949e', executing: '#58a6ff', sent: '#3fb950', complete: '#3fb950', failed: '#f85149', skipped: '#6e7681' }[s] || '#8b949e'
}
function formatTo(addr) {
  if (!addr) return ''
  if (addr.startsWith('wallet:')) return `wallet #${addr.slice(7)}`
  return shortAddr(addr)
}

function cancelPlan(msg) {
  msg.plan._status = 'cancelled'
  chatHistory.value = [...chatHistory.value]
}

async function executePlan(msg) {
  if (!seedPhrase.value.trim()) {
    alert('Drop your seed phrase in the Seed tab before approving any plan.')
    return
  }
  msg.plan._status = 'executing'
  chatHistory.value = [...chatHistory.value]
  const { executeStep, validatePlan } = await import('../utils/executor')

  const ctx = {
    seedPhrase: seedPhrase.value.trim(),
    networks: networks.value,
    walletsByChain: walletsByChain.value,
  }
  const validationErrors = validatePlan(msg.plan, ctx)
  if (validationErrors.length > 0) {
    msg.plan._status = 'failed'
    msg.plan.warnings = [...(msg.plan.warnings || []), ...validationErrors]
    chatHistory.value = [...chatHistory.value]
    return
  }

  let anyFailed = false
  for (const step of (msg.plan.steps || [])) {
    step._status = 'executing'
    chatHistory.value = [...chatHistory.value]
    try {
      const result = await executeStep(step, ctx, () => {
        chatHistory.value = [...chatHistory.value]
      })
      step._status = 'sent'
      step._tx_hash = result.tx_hash
      step._explorer_url = result.explorer_url
    } catch (e) {
      step._status = 'failed'
      step._error = e?.message || String(e)
      anyFailed = true
    }
    chatHistory.value = [...chatHistory.value]
    scrollChat()
  }
  msg.plan._status = anyFailed ? 'failed' : 'complete'
  chatHistory.value = [...chatHistory.value]
  scrollChat()
}

function scrollChat() {
  nextTick(() => {
    if (chatMessagesRef.value) chatMessagesRef.value.scrollTop = chatMessagesRef.value.scrollHeight
  })
}

const seedValid = computed(() => {
  const words = seedPhrase.value.trim().split(/\s+/).filter(w => w)
  return words.length === 12 || words.length === 24
})

async function loadWallets() {
  const phrase = seedPhrase.value.trim()
  if (!phrase) return
  loading.value = true
  wallets.value = []
  walletsByChain.value = { evm: [], solana: [], tron: [], bitcoin: [] }
  balances.value = {}
  derived.value = false
  try {
    const { deriveAll } = await import('../utils/chains')
    const all = await deriveAll(phrase, walletCount.value)
    walletsByChain.value = all
    derived.value = true
    syncDisplayedWallets()
    activeTab.value = 'swarm'
    // Auto-deploy the swarm right after derivation
    deploySwarm()
  } catch (e) {
    console.error(e)
    alert('Invalid seed phrase or derivation error. Please check your words and try again.')
  } finally {
    loading.value = false
  }
}

function syncDisplayedWallets() {
  const t = currentChainType.value
  wallets.value = walletsByChain.value[t] || []
}

const supportedNetworks = computed(() => networks.value.filter(n => ['evm', 'solana', 'tron'].includes(n.network_type) && n.rpc_url))
const evmNetworks = supportedNetworks // backwards-compat alias
const selectedNetwork = computed(() => networks.value.find(n => n.id === selectedNetworkId.value) || null)
const currentChainType = computed(() => selectedNetwork.value?.network_type || 'evm')
const totalBalance = computed(() => {
  let sum = 0
  for (const k in balances.value) {
    const b = balances.value[k]
    if (b && typeof b.value === 'number') sum += b.value
  }
  return sum
})
const totalBalanceFormatted = computed(() => formatBal(totalBalance.value))
const walletsWithBalance = computed(() => Object.values(balances.value).filter(b => b?.value > 0).length)

function shortAddr(a) { return a ? `${a.slice(0,6)}…${a.slice(-4)}` : '' }
function formatBal(v) {
  if (v == null || isNaN(v)) return '0'
  if (v === 0) return '0'
  if (v < 0.0001) return '<0.0001'
  if (v < 1) return v.toFixed(4)
  if (v < 1000) return v.toFixed(3)
  return v.toLocaleString(undefined, { maximumFractionDigits: 2 })
}
function explorerUrl(addr) {
  const base = selectedNetwork.value?.explorer_url
  if (!base) return '#'
  return `${base.replace(/\/$/, '')}/address/${addr}`
}

async function fetchBalances() {
  const net = selectedNetwork.value
  if (!net || !net.rpc_url || wallets.value.length === 0) return
  balanceLoading.value = true
  balanceError.value = ''
  const fetchToken = Date.now()
  balances.value._token = fetchToken
  try {
    const { fetchBalance } = await import('../utils/chains')
    const next = {}
    for (const w of wallets.value) next[w.index] = { loading: true }
    balances.value = { ...next, _token: fetchToken }
    // Solana/Tron RPCs rate-limit harder than EVM — use small batches
    const BATCH = net.network_type === 'evm' ? 8 : 4
    for (let i = 0; i < wallets.value.length; i += BATCH) {
      if (balances.value._token !== fetchToken) return
      const chunk = wallets.value.slice(i, i + BATCH)
      const results = await Promise.allSettled(
        chunk.map(w => fetchBalance(net, w.address))
      )
      const updated = { ...balances.value }
      chunk.forEach((w, idx) => {
        const r = results[idx]
        if (r.status === 'fulfilled') {
          updated[w.index] = { value: Number(r.value) || 0 }
        } else {
          updated[w.index] = { error: true }
        }
      })
      balances.value = updated
    }
  } catch (e) {
    balanceError.value = `Could not reach ${net.name} RPC. Check the network's RPC URL.`
  } finally {
    balanceLoading.value = false
  }
}

// ---------------------------------------------------------------------------
// Agent swarm — each agent independently scans its assigned networks
// ---------------------------------------------------------------------------

function chainTypeFor(net) {
  return net?.network_type || 'evm'
}

async function deploySwarm() {
  if (swarmRunning.value) return
  if (!derived.value) return
  swarmRunning.value = true
  const runToken = Date.now()
  swarmStartedAt.value = runToken
  swarmStatus.value = { _token: runToken }
  const { fetchBalance } = await import('../utils/chains')

  // Initialize status for every agent
  for (const agent of cryptoAgents.value) {
    const netIds = assignments.value[agent.id] || []
    const agentNets = netIds
      .map(id => networks.value.find(n => n.id === id))
      .filter(n => n && n.rpc_url && ['evm', 'solana', 'tron'].includes(n.network_type))
    swarmStatus.value[agent.id] = {
      state: agentNets.length === 0 ? 'skipped' : 'idle',
      networks: agentNets,
      scanned: 0,
      errors: 0,
      errorsByNetwork: {},
      lastError: null,
      total: agentNets.length * walletCount.value,
      findings: { funded: 0, totalsBySymbol: {}, fundedAddresses: [] },
      error: null,
    }
  }

  // Run all agents in parallel — each tagged with this run's token
  await Promise.all(cryptoAgents.value.map(agent => runAgentScan(agent, fetchBalance, runToken)))

  if (swarmStatus.value._token === runToken) swarmRunning.value = false
}

async function runAgentScan(agent, fetchBalance, runToken) {
  const status = swarmStatus.value[agent.id]
  if (!status || status.state === 'skipped') return
  status.state = 'scanning'
  swarmStatus.value = { ...swarmStatus.value }

  for (const net of status.networks) {
    if (swarmStatus.value._token !== runToken) return // stale run aborted
    const chainType = chainTypeFor(net)
    const list = walletsByChain.value[chainType] || []
    if (list.length === 0) continue
    const BATCH = chainType === 'evm' ? 8 : 4
    for (let i = 0; i < list.length; i += BATCH) {
      if (swarmStatus.value._token !== runToken) return
      const chunk = list.slice(i, i + BATCH)
      const results = await Promise.allSettled(
        chunk.map(w => fetchBalance(net, w.address))
      )
      if (swarmStatus.value._token !== runToken) return
      results.forEach((r, idx) => {
        status.scanned++
        if (r.status === 'rejected') {
          status.errors++
          status.errorsByNetwork[net.symbol] = (status.errorsByNetwork[net.symbol] || 0) + 1
          const msg = r.reason?.message || String(r.reason || 'unknown error')
          status.lastError = `${net.symbol}: ${msg.slice(0, 120)}`
          if (status.errors <= 3) {
            console.warn(`[swarm] ${agent.id} ${net.symbol} balance error for ${chunk[idx].address}:`, r.reason)
          }
        } else if (r.value > 0) {
          status.findings.funded++
          const sym = net.symbol
          status.findings.totalsBySymbol[sym] = (status.findings.totalsBySymbol[sym] || 0) + r.value
          if (status.findings.fundedAddresses.length < 5) {
            status.findings.fundedAddresses.push({
              address: chunk[idx].address,
              network: net.name,
              symbol: sym,
              value: r.value,
            })
          }
        }
      })
      swarmStatus.value = { ...swarmStatus.value }
    }
  }
  if (swarmStatus.value._token !== runToken) return
  status.state = 'done'
  swarmStatus.value = { ...swarmStatus.value }

  // Post a chat summary from this agent (only for the live run)
  postAgentReport(agent, status)
}

function postAgentReport(agent, status) {
  const f = status.findings
  const totals = Object.entries(f.totalsBySymbol)
    .map(([s, v]) => `${formatBal(v)} ${s}`)
    .join(' · ')
  const nets = status.networks.map(n => n.symbol).join(', ')
  let msg
  if (f.funded === 0) {
    msg = `**Scan complete** on ${nets || 'no networks'}. No funded addresses out of ${status.total} scanned. Vault is clean — recommend monitoring for incoming activity.`
  } else {
    msg = `**Scan complete** on ${nets}. Found **${f.funded} funded address${f.funded === 1 ? '' : 'es'}** holding ${totals}. Top: ${f.fundedAddresses.slice(0, 3).map(a => `${formatBal(a.value)} ${a.symbol} on ${a.network}`).join(' · ')}.`
  }
  chatHistory.value.push({ role: 'assistant', content: msg, agent_id: agent.id })
  scrollChat()
}

function agentStatusLabel(s) {
  return { idle: 'queued', scanning: 'scanning', done: 'complete', skipped: 'no networks' }[s] || s
}
function agentStatusColor(s) {
  return { idle: '#8b949e', scanning: '#58a6ff', done: '#3fb950', skipped: '#6e7681' }[s] || '#8b949e'
}
function agentTotalsList(status) {
  return Object.entries(status?.findings?.totalsBySymbol || {}).map(([s, v]) => `${formatBal(v)} ${s}`)
}

function clearSeed() {
  seedPhrase.value = ''
  wallets.value = []
  showSeed.value = false
}

const filteredWallets = computed(() => {
  if (!walletSearch.value) return wallets.value
  const q = walletSearch.value.toLowerCase()
  return wallets.value.filter(w => w.address.toLowerCase().includes(q))
})

async function copyAddr(addr) {
  try {
    await navigator.clipboard.writeText(addr)
    copiedAddr.value = true
    setTimeout(() => { copiedAddr.value = false }, 1500)
  } catch {}
}

function exportWallets() {
  const lines = ['Index,Address', ...wallets.value.map(w => `${w.index},${w.address}`)]
  const blob = new Blob([lines.join('\n')], { type: 'text/csv' })
  const a = document.createElement('a')
  a.href = URL.createObjectURL(blob)
  a.download = 'wallets.csv'
  a.click()
}

function netColor(type) {
  return { evm: '#3fb950', bitcoin: '#ffa657', solana: '#a371f7', other: '#58a6ff' }[type] || '#8b949e'
}

async function loadNetworks() {
  networksLoading.value = true
  try {
    const res = await apiFetch('/api/wallet/networks')
    const data = await res.json()
    networks.value = data.networks || []
    if (!selectedNetworkId.value && evmNetworks.value.length > 0) {
      selectedNetworkId.value = evmNetworks.value[0].id
    }
  } catch {} finally { networksLoading.value = false }
}

watch(selectedNetworkId, () => {
  balances.value = {}
  syncDisplayedWallets()
  if (selectedNetwork.value && wallets.value.length > 0) fetchBalances()
})

async function addNetwork() {
  try {
    const res = await apiFetch('/api/wallet/networks', {
      method: 'POST',
      body: JSON.stringify(newNet.value)
    })
    const data = await res.json()
    networks.value.push(data.network)
    newNet.value = { name: '', symbol: '', chain_id: '', rpc_url: '', explorer_url: '', network_type: 'evm' }
    showAddNetwork.value = false
  } catch {}
}

async function deleteNetwork(id) {
  if (!confirm('Remove this network?')) return
  await apiFetch(`/api/wallet/networks/${id}`, { method: 'DELETE' })
  networks.value = networks.value.filter(n => n.id !== id)
  for (const aid in assignments.value) {
    assignments.value[aid] = assignments.value[aid].filter(nid => nid !== id)
  }
}

async function loadAssignments() {
  try {
    const res = await apiFetch('/api/wallet/agent-assignments')
    const data = await res.json()
    assignments.value = data.assignments || {}
  } catch {}
}

function isAssigned(agentId, networkId) {
  return (assignments.value[agentId] || []).includes(networkId)
}

function toggleAssignment(agentId, networkId) {
  if (!assignments.value[agentId]) assignments.value[agentId] = []
  const idx = assignments.value[agentId].indexOf(networkId)
  if (idx === -1) assignments.value[agentId].push(networkId)
  else assignments.value[agentId].splice(idx, 1)
}

async function saveAllAssignments() {
  savingAssignments.value = true
  try {
    const promises = Object.entries(assignments.value).map(([agentId, networkIds]) =>
      apiFetch('/api/wallet/agent-assignments', {
        method: 'POST',
        body: JSON.stringify({ agent_id: agentId, network_ids: networkIds })
      })
    )
    await Promise.all(promises)
  } catch {} finally { savingAssignments.value = false }
}

async function loadAgents() {
  try {
    const res = await apiFetch('/api/wallet/team/agents')
    const data = await res.json()
    cryptoAgents.value = data.agents || []
  } catch {}
}

onMounted(() => {
  loadNetworks()
  loadAssignments()
  loadAgents()
})
</script>

<style scoped>
.wallet-overlay {
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 100;
}

.toggle-fab {
  position: absolute;
  bottom: 24px;
  right: 24px;
  width: 52px;
  height: 52px;
  border-radius: 50%;
  background: linear-gradient(135deg, #f0883e, #ffa657);
  border: none;
  color: #0d1117;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 20px rgba(240, 136, 62, 0.4), 0 2px 8px rgba(0,0,0,0.4);
  pointer-events: all;
  transition: all 0.25s cubic-bezier(0.34, 1.56, 0.64, 1);
  z-index: 110;
}

.toggle-fab:hover {
  transform: scale(1.08);
  box-shadow: 0 6px 28px rgba(240, 136, 62, 0.55), 0 2px 10px rgba(0,0,0,0.5);
}

.toggle-fab.open {
  background: rgba(22, 27, 34, 0.95);
  border: 1px solid rgba(255,255,255,0.12);
  color: #c9d1d9;
  box-shadow: 0 4px 16px rgba(0,0,0,0.5);
}

.wallet-panel {
  position: absolute;
  background: linear-gradient(180deg, #0d1117 0%, #0a0e17 100%);
  border: 1px solid rgba(240, 136, 62, 0.18);
  display: flex;
  flex-direction: column;
  pointer-events: all;
  overflow: hidden;
  box-shadow: -4px 0 40px rgba(0,0,0,0.6), 0 0 0 1px rgba(255,255,255,0.04);
}

@media (min-width: 768px) {
  .wallet-panel {
    top: 48px;
    right: 0;
    bottom: 0;
    width: 380px;
    border-top: none;
    border-right: none;
    border-radius: 12px 0 0 0;
  }

  .wallet-panel.minimized {
    width: 56px;
    overflow: hidden;
  }
}

@media (max-width: 767px) {
  .wallet-panel {
    left: 0;
    right: 0;
    bottom: 0;
    top: auto;
    height: 70vh;
    border-bottom: none;
    border-left: none;
    border-right: none;
    border-radius: 16px 16px 0 0;
  }

  .wallet-panel.minimized {
    height: 56px;
  }

  .toggle-fab {
    bottom: 16px;
    right: 16px;
  }
}

.panel-slide-enter-active,
.panel-slide-leave-active {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

@media (min-width: 768px) {
  .panel-slide-enter-from,
  .panel-slide-leave-to {
    transform: translateX(100%);
    opacity: 0;
  }
}

@media (max-width: 767px) {
  .panel-slide-enter-from,
  .panel-slide-leave-to {
    transform: translateY(100%);
    opacity: 0;
  }
}

.panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 14px;
  border-bottom: 1px solid rgba(255,255,255,0.06);
  background: rgba(240, 136, 62, 0.04);
  flex-shrink: 0;
}

.panel-title {
  font-size: 13px;
  font-weight: 700;
  color: #e6edf3;
  display: flex;
  align-items: center;
  gap: 6px;
}

.panel-header-actions {
  display: flex;
  gap: 4px;
}

.icon-btn {
  width: 28px;
  height: 28px;
  border-radius: 7px;
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.07);
  color: #8b949e;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.15s;
  padding: 0;
}

.icon-btn:hover { background: rgba(255,255,255,0.08); color: #e6edf3; }

.panel-body {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.chat-section {
  flex-shrink: 0;
  border-bottom: 1px solid rgba(255,255,255,0.06);
  display: flex;
  flex-direction: column;
  max-height: 260px;
  transition: max-height 0.3s ease;
}

.chat-section.collapsed {
  max-height: 36px;
}

.chat-toggle-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 14px;
  cursor: pointer;
  flex-shrink: 0;
}

.chat-toggle-row:hover { background: rgba(255,255,255,0.02); }

.chat-toggle-label {
  font-size: 11px;
  font-weight: 700;
  color: #8b949e;
  letter-spacing: 0.5px;
  display: flex;
  align-items: center;
  gap: 6px;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 8px 12px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  min-height: 0;
}

.chat-empty p {
  font-size: 12px;
  color: #484f58;
  text-align: center;
  line-height: 1.6;
  margin: 12px 0;
}

.chat-msg {
  display: flex;
  gap: 8px;
  align-items: flex-start;
}

.chat-msg.user {
  flex-direction: row-reverse;
}

.chat-agent-badge {
  width: 22px;
  height: 22px;
  border-radius: 50%;
  font-size: 9px;
  font-weight: 800;
  color: #0d1117;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.chat-bubble {
  font-size: 12px;
  line-height: 1.6;
  padding: 7px 10px;
  border-radius: 12px;
  max-width: calc(100% - 36px);
  word-break: break-word;
}

.chat-msg.user .chat-bubble {
  background: linear-gradient(135deg, rgba(240,136,62,0.2), rgba(255,166,87,0.15));
  border: 1px solid rgba(240,136,62,0.2);
  color: #e6edf3;
  border-radius: 12px 12px 2px 12px;
}

.chat-msg.assistant .chat-bubble {
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.06);
  color: #c9d1d9;
  border-radius: 2px 12px 12px 12px;
}

.chat-thinking {
  display: flex;
  gap: 4px;
  align-items: center;
  padding: 10px 14px;
}

.chat-thinking span {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: #8b949e;
  animation: dotBounce 1.2s ease-in-out infinite;
}
.chat-thinking span:nth-child(2) { animation-delay: 0.2s; }
.chat-thinking span:nth-child(3) { animation-delay: 0.4s; }

@keyframes dotBounce {
  0%, 80%, 100% { transform: scale(0.7); opacity: 0.5; }
  40% { transform: scale(1.2); opacity: 1; }
}

.chat-input-row {
  display: flex;
  gap: 6px;
  padding: 8px 12px;
  flex-shrink: 0;
}

.chat-input {
  flex: 1;
  background: rgba(255,255,255,0.05);
  border: 1px solid rgba(255,255,255,0.1);
  border-radius: 8px;
  padding: 7px 10px;
  color: #e6edf3;
  font-size: 12px;
  font-family: inherit;
  outline: none;
  transition: border-color 0.2s;
}

.chat-input:focus { border-color: rgba(240,136,62,0.4); }
.chat-input::placeholder { color: #484f58; }

.chat-send-btn {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  background: linear-gradient(135deg, #f0883e, #ffa657);
  border: none;
  color: #0d1117;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: opacity 0.2s;
  padding: 0;
  flex-shrink: 0;
}

.chat-send-btn:disabled { opacity: 0.4; cursor: not-allowed; }
.chat-send-btn:not(:disabled):hover { opacity: 0.85; }

.tab-bar {
  display: flex;
  border-bottom: 1px solid rgba(255,255,255,0.06);
  flex-shrink: 0;
}

.tab-btn {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
  padding: 7px 4px;
  background: none;
  border: none;
  border-bottom: 2px solid transparent;
  color: #484f58;
  cursor: pointer;
  transition: all 0.15s;
  font-family: inherit;
}

.tab-btn:hover { color: #8b949e; background: rgba(255,255,255,0.02); }

.tab-btn.active {
  color: #f0883e;
  border-bottom-color: #f0883e;
}

.tab-icon { font-size: 14px; }
.tab-label { font-size: 9px; font-weight: 700; letter-spacing: 0.3px; }

.tab-content {
  flex: 1;
  overflow-y: auto;
  min-height: 0;
}

.tab-pane {
  padding: 14px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.security-banner {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  background: rgba(63, 185, 80, 0.08);
  border: 1px solid rgba(63, 185, 80, 0.2);
  border-radius: 8px;
  font-size: 11px;
  color: #3fb950;
  font-weight: 600;
}

.field-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.field-label {
  font-size: 10px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.8px;
  color: #484f58;
}

.seed-input-wrap {
  position: relative;
}

.seed-textarea {
  width: 100%;
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.1);
  border-radius: 8px;
  padding: 10px 38px 10px 10px;
  color: #e6edf3;
  font-size: 13px;
  font-family: 'Courier New', monospace;
  resize: vertical;
  outline: none;
  transition: border-color 0.2s;
  box-sizing: border-box;
}

.seed-textarea.masked {
  -webkit-text-security: disc;
  text-security: disc;
  font-size: 16px;
}

.seed-textarea:focus { border-color: rgba(240,136,62,0.4); }

.show-hide-btn {
  position: absolute;
  top: 8px;
  right: 8px;
  background: none;
  border: none;
  color: #8b949e;
  cursor: pointer;
  padding: 4px;
  border-radius: 4px;
  display: flex;
  align-items: center;
}

.show-hide-btn:hover { color: #e6edf3; }

.seed-word-count {
  font-size: 11px;
  color: #8b949e;
  display: flex;
  align-items: center;
  gap: 6px;
}

.valid-badge {
  font-size: 10px;
  color: #3fb950;
  font-weight: 700;
}

.invalid-badge {
  font-size: 10px;
  color: #f85149;
  font-weight: 700;
}

.slider-row {
  display: flex;
  align-items: center;
  gap: 10px;
}

.slider {
  flex: 1;
  accent-color: #f0883e;
}

.slider-val {
  font-size: 13px;
  font-weight: 700;
  color: #f0883e;
  min-width: 32px;
  text-align: right;
}

.select-input {
  background: rgba(255,255,255,0.05);
  border: 1px solid rgba(255,255,255,0.1);
  border-radius: 8px;
  padding: 8px 10px;
  color: #e6edf3;
  font-size: 12px;
  font-family: inherit;
  outline: none;
  cursor: pointer;
  width: 100%;
}

.action-btn {
  border-radius: 8px;
  border: none;
  padding: 9px 16px;
  font-size: 13px;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.2s;
  font-family: inherit;
}

.action-btn.primary {
  background: linear-gradient(135deg, #f0883e, #ffa657);
  color: #0d1117;
}

.action-btn.primary:hover:not(:disabled) { opacity: 0.88; }
.action-btn.primary:disabled { opacity: 0.4; cursor: not-allowed; }

.action-btn.ghost {
  background: rgba(255,255,255,0.05);
  border: 1px solid rgba(255,255,255,0.1);
  color: #8b949e;
}

.action-btn.ghost:hover { background: rgba(255,255,255,0.08); color: #c9d1d9; }

.seed-note {
  font-size: 11px;
  color: #484f58;
  line-height: 1.6;
  padding: 8px 10px;
  background: rgba(255,255,255,0.02);
  border: 1px solid rgba(255,255,255,0.05);
  border-radius: 6px;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  padding: 24px 16px;
  text-align: center;
}

.empty-state p {
  font-size: 12px;
  color: #484f58;
  line-height: 1.6;
  margin: 0;
}

.wallets-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.wallets-count {
  font-size: 11px;
  color: #3fb950;
  font-weight: 700;
}

.wallet-search {
  position: relative;
}

.search-input {
  width: 100%;
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 7px;
  padding: 7px 10px;
  color: #e6edf3;
  font-size: 12px;
  font-family: inherit;
  outline: none;
  box-sizing: border-box;
}

.search-input:focus { border-color: rgba(240,136,62,0.3); }
.search-input::placeholder { color: #30363d; }

.wallet-list {
  display: flex;
  flex-direction: column;
  gap: 4px;
  max-height: 300px;
  overflow-y: auto;
}

.wallet-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 7px 10px;
  background: rgba(255,255,255,0.03);
  border: 1px solid rgba(255,255,255,0.05);
  border-radius: 7px;
  transition: border-color 0.15s;
}

.wallet-item:hover { border-color: rgba(240,136,62,0.2); }

.wallet-index {
  font-size: 10px;
  color: #484f58;
  font-weight: 700;
  min-width: 24px;
  font-family: monospace;
}

.wallet-addr {
  flex: 1;
  font-size: 11px;
  color: #c9d1d9;
  font-family: 'Courier New', monospace;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.copy-btn {
  background: none;
  border: none;
  color: #484f58;
  cursor: pointer;
  padding: 3px;
  border-radius: 4px;
  display: flex;
  transition: color 0.15s;
}

.copy-btn:hover { color: #f0883e; }

.wallets-note {
  font-size: 10px;
  color: #30363d;
  text-align: center;
}

.balance-card {
  background: linear-gradient(135deg, rgba(240,136,62,0.08), rgba(255,166,87,0.04));
  border: 1px solid rgba(240,136,62,0.2);
  border-radius: 10px;
  padding: 10px 12px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.balance-card-top {
  display: flex;
  gap: 6px;
  align-items: center;
}

.net-select {
  flex: 1;
  background: rgba(0,0,0,0.3);
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 7px;
  padding: 6px 8px;
  color: #e6edf3;
  font-size: 12px;
  font-family: inherit;
  outline: none;
  cursor: pointer;
}

.net-select:focus { border-color: rgba(240,136,62,0.4); }

.refresh-btn {
  width: 30px;
  height: 30px;
  border-radius: 7px;
  background: rgba(240,136,62,0.15);
  border: 1px solid rgba(240,136,62,0.25);
  color: #f0883e;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: all 0.15s;
}

.refresh-btn:hover:not(:disabled) { background: rgba(240,136,62,0.25); }
.refresh-btn:disabled { opacity: 0.4; cursor: not-allowed; }

.refresh-btn .spinning { animation: spin 0.8s linear infinite; }
@keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }

.balance-total {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  padding-top: 4px;
  border-top: 1px solid rgba(255,255,255,0.05);
}

.balance-total-label {
  font-size: 10px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.8px;
  color: #8b949e;
}

.balance-total-val {
  font-size: 16px;
  font-weight: 800;
  color: #ffa657;
  font-family: 'Courier New', monospace;
}

.balance-symbol {
  font-size: 11px;
  color: #8b949e;
  font-weight: 600;
}

.balance-error {
  font-size: 10px;
  color: #f85149;
  background: rgba(248,81,73,0.08);
  border: 1px solid rgba(248,81,73,0.2);
  border-radius: 6px;
  padding: 5px 8px;
  line-height: 1.4;
}

.wallet-item.funded {
  border-color: rgba(63,185,80,0.25);
  background: rgba(63,185,80,0.04);
}

.wallet-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 1px;
  min-width: 0;
}

.wallet-balance {
  font-size: 10px;
  color: #484f58;
  font-family: 'Courier New', monospace;
  font-weight: 700;
}

.wallet-balance.has { color: #3fb950; }
.wallet-balance.loading { color: #8b949e; }

.small-btn {
  padding: 5px 10px;
  background: rgba(255,255,255,0.05);
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 6px;
  color: #8b949e;
  font-size: 11px;
  cursor: pointer;
  font-family: inherit;
  transition: all 0.15s;
}

.small-btn:hover { background: rgba(255,255,255,0.08); color: #e6edf3; }
.small-btn:disabled { opacity: 0.4; cursor: not-allowed; }

.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.section-title {
  font-size: 12px;
  font-weight: 700;
  color: #e6edf3;
}

.section-desc {
  font-size: 11px;
  color: #484f58;
  line-height: 1.5;
  margin: 0;
}

.add-network-form {
  display: flex;
  flex-direction: column;
  gap: 7px;
  padding: 12px;
  background: rgba(255,255,255,0.02);
  border: 1px solid rgba(255,255,255,0.06);
  border-radius: 10px;
}

.form-input {
  background: rgba(255,255,255,0.05);
  border: 1px solid rgba(255,255,255,0.1);
  border-radius: 7px;
  padding: 7px 10px;
  color: #e6edf3;
  font-size: 12px;
  font-family: inherit;
  outline: none;
  transition: border-color 0.2s;
}

.form-input:focus { border-color: rgba(240,136,62,0.4); }
.form-input::placeholder { color: #30363d; }

.network-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.network-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 9px 10px;
  background: rgba(255,255,255,0.03);
  border: 1px solid rgba(255,255,255,0.06);
  border-radius: 9px;
  transition: border-color 0.15s;
}

.network-item:hover { border-color: rgba(240,136,62,0.15); }

.net-icon {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 800;
  color: #0d1117;
  flex-shrink: 0;
}

.net-info { flex: 1; min-width: 0; }
.net-name { font-size: 12px; font-weight: 700; color: #e6edf3; }
.net-meta { font-size: 10px; color: #484f58; margin-top: 1px; }

.delete-btn {
  background: none;
  border: none;
  color: #484f58;
  cursor: pointer;
  font-size: 18px;
  line-height: 1;
  padding: 2px 5px;
  border-radius: 4px;
  transition: color 0.15s;
}

.delete-btn:hover { color: #f85149; }

.agent-assign-row {
  padding: 10px;
  background: rgba(255,255,255,0.02);
  border: 1px solid rgba(255,255,255,0.05);
  border-radius: 10px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.agent-assign-header {
  display: flex;
  align-items: center;
  gap: 8px;
}

.agent-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
}

.agent-assign-info { flex: 1; min-width: 0; }
.agent-assign-name { font-size: 12px; font-weight: 700; }
.agent-assign-role { font-size: 10px; color: #484f58; margin-top: 1px; }

.network-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
}

.net-chip {
  padding: 3px 9px;
  border-radius: 12px;
  border: 1px solid rgba(255,255,255,0.1);
  background: rgba(255,255,255,0.04);
  font-size: 10px;
  font-weight: 700;
  color: #8b949e;
  cursor: pointer;
  transition: all 0.15s;
  user-select: none;
}

.net-chip:hover { border-color: rgba(240,136,62,0.3); color: #e6edf3; }
.net-chip.selected { background: rgba(240,136,62,0.15); border-color: #f0883e; color: #f0883e; }

.no-networks-hint { font-size: 10px; color: #30363d; }

.minimized-tabs {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 8px 4px;
  gap: 6px;
}

.mini-tab {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.07);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.15s;
  font-size: 16px;
}

.mini-tab:hover { background: rgba(255,255,255,0.08); }

.copy-toast {
  position: fixed;
  bottom: 80px;
  right: 28px;
  background: #1a2436;
  border: 1px solid rgba(63,185,80,0.3);
  color: #3fb950;
  font-size: 12px;
  font-weight: 700;
  padding: 7px 14px;
  border-radius: 20px;
  pointer-events: none;
  z-index: 200;
  animation: toastIn 0.25s ease;
}

@keyframes toastIn {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

/* ---------- Chain badges (Seed tab) ---------- */
.chain-badges {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 6px;
  margin: 12px 0 6px;
}
.chain-badge {
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 0.6px;
  padding: 3px 7px;
  border-radius: 4px;
  text-transform: uppercase;
}
.chain-badge.evm  { background: rgba(63,185,80,0.14);  color: #3fb950; border: 1px solid rgba(63,185,80,0.3); }
.chain-badge.sol  { background: rgba(163,113,247,0.14); color: #a371f7; border: 1px solid rgba(163,113,247,0.3); }
.chain-badge.tron { background: rgba(248,81,73,0.14);  color: #f85149; border: 1px solid rgba(248,81,73,0.3); }
.chain-badge-note { font-size: 10px; color: #6e7681; margin-left: 4px; }

/* ---------- Swarm tab ---------- */
.swarm-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
  padding: 10px 12px;
  background: rgba(240,136,62,0.06);
  border: 1px solid rgba(240,136,62,0.18);
  border-radius: 8px;
}
.swarm-title { font-size: 13px; font-weight: 700; color: #e6edf3; }
.swarm-sub   { font-size: 10px; color: #8b949e; margin-top: 2px; }

.agent-cards { display: flex; flex-direction: column; gap: 8px; }

.agent-card {
  background: rgba(255,255,255,0.025);
  border: 1px solid rgba(255,255,255,0.06);
  border-radius: 10px;
  padding: 10px 11px;
  transition: all 0.2s;
}
.agent-card.scanning {
  border-color: rgba(88,166,255,0.35);
  background: rgba(88,166,255,0.04);
}
.agent-card.done {
  border-color: rgba(63,185,80,0.28);
  background: rgba(63,185,80,0.04);
}

.agent-card-header {
  display: flex;
  align-items: center;
  gap: 9px;
  margin-bottom: 6px;
}
.agent-card-dot {
  width: 28px; height: 28px;
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: 11px; font-weight: 800;
  color: #0d1117;
  flex-shrink: 0;
}
.agent-card-info { flex: 1; min-width: 0; }
.agent-card-name { font-size: 12px; font-weight: 700; line-height: 1.1; }
.agent-card-role { font-size: 10px; color: #8b949e; margin-top: 1px; }

.agent-card-status {
  font-size: 9px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  display: flex;
  align-items: center;
  gap: 5px;
  flex-shrink: 0;
}
.status-dot {
  width: 6px; height: 6px; border-radius: 50%;
  display: inline-block;
}

.agent-card-nets {
  display: flex; flex-wrap: wrap; gap: 4px;
  margin: 5px 0 7px;
}
.net-pill {
  font-size: 9px;
  font-weight: 700;
  padding: 2px 6px;
  border-radius: 3px;
  background: rgba(255,255,255,0.05);
  border: 1px solid rgba(255,255,255,0.07);
  color: #8b949e;
  letter-spacing: 0.3px;
}

.agent-progress {
  position: relative;
  height: 16px;
  background: rgba(255,255,255,0.04);
  border-radius: 8px;
  overflow: hidden;
  margin-top: 4px;
}
.agent-progress-bar {
  height: 100%;
  background: linear-gradient(90deg, #58a6ff, #a371f7);
  transition: width 0.3s ease;
}
.agent-progress-label {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 9px;
  font-weight: 700;
  color: #c9d1d9;
  letter-spacing: 0.3px;
}

.agent-findings {
  margin-top: 4px;
  padding-top: 6px;
  border-top: 1px dashed rgba(255,255,255,0.06);
}
.agent-finding-row {
  display: flex;
  justify-content: space-between;
  font-size: 11px;
  padding: 3px 0;
}
.agent-finding-label { color: #8b949e; }
.agent-finding-val { color: #e6edf3; font-weight: 600; }
.agent-finding-val.accent { color: #f0883e; }
.agent-finding-empty {
  font-size: 10px;
  color: #6e7681;
  text-align: center;
  padding: 4px;
}
.agent-skipped {
  font-size: 10px;
  color: #6e7681;
  font-style: italic;
  text-align: center;
  padding: 4px;
}
.agent-finding-error {
  background: rgba(248,81,73,0.06);
  border: 1px solid rgba(248,81,73,0.2);
  border-radius: 6px;
  padding: 6px 8px;
  font-size: 10px;
  color: #f85149;
  line-height: 1.45;
}
.agent-finding-error-detail {
  display: block;
  margin-top: 3px;
  color: #d2a8ff;
  font-family: monospace;
  font-size: 9px;
  word-break: break-word;
}
.agent-finding-error-fix {
  margin-top: 4px;
  color: #8b949e;
  font-style: italic;
  font-size: 9px;
}
.agent-finding-warn {
  margin-top: 4px;
  font-size: 9px;
  color: #d29922;
  font-style: italic;
  text-align: right;
}

/* ---------- Goal toggle (chat input) ---------- */
.goal-toggle {
  width: 30px; height: 30px;
  border-radius: 8px;
  border: 1px solid rgba(255,255,255,0.08);
  background: rgba(255,255,255,0.03);
  color: #8b949e;
  display: flex; align-items: center; justify-content: center;
  cursor: pointer;
  transition: all 0.15s;
  flex-shrink: 0;
}
.goal-toggle:hover { border-color: rgba(240,136,62,0.4); color: #f0883e; }
.goal-toggle.active {
  background: linear-gradient(135deg, #f0883e, #ffa657);
  border-color: #f0883e;
  color: #0d1117;
  box-shadow: 0 0 12px rgba(240,136,62,0.4);
}

/* ---------- Plan card (chat) ---------- */
.plan-card {
  flex: 1;
  min-width: 0;
  background: linear-gradient(135deg, rgba(240,136,62,0.06), rgba(240,136,62,0.02));
  border: 1px solid rgba(240,136,62,0.3);
  border-radius: 10px;
  padding: 10px 11px;
  margin-left: 6px;
}
.plan-card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}
.plan-card-title {
  font-size: 11px;
  font-weight: 800;
  color: #ffa657;
  letter-spacing: 0.4px;
}
.plan-card-status {
  font-size: 9px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  padding: 2px 7px;
  border-radius: 8px;
  background: rgba(255,255,255,0.05);
  color: #8b949e;
}
.plan-card-status.pending   { background: rgba(255,166,87,0.14); color: #ffa657; }
.plan-card-status.executing { background: rgba(88,166,255,0.14); color: #58a6ff; }
.plan-card-status.complete  { background: rgba(63,185,80,0.14);  color: #3fb950; }
.plan-card-status.failed    { background: rgba(248,81,73,0.14);  color: #f85149; }
.plan-card-status.cancelled { background: rgba(110,118,129,0.14); color: #8b949e; }

.plan-card-summary {
  font-size: 12px;
  font-weight: 600;
  color: #e6edf3;
  margin-bottom: 4px;
}
.plan-card-reasoning {
  font-size: 11px;
  color: #8b949e;
  line-height: 1.4;
  margin-bottom: 6px;
}

.plan-warnings {
  margin: 5px 0;
  padding: 5px 8px;
  background: rgba(248,81,73,0.06);
  border: 1px solid rgba(248,81,73,0.18);
  border-radius: 6px;
}
.plan-warning {
  font-size: 10px;
  color: #f85149;
  line-height: 1.4;
}

.plan-steps {
  display: flex;
  flex-direction: column;
  gap: 6px;
  margin: 8px 0;
}
.plan-step {
  background: rgba(255,255,255,0.03);
  border: 1px solid rgba(255,255,255,0.06);
  border-radius: 8px;
  padding: 7px 9px;
  transition: all 0.2s;
}
.plan-step.executing { border-color: rgba(88,166,255,0.4); background: rgba(88,166,255,0.05); }
.plan-step.sent, .plan-step.complete { border-color: rgba(63,185,80,0.3); background: rgba(63,185,80,0.04); }
.plan-step.failed { border-color: rgba(248,81,73,0.3); background: rgba(248,81,73,0.05); }

.plan-step-header {
  display: flex; align-items: center; gap: 6px;
  margin-bottom: 4px;
}
.plan-step-dot {
  width: 18px; height: 18px;
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: 9px; font-weight: 800;
  color: #0d1117;
  flex-shrink: 0;
}
.plan-step-action {
  font-size: 9px;
  font-weight: 800;
  color: #c9d1d9;
  letter-spacing: 0.5px;
  background: rgba(255,255,255,0.06);
  padding: 2px 6px;
  border-radius: 3px;
}
.plan-step-status {
  margin-left: auto;
  font-size: 9px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.4px;
}
.plan-step-label {
  font-size: 11px;
  color: #e6edf3;
  line-height: 1.35;
  margin-bottom: 4px;
}
.plan-step-params {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}
.param-chip {
  font-size: 9px;
  font-weight: 700;
  color: #8b949e;
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.06);
  border-radius: 3px;
  padding: 2px 5px;
  letter-spacing: 0.2px;
}
.param-chip.param-amt { color: #ffa657; border-color: rgba(255,166,87,0.25); background: rgba(255,166,87,0.05); }
.param-chip.param-addr { color: #79c0ff; border-color: rgba(121,192,255,0.2); background: rgba(121,192,255,0.05); font-family: monospace; }

.plan-step-result {
  margin-top: 4px;
}
.tx-link {
  font-size: 10px;
  font-family: monospace;
  color: #3fb950;
  text-decoration: none;
  background: rgba(63,185,80,0.08);
  padding: 2px 6px;
  border-radius: 3px;
}
.tx-link:hover { background: rgba(63,185,80,0.15); }

.plan-step-error {
  margin-top: 4px;
  font-size: 10px;
  color: #f85149;
  word-break: break-word;
}

.plan-card-actions {
  display: flex;
  gap: 6px;
  margin-top: 8px;
}
.plan-btn {
  flex: 1;
  padding: 7px 10px;
  border-radius: 6px;
  border: none;
  font-size: 11px;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.15s;
}
.plan-btn:disabled { opacity: 0.4; cursor: not-allowed; }
.plan-btn.cancel {
  background: rgba(255,255,255,0.04);
  color: #8b949e;
  border: 1px solid rgba(255,255,255,0.08);
}
.plan-btn.cancel:hover { background: rgba(255,255,255,0.08); color: #c9d1d9; }
.plan-btn.approve {
  background: linear-gradient(135deg, #f0883e, #ffa657);
  color: #0d1117;
}
.plan-btn.approve:hover:not(:disabled) {
  box-shadow: 0 0 16px rgba(240,136,62,0.45);
  transform: translateY(-1px);
}
.plan-card-progress {
  margin-top: 6px;
  text-align: center;
  font-size: 10px;
  color: #58a6ff;
  font-weight: 600;
  font-style: italic;
}
</style>
