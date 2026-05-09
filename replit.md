# Crypto Vault — AI Wallet Management Agency

An AI-powered crypto wallet management platform. 8 specialized AI agents help users manage their wallet portfolio across Ethereum, Bitcoin, Solana, and other chains. Users can derive up to 1000 addresses from a seed phrase, manage networks, and chat with crypto-expert agents.

## Architecture

- **Frontend**: Vue 3 + Vite (port 5000) — `frontend/`
- **Backend**: FastAPI + Uvicorn (port 8000) — `server/`, `server_main.py`
- **Database**: PostgreSQL (Replit built-in, via `DATABASE_URL` env var)

## Key Files

- `server_main.py` — Backend entry point
- `frontend/vite.config.js` — Vite config (proxies `/api` and `/ws` to backend on port 8000)
- `pyproject.toml` — Python dependencies (managed with uv and pip)
- `frontend/package.json` — Node dependencies
- `server/services/db.py` — PostgreSQL connection + schema
- `server/routes/wallet.py` — Crypto wallet management API (networks, agent assignments, chat, team agents)
- `utils/middleware.py` — Global auth middleware with PUBLIC_PATHS whitelist

## Frontend Pages

- `LoginView.vue` — Login with Crypto Vault branding
- `SignupView.vue` — Signup with Crypto Vault branding
- `HomeView.vue` — **Main view** — fullscreen 3D crypto office + floating WalletPanel

## Frontend Components

- `AgentOffice3D.vue` — Split-pane 3D office scene with 8 crypto-themed agents:
  - DEPARTMENTS updated to: EXEC SUITE, ETHEREUM, BITCOIN, SOLANA, LAYER 2, SECURITY, CROSS-CHAIN, YIELD
  - Loads team from `/api/wallet/team/agents`
  - Crypto Vault HQ branding
- `WalletPanel.vue` — **Main new component** — slide-in panel (right on desktop, bottom on mobile):
  - **Seed tab**: Seed phrase input (masked), word count, wallet count slider (1–1000), derivation path selector, "Load Wallets" button using ethers.js HD derivation — seed phrase stays client-side only
  - **Wallets tab**: List of derived addresses with copy-to-clipboard and CSV export
  - **Networks tab**: Add/delete custom networks (name, symbol, chain ID, RPC/explorer URLs, type)
  - **Agents tab**: Assign networks to each of the 8 AI agents
  - **Minimizing chat**: Collapsible chat with 8 crypto agents, persisted history
  - Floating lock-icon FAB button (bottom-right), minimize button, close button
  - Mobile-responsive (panel slides from bottom on mobile)

## Workflows

- **Backend**: `python3 server_main.py --host 0.0.0.0 --port 8000` (console output)
- **Start application**: `cd frontend && npm run dev` (webview on port 5000)

## Router

Only 4 routes: `/login`, `/signup`, `/`, and `/:pathMatch(.*)*` → redirect to `/`

## Database Tables

- `users`, `user_sessions` — Authentication
- `missions`, `mission_messages`, `mission_votes`, `mission_kits`, `mission_checklist_items` — Legacy (kept)
- `wallet_networks` — User-defined blockchain networks
- `agent_network_assignments` — Maps agent IDs to networks per user

## API Endpoints

### Wallet (all require auth except team/agents)
- `GET /api/wallet/team/agents` — Public; returns all 8 crypto agent definitions
- `GET /api/wallet/networks` — Get user's networks (seeds defaults on first use)
- `POST /api/wallet/networks` — Add a network
- `DELETE /api/wallet/networks/{id}` — Remove a network
- `GET /api/wallet/agent-assignments` — Get all agent→network assignments for user
- `POST /api/wallet/agent-assignments` — Save assignments for an agent
- `POST /api/wallet/chat` — Chat with crypto agents (uses OpenAI or template fallback)
- `POST /api/wallet/goal` — Goal → structured plan (OpenAI JSON-schema strict mode); plan has steps with action `send`/`consolidate`/`swap` for the client to execute after user approval

## Goal → Plan → Approve → Execute

User flow:
1. Click the bullseye icon next to chat input to enable **Goal mode**
2. Type a goal (e.g. "consolidate ETH dust into wallet #0", "swap 0.05 ETH to USDC from wallet #1")
3. Backend planner returns a structured plan via OpenAI strict JSON schema
4. Plan renders in chat as an approval card with per-step transparency (chain, from/to, amount, agent)
5. User clicks "Approve & Execute" → client-side `frontend/src/utils/executor.js` derives the signing key from the seed (still in browser), builds + signs + broadcasts each tx, streams status (pending → executing → sent + tx hash + explorer link)

Supported actions today (`server/routes/wallet.py` ACTION_CATALOG):
- `send` — native EVM transfer
- `consolidate` — sweep N wallets → 1 destination (auto-reserves 0.0005 native for gas)
- `swap` — same-chain native → ERC-20 via LiFi (curated USDC/USDT/DAI/WETH addresses on ETH/MATIC/ARB/OP/BASE/BNB)

Safety:
- `validatePlan()` runs in browser before showing approval card (rejects unknown chains, missing wallets, malformed params)
- Seed phrase is read from `seedPhrase.value` and passed only to executor; never sent to backend
- Every step requires a single explicit "Approve & Execute" click — no auto-execution
- LLM never sees private keys; backend only sees portfolio metadata (addresses + symbols + balances)

## Crypto Agent IDs

`chain_commander`, `eth_analyst`, `btc_sentinel`, `sol_guardian`, `polygon_warden`, `defi_auditor`, `bridge_broker`, `yield_oracle`

## Multi-chain Derivation (`frontend/src/utils/chains.js`)

Client-side native HD derivation for:
- **EVM** — `m/44'/60'/0'/0/i` via ethers
- **Solana** — `m/44'/501'/i'/0'` via bip39 + ed25519-hd-key + @solana/web3.js (proper ed25519, not EVM placeholder)
- **Tron** — `m/44'/195'/0'/0/i` via ethers secp256k1 + base58check (proper Tron addresses, not EVM placeholder)

Balance fetchers per chain: `fetchBalance(network, address)` dispatches by `network_type` (`evm` → ethers JsonRpcProvider, `solana` → JSON-RPC `getBalance`, `tron` → TronGrid `/v1/accounts/{addr}`).

## Agent Swarm Flow

`WalletPanel.vue` → "Deploy Agent Swarm" button:
1. Multi-chain derivation (`deriveAll`) of all wallets across EVM/Solana/Tron in parallel
2. Auto-switches to Swarm tab
3. Each AI agent runs `runAgentScan` in parallel — fetches balances on its assigned networks for every wallet
4. Per-agent progress bar + findings card (funded count + totals per native symbol)
5. On completion each agent posts a chat summary (e.g. "Maya — ETH Analyst: scanned 100 wallets, found 0.42 ETH, 1,250 USDC across 3 funded addresses")

Default agent assignments (auto-seeded on first load via `_ensure_default_assignments` in `server/routes/wallet.py`):
- chain_commander → all chains
- eth_analyst → ETH/ARB/OP/BASE
- btc_sentinel → BTC
- sol_guardian → SOL
- polygon_warden → MATIC/ARB/OP/BASE
- defi_auditor → all EVM
- bridge_broker → all EVM + TRX + SOL
- yield_oracle → all EVM

## Environment Variables

- `DATABASE_URL` — PostgreSQL connection string (auto-set by Replit)
- `OPENAI_API_KEY` — OpenAI API key (optional; chat falls back to templates if missing)
- `JWT_SECRET` — JWT signing secret

## Branding

- App name: **Crypto Vault**
- Accent color: **orange (#f0883e / #ffa657)**
- Dark theme: `#080c14` / `#0a0e17`

## Security Notes

- Seed phrases are **never sent to the server** — all HD derivation is done client-side using ethers.js
- Auth middleware blocks all `/api/` routes except PUBLIC_PATHS whitelist
- `/api/wallet/team/agents` is public (no auth needed for 3D office to load agents)
