import { useCallback, useEffect, useRef, useState } from 'react'
import { identificar } from '../api/client'
import styles from './CameraScanner.module.css'

const CONFIANCA_MINIMA = 0.5

export default function CameraScanner({ modo = 'ao-vivo', intervaloMs = 2500 }) {
  const videoRef = useRef(null)
  const canvasRef = useRef(null)
  const streamRef = useRef(null)
  const ocupadoRef = useRef(false)
  const [cameraAtiva, setCameraAtiva] = useState(false)
  const [erro, setErro] = useState(null)
  const [resultado, setResultado] = useState(null)
  const [carregando, setCarregando] = useState(false)
  const [statusProcessamento, setStatusProcessamento] = useState(null)

  const pararCamera = useCallback(() => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(t => t.stop())
      streamRef.current = null
    }
    if (videoRef.current) {
      videoRef.current.srcObject = null
    }
    setCameraAtiva(false)
  }, [])

  const iniciarCamera = useCallback(async () => {
    setErro(null)
    if (!window.isSecureContext) {
      setErro(
        'A câmera ao vivo exige uma conexão HTTPS segura. Neste endereço HTTP, use Tirar foto ou Galeria.',
      )
      return
    }
    if (!navigator.mediaDevices?.getUserMedia) {
      setErro('Este navegador não oferece câmera ao vivo. Use Tirar foto ou Galeria.')
      return
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: {
          facingMode: { ideal: 'environment' },
          width: { ideal: 1280 },
          height: { ideal: 720 },
        },
        audio: false,
      })
      streamRef.current = stream
      if (videoRef.current) {
        videoRef.current.srcObject = stream
        await videoRef.current.play()
      }
      setCameraAtiva(true)
    } catch (e) {
      const permissaoNegada = e?.name === 'NotAllowedError' || e?.name === 'SecurityError'
      setErro(permissaoNegada
        ? 'A permissão da câmera foi negada. Libere-a nas configurações do site e tente novamente.'
        : 'Não foi possível iniciar a câmera. Verifique se ela está livre e tente novamente.')
    }
  }, [])

  const capturarFrame = useCallback(() => {
    const video = videoRef.current
    const canvas = canvasRef.current
    if (!video || !canvas || video.readyState < 2) return null

    const w = video.videoWidth
    const h = video.videoHeight
    if (!w || !h) return null

    canvas.width = w
    canvas.height = h
    const ctx = canvas.getContext('2d')
    ctx.drawImage(video, 0, 0, w, h)

    return new Promise(resolve => {
      canvas.toBlob(blob => resolve(blob), 'image/jpeg', 0.85)
    })
  }, [])

  const enviarFrame = useCallback(async () => {
    if (ocupadoRef.current) return
    const blob = await capturarFrame()
    if (!blob) return

    ocupadoRef.current = true
    setCarregando(true)
    setStatusProcessamento('enviando')
    setErro(null)

    try {
      const file = new File([blob], `camera-${Date.now()}.jpg`, { type: 'image/jpeg' })
      const dados = await identificar(file, setStatusProcessamento)
      setResultado(dados)
    } catch (e) {
      setErro(e.message)
    } finally {
      ocupadoRef.current = false
      setCarregando(false)
      setStatusProcessamento(null)
    }
  }, [capturarFrame])

  useEffect(() => {
    iniciarCamera()
    return () => pararCamera()
  }, [iniciarCamera, pararCamera])

  useEffect(() => {
    if (modo !== 'ao-vivo' || !cameraAtiva) return undefined

    const id = window.setInterval(() => {
      enviarFrame()
    }, intervaloMs)

    return () => window.clearInterval(id)
  }, [modo, cameraAtiva, intervaloMs, enviarFrame])

  const confiancaPct = resultado ? Math.round(resultado.confianca * 100) : 0
  const baixaConfianca = resultado && resultado.confianca < CONFIANCA_MINIMA

  return (
    <div className={styles.wrap}>
      <div className={styles.viewfinder}>
        <video
          ref={videoRef}
          className={styles.video}
          playsInline
          muted
          autoPlay
        />
        <canvas ref={canvasRef} className={styles.canvas} />

        {resultado && (
          <div
            className={`${styles.overlay} ${baixaConfianca ? styles.overlayAlerta : ''}`}
          >
            <span className={styles.overlayNome}>{resultado.produto_nome}</span>
            <span className={styles.overlayPlu}>PLU {resultado.produto_codigo}</span>
            <span className={styles.overlayConf}>{confiancaPct}%</span>
            {baixaConfianca && (
              <span className={styles.overlayAviso}>Revise manualmente</span>
            )}
          </div>
        )}

        {carregando && modo === 'ao-vivo' && (
          <div className={styles.scanning}>
            {statusProcessamento === 'pendente' ? 'Na fila...' : 'Analisando...'}
          </div>
        )}
      </div>

      {modo === 'foto' && (
        <div className={styles.acoes}>
          <button
            type="button"
            className={styles.btnCaptura}
            onClick={enviarFrame}
            disabled={!cameraAtiva || carregando}
          >
            {carregando ? 'Identificando...' : 'Tirar foto e identificar'}
          </button>
        </div>
      )}

      {modo === 'ao-vivo' && (
        <p className={styles.hint}>
          Aponte para a hortaliça — a identificação atualiza automaticamente a cada{' '}
          {intervaloMs / 1000}s.
        </p>
      )}

      {erro && <p className={styles.erro}>{erro}</p>}
      {erro && !cameraAtiva && window.isSecureContext && navigator.mediaDevices?.getUserMedia && (
        <button type="button" className={styles.btnTentar} onClick={iniciarCamera}>
          Tentar abrir a câmera novamente
        </button>
      )}

      {resultado && modo === 'foto' && (
        <div className={styles.cardResumo}>
          <strong>{resultado.produto_nome}</strong>
          <span>PLU {resultado.produto_codigo} · {confiancaPct}%</span>
          {baixaConfianca && <span className={styles.alerta}>Baixa confiança — confira no caixa</span>}
        </div>
      )}
    </div>
  )
}
