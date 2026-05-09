"""Crypto wallet management routes — networks, agent assignments, chat, swaps."""

import os
import json
import requests
from decimal import Decimal
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from typing import Optional, List

from server.services.db import get_cursor

router = APIRouter(prefix="/api/wallet", tags=["wallet"])


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------

class NetworkCreate(BaseModel):
    name: str
    symbol: str
    chain_id: Optional[str] = None
    rpc_url: Optional[str] = None
    explorer_url: Optional[str] = None
    network_type: str = "evm"  # evm | bitcoin | solana | other

class AgentAssignment(BaseModel):
    agent_id: str
    network_ids: List[int]

class ChatMessage(BaseModel):
    message: str
    agent_id: Optional[str] = None
    history: Optional[List[dict]] = []

class SwapQuoteRequest(BaseModel):
    from_chain: str
    to_chain: str
    from_token: str  # token address; "0x000…000" for native
    to_token: str
    from_amount: str  # in smallest unit (wei)
    from_address: str

class SwapLogRequest(BaseModel):
    from_chain: str
    to_chain: str
    from_token: str
    to_token: str
    from_amount: str
    to_amount_estimate: Optional[str] = None
    from_address: str
    tx_hash: str
    integrator_fee_usd: Optional[float] = None

class GoalRequest(BaseModel):
    goal: str
    wallets: Optional[List[dict]] = []   # [{index, address, chain_type, symbol, network_name, balance}]
    networks: Optional[List[dict]] = []  # [{name, symbol, chain_id, network_type}]
    history: Optional[List[dict]] = []


# ---------------------------------------------------------------------------
# Default networks seeded per user
# ---------------------------------------------------------------------------

DEFAULT_NETWORKS = [
    {"name": "Ethereum", "symbol": "ETH", "chain_id": "1", "rpc_url": "https://cloudflare-eth.com", "explorer_url": "https://etherscan.io", "network_type": "evm"},
    {"name": "Polygon", "symbol": "MATIC", "chain_id": "137", "rpc_url": "https://polygon-rpc.com", "explorer_url": "https://polygonscan.com", "network_type": "evm"},
    {"name": "BNB Chain", "symbol": "BNB", "chain_id": "56", "rpc_url": "https://bsc-dataseed.binance.org", "explorer_url": "https://bscscan.com", "network_type": "evm"},
    {"name": "Arbitrum", "symbol": "ARB", "chain_id": "42161", "rpc_url": "https://arb1.arbitrum.io/rpc", "explorer_url": "https://arbiscan.io", "network_type": "evm"},
    {"name": "Optimism", "symbol": "OP", "chain_id": "10", "rpc_url": "https://mainnet.optimism.io", "explorer_url": "https://optimistic.etherscan.io", "network_type": "evm"},
    {"name": "Base", "symbol": "BASE", "chain_id": "8453", "rpc_url": "https://mainnet.base.org", "explorer_url": "https://basescan.org", "network_type": "evm"},
    {"name": "Bitcoin", "symbol": "BTC", "chain_id": None, "rpc_url": None, "explorer_url": "https://blockstream.info", "network_type": "bitcoin"},
    {"name": "Solana", "symbol": "SOL", "chain_id": None, "rpc_url": "https://api.mainnet-beta.solana.com", "explorer_url": "https://explorer.solana.com", "network_type": "solana"},
    {"name": "Tron", "symbol": "TRX", "chain_id": None, "rpc_url": "https://api.trongrid.io", "explorer_url": "https://tronscan.org/#", "network_type": "tron"},
]


# Default agent → network assignments (by symbol). Applied on first load.
DEFAULT_AGENT_ASSIGNMENTS = {
    "chain_commander": ["ETH", "MATIC", "BNB", "ARB", "OP", "BASE", "BTC", "SOL", "TRX"],
    "eth_analyst":     ["ETH", "ARB", "OP", "BASE"],
    "btc_sentinel":    ["BTC"],
    "sol_guardian":    ["SOL"],
    "polygon_warden":  ["MATIC", "ARB", "OP", "BASE"],
    "defi_auditor":    ["ETH", "MATIC", "BNB", "ARB", "OP", "BASE"],
    "bridge_broker":   ["ETH", "MATIC", "BNB", "ARB", "OP", "BASE", "TRX", "SOL"],
    "yield_oracle":    ["ETH", "MATIC", "BNB", "ARB", "OP", "BASE"],
}


def _get_user(request: Request) -> dict:
    user = getattr(request.state, "user", None)
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return user


BROKEN_RPC_URLS = {
    "https://mainnet.infura.io/v3/",
}


def _ensure_default_networks(user_id: int):
    with get_cursor() as cur:
        cur.execute("SELECT COUNT(*) as cnt FROM wallet_networks WHERE user_id = %s", (user_id,))
        row = cur.fetchone()
        if row["cnt"] == 0:
            for n in DEFAULT_NETWORKS:
                cur.execute(
                    """INSERT INTO wallet_networks (user_id, name, symbol, chain_id, rpc_url, explorer_url, network_type)
                       VALUES (%s, %s, %s, %s, %s, %s, %s) ON CONFLICT DO NOTHING""",
                    (user_id, n["name"], n["symbol"], n["chain_id"], n["rpc_url"], n["explorer_url"], n["network_type"])
                )
            return
        # Auto-heal: replace any known-broken default RPCs with the new defaults
        for n in DEFAULT_NETWORKS:
            if not n["rpc_url"]:
                continue
            cur.execute(
                """UPDATE wallet_networks
                   SET rpc_url = %s
                   WHERE user_id = %s AND name = %s AND rpc_url = ANY(%s)""",
                (n["rpc_url"], user_id, n["name"], list(BROKEN_RPC_URLS))
            )


# ---------------------------------------------------------------------------
# Networks
# ---------------------------------------------------------------------------

@router.get("/networks")
async def list_networks(request: Request):
    user = _get_user(request)
    _ensure_default_networks(user["id"])
    with get_cursor() as cur:
        cur.execute(
            "SELECT * FROM wallet_networks WHERE user_id = %s ORDER BY id",
            (user["id"],)
        )
        rows = cur.fetchall()
    return {"networks": [dict(r) for r in rows]}


@router.post("/networks")
async def add_network(req: NetworkCreate, request: Request):
    user = _get_user(request)
    with get_cursor() as cur:
        cur.execute(
            """INSERT INTO wallet_networks (user_id, name, symbol, chain_id, rpc_url, explorer_url, network_type)
               VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING *""",
            (user["id"], req.name, req.symbol, req.chain_id, req.rpc_url, req.explorer_url, req.network_type)
        )
        row = cur.fetchone()
    return {"network": dict(row)}


@router.delete("/networks/{network_id}")
async def delete_network(network_id: int, request: Request):
    user = _get_user(request)
    with get_cursor() as cur:
        cur.execute(
            "DELETE FROM wallet_networks WHERE id = %s AND user_id = %s",
            (network_id, user["id"])
        )
    return {"ok": True}


# ---------------------------------------------------------------------------
# Agent assignments
# ---------------------------------------------------------------------------

def _ensure_default_assignments(user_id: int):
    """Seed sensible default agent→network assignments on first load."""
    with get_cursor() as cur:
        cur.execute("SELECT COUNT(*) as cnt FROM agent_network_assignments WHERE user_id = %s", (user_id,))
        if cur.fetchone()["cnt"] > 0:
            return
        cur.execute("SELECT id, symbol FROM wallet_networks WHERE user_id = %s", (user_id,))
        sym_to_id = {r["symbol"]: r["id"] for r in cur.fetchall()}
        for agent_id, symbols in DEFAULT_AGENT_ASSIGNMENTS.items():
            for sym in symbols:
                nid = sym_to_id.get(sym)
                if nid is None:
                    continue
                cur.execute(
                    """INSERT INTO agent_network_assignments (user_id, agent_id, network_id)
                       VALUES (%s, %s, %s) ON CONFLICT DO NOTHING""",
                    (user_id, agent_id, nid)
                )


@router.get("/agent-assignments")
async def get_assignments(request: Request):
    user = _get_user(request)
    _ensure_default_networks(user["id"])
    _ensure_default_assignments(user["id"])
    with get_cursor() as cur:
        cur.execute(
            "SELECT agent_id, network_id FROM agent_network_assignments WHERE user_id = %s",
            (user["id"],)
        )
        rows = cur.fetchall()
    assignments: dict = {}
    for r in rows:
        assignments.setdefault(r["agent_id"], []).append(r["network_id"])
    return {"assignments": assignments}


@router.post("/agent-assignments")
async def save_assignments(req: AgentAssignment, request: Request):
    user = _get_user(request)
    with get_cursor() as cur:
        cur.execute(
            "DELETE FROM agent_network_assignments WHERE user_id = %s AND agent_id = %s",
            (user["id"], req.agent_id)
        )
        for nid in req.network_ids:
            cur.execute(
                """INSERT INTO agent_network_assignments (user_id, agent_id, network_id)
                   VALUES (%s, %s, %s) ON CONFLICT DO NOTHING""",
                (user["id"], req.agent_id, nid)
            )
    return {"ok": True}


# ---------------------------------------------------------------------------
# Chat endpoint
# ---------------------------------------------------------------------------

CRYPTO_TEAM_AGENTS = [
    {
        "id": "chain_commander",
        "name": "Alex — Chain Commander",
        "role": "Executive Oversight & Portfolio Strategy",
        "avatar": "A",
        "color": "#58a6ff",
        "description": "Oversees all wallet operations, coordinates the agent team, and defines overall portfolio strategy across all chains.",
    },
    {
        "id": "eth_analyst",
        "name": "Maya — ETH Analyst",
        "role": "Ethereum & ERC-20 Networks",
        "avatar": "M",
        "color": "#f0883e",
        "description": "Manages Ethereum mainnet, ERC-20 tokens, gas optimization, and all EVM-compatible chains.",
    },
    {
        "id": "btc_sentinel",
        "name": "Sam — BTC Sentinel",
        "role": "Bitcoin Network Management",
        "avatar": "S",
        "color": "#ffa657",
        "description": "Monitors Bitcoin UTXOs, manages PSBT transactions, tracks mempool fees, and oversees BTC cold storage.",
    },
    {
        "id": "sol_guardian",
        "name": "Jordan — SOL Guardian",
        "role": "Solana Ecosystem",
        "avatar": "J",
        "color": "#a371f7",
        "description": "Manages Solana wallets, SPL tokens, Solana DeFi protocols, and validator staking.",
    },
    {
        "id": "polygon_warden",
        "name": "Riley — Polygon Warden",
        "role": "Layer 2 & Scaling Networks",
        "avatar": "R",
        "color": "#79c0ff",
        "description": "Handles Polygon, Arbitrum, Optimism, and Base — monitoring L2 bridging and transaction costs.",
    },
    {
        "id": "defi_auditor",
        "name": "Casey — DeFi Auditor",
        "role": "Security & Risk Management",
        "avatar": "C",
        "color": "#d2a8ff",
        "description": "Audits smart contract interactions, flags suspicious activity, verifies token contracts, and monitors for exploit risks.",
    },
    {
        "id": "bridge_broker",
        "name": "Taylor — Bridge Broker",
        "role": "Cross-Chain Operations",
        "avatar": "T",
        "color": "#f778ba",
        "description": "Manages cross-chain bridges, finds optimal routes for asset transfers, and monitors bridge liquidity and fees.",
    },
    {
        "id": "yield_oracle",
        "name": "Morgan — Yield Oracle",
        "role": "Staking & Yield Optimization",
        "avatar": "O",
        "color": "#ffa657",
        "description": "Tracks staking rewards, yield farming APYs, liquidity pool positions, and passive income opportunities.",
    },
]


@router.get("/team/agents")
async def get_crypto_team():
    return {"agents": CRYPTO_TEAM_AGENTS}


CRYPTO_AGENT_PERSONAS = [
    {"id": "chain_commander", "name": "Chain Commander", "focus": "executive oversight and portfolio strategy"},
    {"id": "eth_analyst", "name": "ETH Analyst", "focus": "Ethereum, ERC-20 tokens, and EVM-compatible chains"},
    {"id": "btc_sentinel", "name": "BTC Sentinel", "focus": "Bitcoin network, UTXOs, and Lightning Network"},
    {"id": "sol_guardian", "name": "SOL Guardian", "focus": "Solana ecosystem, SPL tokens, and Solana DeFi"},
    {"id": "polygon_warden", "name": "Polygon Warden", "focus": "Polygon, MATIC, and Layer 2 scaling solutions"},
    {"id": "defi_auditor", "name": "DeFi Auditor", "focus": "security auditing, smart contract risk, and DeFi protocols"},
    {"id": "bridge_broker", "name": "Bridge Broker", "focus": "cross-chain bridges, interoperability, and asset transfers"},
    {"id": "yield_oracle", "name": "Yield Oracle", "focus": "staking rewards, yield farming, and passive income strategies"},
]

TEMPLATE_RESPONSES = {
    "chain_commander": "I'm monitoring your full portfolio across all assigned networks. Ready to coordinate the team on any wallet management task.",
    "eth_analyst": "Ethereum gas fees are a key consideration. I can help you optimize transaction timing and manage your ERC-20 token positions.",
    "btc_sentinel": "Bitcoin on-chain metrics look stable. I can help track your UTXOs and recommend consolidation when fees are low.",
    "sol_guardian": "Solana throughput is healthy. I can help with SPL tokens, staking accounts, and Jito/MEV-aware transactions.",
    "polygon_warden": "Layer 2 scaling looks good. I track Polygon, Arbitrum, Optimism, and Base — bridging windows and rollup fees included.",
    "defi_auditor": "Before interacting with any protocol, I run a security check. Always verify contract addresses and never share your seed phrase online.",
    "bridge_broker": "Cross-chain transfers require careful routing. I monitor bridge liquidity and fees to find the most efficient path.",
    "yield_oracle": "Current staking yields vary by network. I track APY across Ethereum validators, Solana staking, and major DeFi pools.",
}

import random

@router.post("/chat")
async def chat_with_agents(req: ChatMessage, request: Request):
    user = _get_user(request)
    
    api_key = os.getenv("OPENAI_API_KEY")
    
    if api_key:
        try:
            import openai
            client = openai.OpenAI(api_key=api_key)
            
            agents_context = "\n".join([
                f"- {a['name']}: specializes in {a['focus']}"
                for a in CRYPTO_AGENT_PERSONAS
            ])
            
            system_prompt = f"""You are the Crypto Vault AI Agency — a team of 8 specialized crypto agents managing wallets and blockchain networks.

Agents available:
{agents_context}

The user is managing their crypto wallets through an AI-powered dashboard. Respond helpfully about wallet management, network selection, portfolio strategy, and crypto operations. Keep responses concise (2-3 sentences). Pick one agent to respond as based on the question topic, and prefix with their name like: "**ETH Analyst:** ..."

NEVER ask for or encourage sharing of seed phrases, private keys, or sensitive wallet data."""

            messages = [{"role": "system", "content": system_prompt}]
            for h in (req.history or [])[-6:]:
                if h.get("role") in ("user", "assistant"):
                    messages.append({"role": h["role"], "content": h["content"]})
            messages.append({"role": "user", "content": req.message})
            
            resp = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                max_tokens=180,
                temperature=0.7,
            )
            reply = resp.choices[0].message.content.strip()
            agent_id = "chain_commander"
            for a in CRYPTO_AGENT_PERSONAS:
                if a["name"].lower() in reply.lower():
                    agent_id = a["id"]
                    break
            return {"reply": reply, "agent_id": agent_id}
        except Exception:
            pass
    
    agent_id = req.agent_id if req.agent_id in TEMPLATE_RESPONSES else "chain_commander"
    reply = TEMPLATE_RESPONSES[agent_id]
    agent_name = next((a["name"] for a in CRYPTO_AGENT_PERSONAS if a["id"] == agent_id), "Agent")
    return {"reply": f"**{agent_name}:** {reply}", "agent_id": agent_id}


# ---------------------------------------------------------------------------
# Goal → Plan (agents propose; user approves; client executes)
# ---------------------------------------------------------------------------

ACTION_CATALOG = """
Available actions you may include in plans (use exact `action` string and required `params` keys):

1. action="send" — Send native gas token (ETH/MATIC/BNB/etc) from one of the user's wallets to an address.
   params: { "chain_symbol": "<ETH|MATIC|BNB|ARB|OP|BASE>", "from_index": <int>, "to_address": "<0x... or wallet index ref like wallet:0>", "amount_native": "<decimal string>" }

2. action="consolidate" — Sweep native balance from multiple wallets into one destination wallet.
   params: { "chain_symbol": "<symbol>", "to_index": <int>, "from_indices": [<int>, ...] }

3. action="swap" — Swap native token for another token on the same EVM chain via LiFi aggregator.
   params: { "chain_symbol": "<symbol>", "from_index": <int>, "from_token": "NATIVE", "to_token_symbol": "<USDC|USDT|DAI|WETH>", "amount_native": "<decimal string>" }

Rules:
- Only use wallets and chains the user actually has (listed below).
- Never invent addresses. To send to one of the user's own wallets use "wallet:<index>" as to_address; otherwise require a real 0x address from the goal text.
- amounts are in native units (e.g. "0.05" for 0.05 ETH), as strings.
- Each step gets its own id ("step_1", "step_2", ...) and an `agent_id` from the available agents.
- Provide a short `label` per step explaining the action in plain English.
- If the goal can't be safely satisfied (missing info, insufficient balance), return an empty steps array and put the reason in `warnings`.
"""

PLAN_JSON_SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {"type": "string"},
        "agent_id": {"type": "string"},
        "reasoning": {"type": "string"},
        "warnings": {"type": "array", "items": {"type": "string"}},
        "steps": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "action": {"type": "string", "enum": ["send", "consolidate", "swap"]},
                    "agent_id": {"type": "string"},
                    "label": {"type": "string"},
                    "params": {"type": "object"},
                },
                "required": ["id", "action", "agent_id", "label", "params"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["summary", "agent_id", "reasoning", "warnings", "steps"],
    "additionalProperties": False,
}


@router.post("/goal")
async def propose_plan(req: GoalRequest, request: Request):
    user = _get_user(request)

    # Build a compact portfolio snapshot for the LLM
    funded = [w for w in (req.wallets or []) if (w.get("balance") or 0) > 0]
    sample = (funded[:30] if funded else (req.wallets or [])[:20])
    wallet_lines = [
        f"- wallet:{w.get('index')} on {w.get('network_name')} ({w.get('symbol')}): {w.get('balance', 0)} {w.get('symbol')} — {w.get('address')}"
        for w in sample
    ]
    network_lines = [f"- {n.get('name')} ({n.get('symbol')}) — type {n.get('network_type')}" for n in (req.networks or [])]
    agents_context = "\n".join([f"- {a['id']}: {a['name']} — {a['focus']}" for a in CRYPTO_AGENT_PERSONAS])

    system_prompt = f"""You are the Crypto Vault AI Agency planner. The user gives you a goal; you produce a STRUCTURED PLAN of on-chain actions for the user to review and approve. The user signs and broadcasts every step in their browser. You never see private keys.

Available agents:
{agents_context}

User's networks:
{chr(10).join(network_lines) or '(none)'}

User's wallets (funded shown first; up to 30):
{chr(10).join(wallet_lines) or '(none derived yet — explain that the user must drop their seed first)'}

{ACTION_CATALOG}

Pick the agent best suited for the goal and put their id in the top-level `agent_id`. Each step's `agent_id` should also reflect the right specialist. Be CONSERVATIVE: prefer fewer, smaller steps; if amounts aren't specified, propose round-number defaults and explain in `reasoning`. Always include any safety warnings (irreversibility, gas, unfamiliar destinations) in `warnings`."""

    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        try:
            import openai
            client = openai.OpenAI(api_key=api_key)
            messages = [{"role": "system", "content": system_prompt}]
            for h in (req.history or [])[-6:]:
                if h.get("role") in ("user", "assistant"):
                    messages.append({"role": h["role"], "content": h["content"]})
            messages.append({"role": "user", "content": f"Goal: {req.goal}"})
            resp = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                temperature=0.2,
                response_format={
                    "type": "json_schema",
                    "json_schema": {"name": "plan", "schema": PLAN_JSON_SCHEMA, "strict": True},
                },
            )
            plan = json.loads(resp.choices[0].message.content)
            return {"plan": plan}
        except Exception as e:
            return {"plan": _fallback_plan(req.goal, str(e))}

    return {"plan": _fallback_plan(req.goal, "OPENAI_API_KEY not set — using fallback planner")}


def _fallback_plan(goal: str, reason: str):
    return {
        "summary": f"Plan for: {goal}",
        "agent_id": "chain_commander",
        "reasoning": "AI planner unavailable. Use the chat to refine the goal, or set OPENAI_API_KEY to enable plan generation.",
        "warnings": [reason, "No executable steps proposed — manual review required."],
        "steps": [],
    }
