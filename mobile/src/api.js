export const TOKEN_KEY = 'hortivision_token'
export const API_KEY = 'hortivision_api_url'

function base(value) {
  const clean = value.trim().replace(/\/+$/, '')
  return clean.endsWith('/api/v1') ? clean : `${clean}/api/v1`
}

async function errorMessage(response, fallback) {
  try {
    const data = await response.json()
    return typeof data?.detail === 'string' ? data.detail : fallback
  } catch {
    return fallback
  }
}

async function request(apiUrl, path, options = {}, token = null) {
  const headers = { ...(options.headers || {}) }
  if (token) headers.Authorization = `Bearer ${token}`
  let response
  try {
    response = await fetch(`${base(apiUrl)}${path}`, { ...options, headers })
  } catch {
    throw new Error('Não foi possível acessar a API. Confira o endereço e a rede Wi-Fi.')
  }
  if (response.status === 401) throw new Error('Sessão expirada. Entre novamente.')
  if (!response.ok) throw new Error(await errorMessage(response, 'Erro ao comunicar com o servidor.'))
  return response.json()
}

export function login(apiUrl, email, senha) {
  return request(apiUrl, '/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, senha }),
  })
}

export function registrar(apiUrl, nome, email, senha) {
  return request(apiUrl, '/auth/registro', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ nome, email, senha }),
  })
}

export const buscarPerfil = (apiUrl, token) => request(apiUrl, '/auth/me', {}, token)
export const buscarHistorico = (apiUrl, token) => request(apiUrl, '/historico?limit=50', {}, token)
export const consultarIdentificacao = (apiUrl, token, id) => request(apiUrl, `/identificar/${id}`, {}, token)

export function enviarImagem(apiUrl, token, asset) {
  const form = new FormData()
  form.append('file', {
    uri: asset.uri,
    name: asset.fileName || `foto-${Date.now()}.jpg`,
    type: asset.mimeType || 'image/jpeg',
  })
  return request(apiUrl, '/identificar', { method: 'POST', body: form }, token)
}

export async function aguardarResultado(apiUrl, token, id, onStatus) {
  const deadline = Date.now() + 90000
  while (Date.now() < deadline) {
    const result = await consultarIdentificacao(apiUrl, token, id)
    onStatus?.(result.status)
    if (result.status === 'concluido') return result
    if (result.status === 'erro') throw new Error(result.erro || 'A identificação não pôde ser concluída.')
    await new Promise(resolve => setTimeout(resolve, 1200))
  }
  throw new Error('A tarefa continua na fila. Consulte o histórico em instantes.')
}
