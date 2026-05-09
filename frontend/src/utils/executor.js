// Plan executor — signs + broadcasts the steps an agent proposes.
// Seed phrase is supplied by the caller and used only to derive the signer
// for each step. It is never sent over the network.

let _ethersPromise = null
function loadEthers() {
  if (!_ethersPromise) _ethersPromise = import('ethers').then(m => m.ethers || m)
  return _ethersPromise
}

const EVM_PATH = "m/44'/60'/0'/0"

async function deriveEvmSigner(mnemonic, index, rpcUrl) {
  const ethers = await loadEthers()
  const phrase = ethers.Mnemonic.fromPhrase(mnemonic)
  const hd = ethers.HDNodeWallet.fromMnemonic(phrase, EVM_PATH)
  const child = hd.deriveChild(index)
  const provider = new ethers.JsonRpcProvider(rpcUrl)
  return new ethers.Wallet(child.privateKey, provider)
}

function findEvmNetwork(networks, symbol) {
  const sym = (symbol || '').toUpperCase()
  return networks.find(n => n.network_type === 'evm' && n.symbol?.toUpperCase() === sym)
}

function findEvmWalletByIndex(walletsByChain, index) {
  return (walletsByChain.evm || []).find(w => w.index === index)
}

// Resolve a `to_address` that might be a literal 0x address or "wallet:N"
function resolveToAddress(toAddress, walletsByChain) {
  if (typeof toAddress === 'string' && toAddress.startsWith('wallet:')) {
    const idx = parseInt(toAddress.slice('wallet:'.length), 10)
    const w = findEvmWalletByIndex(walletsByChain, idx)
    if (!w) throw new Error(`Wallet #${idx} not derived`)
    return w.address
  }
  return toAddress
}

// ---------------------------------------------------------------------------
// Action executors — each returns { tx_hash, explorer_url }
// ---------------------------------------------------------------------------

export async function executeSend(step, ctx) {
  const ethers = await loadEthers()
  const { params } = step
  const network = findEvmNetwork(ctx.networks, params.chain_symbol)
  if (!network) throw new Error(`Unknown EVM chain ${params.chain_symbol}`)
  if (!network.rpc_url) throw new Error(`No RPC for ${network.name}`)
  const wallet = await deriveEvmSigner(ctx.seedPhrase, params.from_index, network.rpc_url)
  const to = resolveToAddress(params.to_address, ctx.walletsByChain)
  if (!ethers.isAddress(to)) throw new Error(`Invalid destination address: ${to}`)
  const value = ethers.parseEther(String(params.amount_native))
  const tx = await wallet.sendTransaction({ to, value })
  const explorer = network.explorer_url ? `${network.explorer_url.replace(/\/$/, '')}/tx/${tx.hash}` : null
  return { tx_hash: tx.hash, explorer_url: explorer, network: network.name }
}

export async function executeConsolidate(step, ctx, onSubStep) {
  const out = []
  const { params } = step
  for (const fromIndex of (params.from_indices || [])) {
    const subStep = {
      ...step,
      action: 'send',
      params: {
        chain_symbol: params.chain_symbol,
        from_index: fromIndex,
        to_address: `wallet:${params.to_index}`,
        amount_native: params.per_wallet_amount || null,
      },
    }
    // If no per-wallet amount specified, sweep ~95% of balance (leave gas room)
    if (!subStep.params.amount_native) {
      const ethers = await loadEthers()
      const network = findEvmNetwork(ctx.networks, params.chain_symbol)
      if (!network) throw new Error(`Unknown chain ${params.chain_symbol}`)
      const provider = new ethers.JsonRpcProvider(network.rpc_url)
      const w = findEvmWalletByIndex(ctx.walletsByChain, fromIndex)
      if (!w) throw new Error(`Wallet #${fromIndex} not derived`)
      const bal = await provider.getBalance(w.address)
      // Reserve 0.0005 native for gas + a 0.00001 dust threshold so we never
      // broadcast a 0-value or sub-dust transfer.
      const gasReserve = ethers.parseEther('0.0005')
      const dustThreshold = ethers.parseEther('0.00001')
      if (bal <= gasReserve + dustThreshold) {
        if (onSubStep) onSubStep({ status: 'skipped', label: `wallet:${fromIndex} — balance too low to cover gas` })
        continue
      }
      subStep.params.amount_native = ethers.formatEther(bal - gasReserve)
    }
    if (onSubStep) onSubStep({ status: 'sending', label: `wallet:${fromIndex} → wallet:${params.to_index} (${subStep.params.amount_native} ${params.chain_symbol})` })
    const result = await executeSend(subStep, ctx)
    out.push(result)
    if (onSubStep) onSubStep({ status: 'sent', label: `wallet:${fromIndex} → wallet:${params.to_index}`, tx_hash: result.tx_hash, explorer_url: result.explorer_url })
  }
  return { sub_results: out, network: out[0]?.network || params.chain_symbol }
}

export async function executeSwap(step, ctx) {
  const ethers = await loadEthers()
  const { params } = step
  const network = findEvmNetwork(ctx.networks, params.chain_symbol)
  if (!network) throw new Error(`Unknown EVM chain ${params.chain_symbol}`)
  const wallet = await deriveEvmSigner(ctx.seedPhrase, params.from_index, network.rpc_url)
  const fromAmountWei = ethers.parseEther(String(params.amount_native)).toString()

  // Curated to-token addresses by chain symbol (mainnet)
  const TO_TOKENS = {
    ETH:   { USDC: '0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48', USDT: '0xdAC17F958D2ee523a2206206994597C13D831ec7', DAI: '0x6B175474E89094C44Da98b954EedeAC495271d0F', WETH: '0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2' },
    MATIC: { USDC: '0x3c499c542cef5e3811E1192ce70d8cC03d5c3359', USDT: '0xc2132D05D31c914a87C6611C10748AEb04B58e8F', WETH: '0x7ceB23fD6bC0adD59E62ac25578270cFf1b9f619' },
    ARB:   { USDC: '0xaf88d065e77c8cC2239327C5EDb3A432268e5831', USDT: '0xFd086bC7CD5C481DCC9C85ebE478A1C0b69FCbb9', WETH: '0x82aF49447D8a07e3bd95BD0d56f35241523fBab1' },
    OP:    { USDC: '0x0b2C639c533813f4Aa9D7837CAf62653d097Ff85', USDT: '0x94b008aA00579c1307B0EF2c499aD98a8ce58e58', WETH: '0x4200000000000000000000000000000000000006' },
    BASE:  { USDC: '0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913', WETH: '0x4200000000000000000000000000000000000006' },
    BNB:   { USDC: '0x8AC76a51cc950d9822D68b83fE1Ad97B32Cd580d', USDT: '0x55d398326f99059fF775485246999027B3197955' },
  }
  const sym = (params.chain_symbol || '').toUpperCase()
  const targetSym = (params.to_token_symbol || '').toUpperCase()
  const toTokenAddr = TO_TOKENS[sym]?.[targetSym]
  if (!toTokenAddr) throw new Error(`Unsupported swap target ${targetSym} on ${sym}`)
  const fromTokenAddr = '0x0000000000000000000000000000000000000000' // native

  const url = new URL('https://li.quest/v1/quote')
  url.searchParams.set('fromChain', network.chain_id)
  url.searchParams.set('toChain', network.chain_id)
  url.searchParams.set('fromToken', fromTokenAddr)
  url.searchParams.set('toToken', toTokenAddr)
  url.searchParams.set('fromAmount', fromAmountWei)
  url.searchParams.set('fromAddress', wallet.address)
  url.searchParams.set('integrator', 'cryptovault')

  const res = await fetch(url.toString())
  if (!res.ok) {
    const body = await res.text()
    throw new Error(`LiFi quote failed (${res.status}): ${body.slice(0, 160)}`)
  }
  const quote = await res.json()
  const tr = quote.transactionRequest
  if (!tr) throw new Error('LiFi returned no transactionRequest')

  const tx = await wallet.sendTransaction({
    to: tr.to,
    data: tr.data,
    value: tr.value ? BigInt(tr.value) : 0n,
    gasLimit: tr.gasLimit ? BigInt(tr.gasLimit) : undefined,
  })
  const explorer = network.explorer_url ? `${network.explorer_url.replace(/\/$/, '')}/tx/${tx.hash}` : null
  return { tx_hash: tx.hash, explorer_url: explorer, network: network.name, expected_to_amount: quote.estimate?.toAmount }
}

// ---------------------------------------------------------------------------
// Top-level dispatcher
// ---------------------------------------------------------------------------

export async function executeStep(step, ctx, onSubStep) {
  switch (step.action) {
    case 'send':        return executeSend(step, ctx)
    case 'consolidate': return executeConsolidate(step, ctx, onSubStep)
    case 'swap':        return executeSwap(step, ctx)
    default: throw new Error(`Unsupported action: ${step.action}`)
  }
}

// Pre-flight validation — runs before showing approval card.
export function validatePlan(plan, ctx) {
  const errors = []
  for (const step of (plan?.steps || [])) {
    if (!['send', 'consolidate', 'swap'].includes(step.action)) {
      errors.push(`${step.id}: unsupported action ${step.action}`)
      continue
    }
    const p = step.params || {}
    if (step.action === 'send') {
      if (!findEvmNetwork(ctx.networks, p.chain_symbol)) errors.push(`${step.id}: unknown chain ${p.chain_symbol}`)
      if (typeof p.from_index !== 'number' || !findEvmWalletByIndex(ctx.walletsByChain, p.from_index))
        errors.push(`${step.id}: invalid from_index ${p.from_index}`)
      if (!p.to_address) errors.push(`${step.id}: missing to_address`)
      if (!p.amount_native) errors.push(`${step.id}: missing amount_native`)
    }
    if (step.action === 'consolidate') {
      if (!findEvmNetwork(ctx.networks, p.chain_symbol)) errors.push(`${step.id}: unknown chain ${p.chain_symbol}`)
      if (typeof p.to_index !== 'number') errors.push(`${step.id}: missing to_index`)
      if (!Array.isArray(p.from_indices) || p.from_indices.length === 0)
        errors.push(`${step.id}: empty from_indices`)
    }
    if (step.action === 'swap') {
      if (!findEvmNetwork(ctx.networks, p.chain_symbol)) errors.push(`${step.id}: unknown chain ${p.chain_symbol}`)
      if (typeof p.from_index !== 'number') errors.push(`${step.id}: missing from_index`)
      if (!p.to_token_symbol) errors.push(`${step.id}: missing to_token_symbol`)
      if (!p.amount_native) errors.push(`${step.id}: missing amount_native`)
    }
  }
  return errors
}
