const BASE = '/api/v1'
const TOKEN_KEY = 'hortivision_token'

export function getToken() {
  return localStorage.getItem(TOKEN_KEY)
}

export function setToken(token) {
  localStorage.setItem(TOKEN_KEY, token)
}

export function clearToken() {
  localStorage.removeItem(TOKEN_KEY)
}

function authHeaders(extra = {}) {
  const token = getToken()
  if (!token) return extra
  return { ...extra, Authorization: `Bearer ${token}` }
}

async function parseError(res, fallback) {
  try {
    const data = await res.json()
    if (data?.detail) {
      return typeof data.detail === 'string' ? data.detail : fallback
    }
  } catch {
    /* ignore */
  }
  return fallback
}

export async function login(email, senha) {
  const res = await fetch(`${BASE}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, senha }),
  })
  if (res.status === 401) throw new Error('E-mail ou senha incorretos.')
  if (!res.ok) throw new Error(await parseError(res, 'Erro ao entrar.'))
  const data = await res.json()
  setToken(data.access_token)
  return data
}

export async function registro(nome, email, senha) {
  const res = await fetch(`${BASE}/auth/registro`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ nome, email, senha }),
  })
  if (res.status === 400) throw new Error('E-mail já cadastrado.')
  if (!res.ok) throw new Error(await parseError(res, 'Erro ao criar conta.'))
  return res.json()
}

const sleep = ms => new Promise(resolve => window.setTimeout(resolve, ms))

export async function consultarIdentificacao(id) {
  const res = await fetch(`${BASE}/identificar/${id}`, {
    headers: authHeaders(),
  })
  if (res.status === 401) throw new Error('Sua sessão expirou. Entre novamente.')
  if (res.status === 404) throw new Error('Identificação não encontrada.')
  if (!res.ok) throw new Error(await parseError(res, 'Erro ao consultar identificação.'))
  return res.json()
}

async function aguardarIdentificacao(id, onStatus) {
  const deadline = Date.now() + 90000
  let lastStatus = null

  while (Date.now() < deadline) {
    const data = await consultarIdentificacao(id)
    if (data.status !== lastStatus) {
      lastStatus = data.status
      onStatus?.(data.status)
    }
    if (data.status === 'concluido') return data
    if (data.status === 'erro') {
      throw new Error(data.erro || 'A identificação falhou após as tentativas automáticas.')
    }
    await sleep(1000)
  }

  throw new Error('A tarefa continua na fila. Consulte o Histórico em alguns instantes.')
}

export async function identificar(file, onStatus) {
  const form = new FormData()
  form.append('file', file)
  const controller = new AbortController()
  const timeoutId = window.setTimeout(() => controller.abort(), 15000)

  let res
  try {
    res = await fetch(`${BASE}/identificar`, {
      method: 'POST',
      headers: authHeaders(),
      body: form,
      signal: controller.signal,
    })
  } catch (error) {
    if (error.name === 'AbortError') {
      throw new Error('O envio demorou demais. Verifique os serviços e tente novamente.')
    }
    throw new Error('Não foi possível enviar a imagem. Verifique se os serviços estão em execução.')
  } finally {
    window.clearTimeout(timeoutId)
  }

  if (res.status === 401) throw new Error('Faça login para identificar imagens.')
  if (res.status === 413) throw new Error('Imagem maior que 10 MB.')
  if (res.status === 415) throw new Error('Formato não suportado. Use JPEG, PNG ou WebP.')
  if (res.status === 502 || res.status === 503) {
    throw new Error(await parseError(res, 'Serviço de IA indisponível.'))
  }
  if (!res.ok) throw new Error(await parseError(res, 'Erro ao identificar imagem.'))

  const task = await res.json()
  onStatus?.(task.status)
  return aguardarIdentificacao(task.identificacao_id, onStatus)
}

export async function buscarStatusModelo() {
  const res = await fetch(`${BASE}/status/modelo`)
  if (!res.ok) return { disponivel: false, status: 'unreachable' }
  return res.json()
}

export async function fetchMe() {
  const res = await fetch(`${BASE}/auth/me`, { headers: authHeaders() })
  if (res.status === 401) throw new Error('Sessão expirada.')
  if (!res.ok) throw new Error(await parseError(res, 'Erro ao carregar perfil.'))
  return res.json()
}

export async function buscarHistorico(limit = 20) {
  const res = await fetch(`${BASE}/historico?limit=${limit}`, {
    headers: authHeaders(),
  })
  if (res.status === 401) throw new Error('Faça login para ver o histórico.')
  if (!res.ok) throw new Error(await parseError(res, 'Erro ao buscar histórico.'))
  return res.json()
}

export async function buscarAnalytics() {
  const res = await fetch(`${BASE}/analytics/resumo`, {
    headers: authHeaders(),
  })
  if (res.status === 401) throw new Error('Faça login para consultar os indicadores.')
  if (!res.ok) throw new Error(await parseError(res, 'Erro ao carregar mineração de dados.'))
  return res.json()
}
