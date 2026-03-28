import { useState, useRef } from 'react'
import { identificar } from '../api/client'
import styles from './Identificar.module.css'

export default function Identificar() {
  const [preview, setPreview] = useState(null)
  const [arquivo, setArquivo] = useState(null)
  const [resultado, setResultado] = useState(null)
  const [carregando, setCarregando] = useState(false)
  const [erro, setErro] = useState(null)
  const inputRef = useRef()

  function onArquivo(e) {
    const file = e.target.files[0]
    if (!file) return
    setArquivo(file)
    setPreview(URL.createObjectURL(file))
    setResultado(null)
    setErro(null)
  }

  function onDrop(e) {
    e.preventDefault()
    const file = e.dataTransfer.files[0]
    if (!file) return
    setArquivo(file)
    setPreview(URL.createObjectURL(file))
    setResultado(null)
    setErro(null)
  }

  async function onEnviar() {
    if (!arquivo) return
    setCarregando(true)
    setErro(null)
    try {
      const dados = await identificar(arquivo)
      setResultado(dados)
    } catch (e) {
      setErro(e.message)
    } finally {
      setCarregando(false)
    }
  }

  function onLimpar() {
    setPreview(null)
    setArquivo(null)
    setResultado(null)
    setErro(null)
    inputRef.current.value = ''
  }

  const confiancaPct = resultado ? Math.round(resultado.confidence * 100) : 0

  return (
    <div className={styles.pagina}>
      <h1 className={styles.titulo}>Identificar Hortaliça</h1>
      <p className={styles.subtitulo}>Envie uma foto de fruta ou vegetal para identificação automática.</p>

      <div
        className={`${styles.dropzone} ${preview ? styles.comPreview : ''}`}
        onClick={() => !preview && inputRef.current.click()}
        onDrop={onDrop}
        onDragOver={e => e.preventDefault()}
      >
        {preview ? (
          <img src={preview} alt="Prévia" className={styles.preview} />
        ) : (
          <>
            <span className={styles.icone}>🌿</span>
            <p>Arraste uma imagem ou <strong>clique para selecionar</strong></p>
            <span className={styles.hint}>JPEG, PNG ou WebP — máx. 10 MB</span>
          </>
        )}
        <input
          ref={inputRef}
          type="file"
          accept="image/jpeg,image/png,image/webp"
          onChange={onArquivo}
          hidden
        />
      </div>

      {arquivo && (
        <div className={styles.acoes}>
          <button className={styles.btnSecundario} onClick={onLimpar}>
            Limpar
          </button>
          <button
            className={styles.btnPrimario}
            onClick={onEnviar}
            disabled={carregando}
          >
            {carregando ? 'Identificando...' : 'Identificar'}
          </button>
        </div>
      )}

      {erro && <p className={styles.erro}>{erro}</p>}

      {resultado && (
        <div className={styles.card}>
          <div className={styles.cardHeader}>
            <span className={styles.cardIcone}>✅</span>
            <h2>{resultado.product_name}</h2>
          </div>
          <div className={styles.cardInfo}>
            <div className={styles.infoItem}>
              <span className={styles.infoLabel}>Código PLU</span>
              <span className={styles.infoValor}>{resultado.product_code}</span>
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
                backgroundColor: confiancaPct >= 80 ? '#22c55e' : confiancaPct >= 50 ? '#f59e0b' : '#ef4444',
              }}
            />
          </div>
        </div>
      )}
    </div>
  )
}
