import { useEffect, useState } from 'react'
import { buscarHistorico } from '../api/client'
import styles from './Historico.module.css'

const STATUS_LABELS = {
  pendente: 'Na fila',
  processando: 'Processando',
  concluido: 'Concluído',
  erro: 'Erro',
}

const STATUS_CLASSES = {
  pendente: 'statusPendente',
  processando: 'statusProcessando',
  concluido: 'statusConcluido',
  erro: 'statusErro',
}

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
    let ativo = true

    async function carregar() {
      try {
        const data = await buscarHistorico(limit)
        if (ativo) {
          setRegistros(data)
          setErro(null)
        }
      } catch (e) {
        if (ativo) setErro(e.message)
      } finally {
        if (ativo) setCarregando(false)
      }
    }

    setCarregando(true)
    carregar()
    const intervalId = window.setInterval(carregar, 3000)

    return () => {
      ativo = false
      window.clearInterval(intervalId)
    }
  }, [limit])

  return (
    <div className={styles.pagina}>
      <div className={styles.header}>
        <div>
          <h1 className={styles.titulo}>Histórico</h1>
          <p className={styles.subtitulo}>Atualização automática das tarefas da fila.</p>
        </div>
        <select
          className={styles.select}
          value={limit}
          onChange={e => {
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
            <span>Status</span>
            <span>Código PLU</span>
            <span>Confiança</span>
            <span>Data/Hora</span>
          </div>
          {registros.map(record => (
            <div key={record.id} className={styles.linha}>
              <span className={styles.id} data-label="Registro">#{record.id}</span>
              <span className={styles.nome} data-label="Produto">
                {record.produto_nome ?? 'Aguardando resultado'}
              </span>
              <span data-label="Status">
                <span className={`${styles.status} ${styles[STATUS_CLASSES[record.status]] ?? ''}`}>
                  {STATUS_LABELS[record.status] ?? record.status}
                </span>
              </span>
              <span data-label="Código PLU">
                <code className={styles.plu}>{record.produto_codigo ?? '—'}</code>
              </span>
              <span data-label="Confiança">
                {record.confianca != null ? (
                  <span
                    className={styles.badge}
                    style={{
                      background: record.confianca >= 0.8 ? '#dcfce7' : record.confianca >= 0.5 ? '#fef9c3' : '#fee2e2',
                      color: record.confianca >= 0.8 ? '#14532d' : record.confianca >= 0.5 ? '#713f12' : '#7f1d1d',
                    }}
                  >
                    {Math.round(record.confianca * 100)}%
                  </span>
                ) : (
                  <span className={styles.badge}>—</span>
                )}
              </span>
              <span className={styles.data} data-label="Data/Hora">
                {formatarData(record.created_at)}
              </span>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
