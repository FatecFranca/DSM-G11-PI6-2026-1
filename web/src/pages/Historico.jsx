import { useState, useEffect } from 'react'
import { buscarHistorico } from '../api/client'
import styles from './Historico.module.css'

function formatarData(iso) {
  return new Date(iso).toLocaleString('pt-BR', {
    day: '2-digit', month: '2-digit', year: 'numeric',
    hour: '2-digit', minute: '2-digit',
  })
}

export default function Historico() {
  const [registros, setRegistros] = useState([])
  const [carregando, setCarregando] = useState(true)
  const [erro, setErro] = useState(null)
  const [limit, setLimit] = useState(20)

  useEffect(() => {
    setCarregando(true)
    setErro(null)
    buscarHistorico(limit)
      .then(setRegistros)
      .catch(e => setErro(e.message))
      .finally(() => setCarregando(false))
  }, [limit])

  return (
    <div className={styles.pagina}>
      <div className={styles.header}>
        <div>
          <h1 className={styles.titulo}>Histórico</h1>
          <p className={styles.subtitulo}>Identificações realizadas pelo sistema.</p>
        </div>
        <select
          className={styles.select}
          value={limit}
          onChange={e => setLimit(Number(e.target.value))}
        >
          <option value={10}>10 registros</option>
          <option value={20}>20 registros</option>
          <option value={50}>50 registros</option>
          <option value={100}>100 registros</option>
        </select>
      </div>

      {carregando && <p className={styles.estado}>Carregando...</p>}
      {erro && <p className={styles.erro}>{erro}</p>}

      {!carregando && !erro && registros.length === 0 && (
        <div className={styles.vazio}>
          <span>🌱</span>
          <p>Nenhuma identificação registrada ainda.</p>
        </div>
      )}

      {!carregando && registros.length > 0 && (
        <div className={styles.tabela}>
          <div className={styles.cabecalho}>
            <span>#</span>
            <span>Produto</span>
            <span>Código PLU</span>
            <span>Confiança</span>
            <span>Data/Hora</span>
          </div>
          {registros.map(r => (
            <div key={r.id} className={styles.linha}>
              <span className={styles.id}>{r.id}</span>
              <span className={styles.nome}>{r.product_name}</span>
              <span>
                <code className={styles.plu}>{r.product_code}</code>
              </span>
              <span>
                <span
                  className={styles.badge}
                  style={{
                    background: r.confidence >= 0.8 ? '#dcfce7' : r.confidence >= 0.5 ? '#fef9c3' : '#fee2e2',
                    color: r.confidence >= 0.8 ? '#14532d' : r.confidence >= 0.5 ? '#713f12' : '#7f1d1d',
                  }}
                >
                  {Math.round(r.confidence * 100)}%
                </span>
              </span>
              <span className={styles.data}>{formatarData(r.timestamp)}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
