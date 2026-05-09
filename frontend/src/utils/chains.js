// Multi-chain HD derivation + balance fetching for the swarm.
// All operations are client-side. Seed phrases never leave the browser.

import * as bip39 from 'bip39'
import { derivePath } from 'ed25519-hd-key'
import { Keypair } from '@solana/web3.js'
import bs58 from 'bs58'

let _ethersPromise = null
function loadEthers() {
  if (!_ethersPromise) _ethersPromise = import('ethers').then(m => m.ethers || m)
  return _ethersPromise
}

const TRON_ADDR_PREFIX = 0x41

function bs58checkEncode(payload, ethers) {
  const h1 = ethers.getBytes(ethers.sha256(payload))
  const h2 = ethers.getBytes(ethers.sha256(h1))
  const checksum = h2.slice(0, 4)
  const full = new Uint8Array(payload.length + 4)
  full.set(payload, 0)
  full.set(checksum, payload.length)
  return bs58.encode(full)
}

// ---------------------------------------------------------------------------
// Derivation
// ---------------------------------------------------------------------------

export async function deriveEvm(mnemonic, count) {
  const ethers = await loadEthers()
  const phrase = ethers.Mnemonic.fromPhrase(mnemonic)
  const hd = ethers.HDNodeWallet.fromMnemonic(phrase, "m/44'/60'/0'/0")
  const out = []
  for (let i = 0; i < count; i++) {
    const child = hd.deriveChild(i)
    out.push({ index: i, address: child.address })
  }
  return out
}

export async function deriveTron(mnemonic, count) {
  const ethers = await loadEthers()
  const phrase = ethers.Mnemonic.fromPhrase(mnemonic)
  const hd = ethers.HDNodeWallet.fromMnemonic(phrase, "m/44'/195'/0'/0")
  const out = []
  for (let i = 0; i < count; i++) {
    const child = hd.deriveChild(i)
    const sk = new ethers.SigningKey(child.privateKey)
    const pubBytes = ethers.getBytes(sk.publicKey).slice(1) // strip 0x04 prefix
    const hashed = ethers.getBytes(ethers.keccak256(pubBytes))
    const addr20 = hashed.slice(-20)
    const payload = new Uint8Array(21)
    payload[0] = TRON_ADDR_PREFIX
    payload.set(addr20, 1)
    out.push({ index: i, address: bs58checkEncode(payload, ethers) })
  }
  return out
}

export async function deriveSolana(mnemonic, count) {
  const seed = await bip39.mnemonicToSeed(mnemonic)
  const bytes = new Uint8Array(seed)
  let hex = ''
  for (const b of bytes) hex += b.toString(16).padStart(2, '0')
  const out = []
  for (let i = 0; i < count; i++) {
    const path = `m/44'/501'/${i}'/0'`
    const { key } = derivePath(path, hex)
    const kp = Keypair.fromSeed(key)
    out.push({ index: i, address: kp.publicKey.toBase58() })
  }
  return out
}

export async function deriveAll(mnemonic, count) {
  const [evm, solana, tron] = await Promise.all([
    deriveEvm(mnemonic, count),
    deriveSolana(mnemonic, count),
    deriveTron(mnemonic, count),
  ])
  return { evm, solana, tron, bitcoin: [] }
}

// ---------------------------------------------------------------------------
// Balance fetching
// ---------------------------------------------------------------------------

export async function fetchEvmBalance(rpcUrl, address) {
  const ethers = await loadEthers()
  const provider = new ethers.JsonRpcProvider(rpcUrl)
  const wei = await provider.getBalance(address)
  return Number(ethers.formatEther(wei))
}

export async function fetchSolanaBalance(rpcUrl, address) {
  const url = rpcUrl || 'https://api.mainnet-beta.solana.com'
  const res = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'getBalance', params: [address] }),
  })
  const data = await res.json()
  if (data.error) throw new Error(data.error.message)
  return (data.result?.value || 0) / 1e9 // lamports → SOL
}

export async function fetchTronBalance(rpcUrl, address) {
  const base = (rpcUrl || 'https://api.trongrid.io').replace(/\/$/, '')
  const res = await fetch(`${base}/v1/accounts/${address}`)
  if (!res.ok) throw new Error(`Tron API ${res.status}`)
  const data = await res.json()
  const acct = data?.data?.[0]
  const balance = acct?.balance || 0
  return balance / 1e6 // sun → TRX
}

export async function fetchBalance(network, address) {
  if (!network || !address) return null
  switch (network.network_type) {
    case 'evm':    return fetchEvmBalance(network.rpc_url, address)
    case 'solana': return fetchSolanaBalance(network.rpc_url, address)
    case 'tron':   return fetchTronBalance(network.rpc_url, address)
    default: throw new Error(`Unsupported chain type: ${network.network_type}`)
  }
}

export function chainTypeForNetwork(network) {
  return network?.network_type || 'evm'
}

export function explorerAddressUrl(network, address) {
  if (!network?.explorer_url || !address) return null
  const base = network.explorer_url.replace(/\/$/, '')
  // tronscan uses /#/address/, others use /address/
  if (network.network_type === 'tron' && base.endsWith('#')) {
    return `${base}/address/${address}`
  }
  return `${base}/address/${address}`
}
