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
    let isMounted = true
    
    setCarregando(true)
    setErro(null)
    
    buscarHistorico(limit)
      .then(data => {
        if (isMounted) setRegistros(data)
      })
      .catch(e => {
        if (isMounted) setErro(e.message)
      })
      .finally(() => {
        if (isMounted) setCarregando(false)
      })
    
    return () => {
      isMounted = false
    }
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
          onChange={e => {
            setCarregando(true)
            setErro(null)
            setLimit(Number(e.target.value))
          }}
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
          <span aria-hidden="true">HV</span>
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
              <span className={styles.id} data-label="Registro">#{r.id}</span>
              <span className={styles.nome} data-label="Produto">{r.produto_nome ?? '—'}</span>
              <span data-label="Código PLU">
                <code className={styles.plu}>{r.produto_codigo ?? '—'}</code>
              </span>
              <span data-label="Confiança">
                {r.confianca != null ? (
                  <span
                    className={styles.badge}
                    style={{
                      background: r.confianca >= 0.8 ? '#dcfce7' : r.confianca >= 0.5 ? '#fef9c3' : '#fee2e2',
                      color: r.confianca >= 0.8 ? '#14532d' : r.confianca >= 0.5 ? '#713f12' : '#7f1d1d',
                    }}
                  >
                    {Math.round(r.confianca * 100)}%
                  </span>
                ) : (
                  <span className={styles.badge}>—</span>
                )}
              </span>
              <span className={styles.data} data-label="Data/Hora">{formatarData(r.created_at)}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
