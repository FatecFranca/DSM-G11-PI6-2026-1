import styles from './ResultadoCard.module.css'

const CONFIANCA_MINIMA = 0.5

export default function ResultadoCard({ resultado }) {
  if (!resultado) return null

  const confiancaPct = Math.round(resultado.confianca * 100)
  const baixaConfianca = resultado.confianca < CONFIANCA_MINIMA

  return (
    <div className={styles.card}>
      {baixaConfianca && (
        <p className={styles.aviso}>
          Confiança baixa ({confiancaPct}%) — confira o produto antes de registrar no caixa.
        </p>
      )}
      <div className={styles.cardHeader}>
        <span className={styles.cardIcone}>{baixaConfianca ? '⚠️' : '✅'}</span>
        <h2>{resultado.produto_nome}</h2>
      </div>
      <div className={styles.cardInfo}>
        <div className={styles.infoItem}>
          <span className={styles.infoLabel}>Código PLU</span>
          <span className={styles.infoValor}>{resultado.produto_codigo}</span>
        </div>
        <div className={styles.infoItem}>
          <span className={styles.infoLabel}>Confiança</span>
          <span className={styles.infoValor}>{confiancaPct}%</span>
        </div>
      </div>
      <div className={styles.barra}>
        <div
          className={styles.barraPreenchimento}
          style={{
            width: `${confiancaPct}%`,
            backgroundColor:
              confiancaPct >= 80 ? '#22c55e' : confiancaPct >= 50 ? '#f59e0b' : '#ef4444',
          }}
        />
      </div>
    </div>
  )
}
