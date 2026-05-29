import { useState, useRef } from 'react'
import { identificar } from '../api/client'
import CameraScanner from '../components/CameraScanner'
import ResultadoCard from '../components/ResultadoCard'
import styles from './Identificar.module.css'

const MODOS = [
  { id: 'arquivo', label: 'Arquivo' },
  { id: 'camera-vivo', label: 'Câmera ao vivo' },
  { id: 'camera-foto', label: 'Tirar foto' },
]

export default function Identificar() {
  const [modo, setModo] = useState('arquivo')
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
    if (inputRef.current) inputRef.current.value = ''
  }

  function trocarModo(novoModo) {
    setModo(novoModo)
    setErro(null)
    setResultado(null)
    onLimpar()
  }

  const usaCamera = modo === 'camera-vivo' || modo === 'camera-foto'

  return (
    <div className={styles.pagina}>
      <h1 className={styles.titulo}>Identificar Hortaliça</h1>
      <p className={styles.subtitulo}>
        Use a câmera do celular em tempo real ou envie uma foto do produto.
      </p>

      <div className={styles.tabs} role="tablist">
        {MODOS.map(m => (
          <button
            key={m.id}
            type="button"
            role="tab"
            aria-selected={modo === m.id}
            className={`${styles.tab} ${modo === m.id ? styles.tabAtivo : ''}`}
            onClick={() => trocarModo(m.id)}
          >
            {m.label}
          </button>
        ))}
      </div>

      {usaCamera ? (
        <CameraScanner
          key={modo}
          modo={modo === 'camera-vivo' ? 'ao-vivo' : 'foto'}
          intervaloMs={2500}
        />
      ) : (
        <>
          <div
            className={`${styles.dropzone} ${preview ? styles.comPreview : ''}`}
            onClick={() => !preview && inputRef.current?.click()}
            onDrop={onDrop}
            onDragOver={e => e.preventDefault()}
          >
            {preview ? (
              <img src={preview} alt="Prévia" className={styles.preview} />
            ) : (
              <>
                <span className={styles.icone}>🌿</span>
                <p>
                  Arraste uma imagem ou <strong>clique para selecionar</strong>
                </p>
                <span className={styles.hint}>JPEG, PNG ou WebP — máx. 10 MB</span>
              </>
            )}
            <input
              ref={inputRef}
              type="file"
              accept="image/jpeg,image/png,image/webp"
              capture="environment"
              onChange={onArquivo}
              hidden
            />
          </div>

          {arquivo && (
            <div className={styles.acoes}>
              <button type="button" className={styles.btnSecundario} onClick={onLimpar}>
                Limpar
              </button>
              <button
                type="button"
                className={styles.btnPrimario}
                onClick={onEnviar}
                disabled={carregando}
              >
                {carregando ? 'Identificando...' : 'Identificar'}
              </button>
            </div>
          )}

          {erro && <p className={styles.erro}>{erro}</p>}
          <ResultadoCard resultado={resultado} />
        </>
      )}
    </div>
  )
}
