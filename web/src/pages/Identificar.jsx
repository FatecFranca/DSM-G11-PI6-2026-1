import { useEffect, useState, useRef } from 'react'
import { buscarStatusModelo, identificar } from '../api/client'
import CameraScanner from '../components/CameraScanner'
import ResultadoCard from '../components/ResultadoCard'
import styles from './Identificar.module.css'

const MODOS = [
  { id: 'arquivo', label: 'Galeria' },
  { id: 'camera-vivo', label: 'Câmera ao vivo' },
  { id: 'camera-foto', label: 'Tirar foto' },
]

export default function Identificar() {
  const [modo, setModo] = useState('arquivo')
  const [preview, setPreview] = useState(null)
  const [arquivo, setArquivo] = useState(null)
  const [resultado, setResultado] = useState(null)
  const [carregando, setCarregando] = useState(false)
  const [statusProcessamento, setStatusProcessamento] = useState(null)
  const [erro, setErro] = useState(null)
  const [modelo, setModelo] = useState(null)
  const inputRef = useRef()
  const cameraInputRef = useRef()

  useEffect(() => {
    return () => {
      if (preview) URL.revokeObjectURL(preview)
    }
  }, [preview])

  useEffect(() => {
    buscarStatusModelo()
      .then(setModelo)
      .catch(() => setModelo({ disponivel: false, status: 'unreachable' }))
  }, [])

  function selecionarArquivo(file) {
    if (!file) return
    if (!file.type.startsWith('image/')) {
      setErro('Selecione uma imagem JPEG, PNG ou WebP.')
      return
    }
    setArquivo(file)
    setPreview(URL.createObjectURL(file))
    setResultado(null)
    setStatusProcessamento(null)
    setErro(null)
  }

  function onArquivo(e) {
    selecionarArquivo(e.target.files[0])
  }

  function onDrop(e) {
    e.preventDefault()
    selecionarArquivo(e.dataTransfer.files[0])
  }

  async function onEnviar() {
    if (!arquivo) return
    setCarregando(true)
    setStatusProcessamento('enviando')
    setErro(null)
    try {
      const dados = await identificar(arquivo, setStatusProcessamento)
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
    setStatusProcessamento(null)
    setErro(null)
    if (inputRef.current) inputRef.current.value = ''
    if (cameraInputRef.current) cameraInputRef.current.value = ''
  }

  function trocarModo(novoModo) {
    setModo(novoModo)
    setErro(null)
    setResultado(null)
    onLimpar()
  }

  const cameraAoVivo = modo === 'camera-vivo'
  const tirarFoto = modo === 'camera-foto'

  return (
    <div className={styles.pagina}>
      <h1 className={styles.titulo}>Identificar Hortaliça</h1>
      <p className={styles.subtitulo}>
        Use a câmera do celular em tempo real ou envie uma foto do produto.
      </p>

      {modelo && !modelo.disponivel && (
        <div className={styles.avisoModelo} role="status">
          <strong>Serviço de IA indisponível</strong>
          <span>
            {modelo.status === 'waiting_for_model'
              ? 'A tarefa pode ser enviada, mas irá para retry/DLQ até o modelo treinado ser instalado.'
              : 'A tarefa pode ser enviada e será reprocessada automaticamente pela fila.'}
          </span>
        </div>
      )}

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

      {cameraAoVivo ? (
        <CameraScanner
          key={modo}
          modo="ao-vivo"
          intervaloMs={2500}
        />
      ) : (
        <>
          <div
            className={`${styles.dropzone} ${preview ? styles.comPreview : ''}`}
            onClick={() => {
              if (!preview) {
                const ref = tirarFoto ? cameraInputRef : inputRef
                ref.current?.click()
              }
            }}
            onKeyDown={e => {
              if (!preview && (e.key === 'Enter' || e.key === ' ')) {
                const ref = tirarFoto ? cameraInputRef : inputRef
                ref.current?.click()
              }
            }}
            onDrop={onDrop}
            onDragOver={e => e.preventDefault()}
            role="button"
            tabIndex={preview ? -1 : 0}
            aria-label={tirarFoto ? 'Abrir a câmera para tirar foto' : 'Selecionar foto da galeria'}
          >
            {preview ? (
              <img src={preview} alt="Prévia" className={styles.preview} />
            ) : (
              <>
                <span className={styles.icone} aria-hidden="true">+</span>
                <p>
                  <strong>
                    {tirarFoto ? 'Toque para abrir a câmera' : 'Toque para escolher uma foto'}
                  </strong>
                </p>
                <span className={styles.hint}>
                  {tirarFoto
                    ? 'Depois de fotografar, confirme a imagem para continuar.'
                    : 'Escolha uma imagem salva no celular ou computador.'}
                </span>
              </>
            )}
            <input
              ref={inputRef}
              type="file"
              accept="image/jpeg,image/png,image/webp"
              onChange={onArquivo}
              hidden
            />
            <input
              ref={cameraInputRef}
              type="file"
              accept="image/*"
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
                {carregando
                  ? statusProcessamento === 'pendente'
                    ? 'Aguardando na fila...'
                    : statusProcessamento === 'processando'
                      ? 'Processando pela IA...'
                      : 'Enviando...'
                  : 'Identificar'}
              </button>
            </div>
          )}

          {carregando && (
            <p className={styles.statusFila} role="status">
              Você pode acompanhar esta tarefa no Histórico.
            </p>
          )}
          {erro && <p className={styles.erro}>{erro}</p>}
          <ResultadoCard resultado={resultado} />
        </>
      )}
    </div>
  )
}
