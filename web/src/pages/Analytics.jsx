import { useEffect, useState } from 'react'
import { buscarAnalytics } from '../api/client'
import styles from './Analytics.module.css'

function percent(value) {
  return value == null ? '—' : `${Math.round(value * 100)}%`
}

export default function Analytics() {
  const [dados, setDados] = useState(null)
  const [erro, setErro] = useState(null)

  useEffect(() => {
    buscarAnalytics().then(setDados).catch(error => setErro(error.message))
  }, [])

  if (erro) return <p className={styles.erro}>{erro}</p>
  if (!dados) return <p className={styles.estado}>Carregando indicadores...</p>

  const maxFrequency = Math.max(1, ...dados.frequencia_produtos.map(item => item.quantidade))
  const maxTimeline = Math.max(1, ...dados.serie_temporal.map(item => item.quantidade))

  return (
    <div className={styles.pagina}>
      <h1 className={styles.titulo}>Mineração de Dados</h1>
      <p className={styles.subtitulo}>
        Frequência, confiança, série temporal e agrupamentos K-Means.
      </p>

      <section className={styles.metricas}>
        <article><span>Total</span><strong>{dados.total}</strong></article>
        <article><span>Concluídas</span><strong>{dados.concluidas}</strong></article>
        <article><span>Na fila</span><strong>{dados.pendentes}</strong></article>
        <article><span>Confiança média</span><strong>{percent(dados.confianca_media)}</strong></article>
      </section>

      <div className={styles.grid}>
        <section className={styles.card}>
          <h2>Produtos mais identificados</h2>
          {dados.frequencia_produtos.length === 0 ? <p>Sem dados concluídos.</p> : (
            <div className={styles.barras}>
              {dados.frequencia_produtos.map(item => (
                <div key={item.produto} className={styles.barraLinha}>
                  <span>{item.produto}</span>
                  <div><i style={{ width: `${item.quantidade / maxFrequency * 100}%` }} /></div>
                  <strong>{item.quantidade}</strong>
                </div>
              ))}
            </div>
          )}
        </section>

        <section className={styles.card}>
          <h2>Série temporal</h2>
          {dados.serie_temporal.length === 0 ? <p>Sem dados concluídos.</p> : (
            <div className={styles.timeline}>
              {dados.serie_temporal.map(item => (
                <div key={item.data}>
                  <i style={{ height: `${Math.max(8, item.quantidade / maxTimeline * 110)}px` }} />
                  <strong>{item.quantidade}</strong>
                  <span>{item.data.slice(5)}</span>
                </div>
              ))}
            </div>
          )}
        </section>

        <section className={styles.card}>
          <h2>Confiança por produto</h2>
          <div className={styles.lista}>
            {dados.confianca_por_produto.map(item => (
              <div key={item.produto}>
                <span>{item.produto}</span>
                <strong>{percent(item.media)} ({item.amostras})</strong>
              </div>
            ))}
          </div>
        </section>

        <section className={styles.card}>
          <h2>K-Means: horário × confiança</h2>
          <div className={styles.lista}>
            {dados.clusters.map(item => (
              <div key={item.cluster}>
                <span>Cluster {item.cluster} · {item.hora_media.toFixed(1)}h</span>
                <strong>{percent(item.confianca_media)} · {item.quantidade} itens</strong>
              </div>
            ))}
          </div>
          <p className={styles.nota}>
            Agrupamento não supervisionado dos padrões de horário e confiança.
          </p>
        </section>
      </div>
    </div>
  )
}
