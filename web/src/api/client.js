const BASE = '/api/v1'

export async function identificar(file) {
  const form = new FormData()
  form.append('file', file)

  const res = await fetch(`${BASE}/identify`, { method: 'POST', body: form })

  if (res.status === 413) throw new Error('Imagem maior que 10 MB.')
  if (res.status === 415) throw new Error('Formato não suportado. Use JPEG, PNG ou WebP.')
  if (res.status === 502) throw new Error('Serviço de IA indisponível.')
  if (!res.ok) throw new Error('Erro ao identificar imagem.')

  return res.json()
}

export async function buscarHistorico(limit = 20) {
  const res = await fetch(`${BASE}/history?limit=${limit}`)
  if (!res.ok) throw new Error('Erro ao buscar histórico.')
  return res.json()
}
