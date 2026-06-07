import { useEffect, useState } from 'react'
import Identificar from './pages/Identificar'
import Historico from './pages/Historico'
import Login from './pages/Login'
import { clearToken, fetchMe, getToken } from './api/client'
import styles from './App.module.css'

export default function App() {
  const [autenticado, setAutenticado] = useState(() => Boolean(getToken()))
  const [usuario, setUsuario] = useState(null)
  const [pagina, setPagina] = useState('identificar')

  useEffect(() => {
    if (!autenticado) return
    if (!autenticado) {
      setUsuario(null)
      return
    }
    
    let isMounted = true
    
    fetchMe()
      .then(user => {
        if (isMounted) setUsuario(user)
      })
      .catch(() => {
        if (isMounted) {
          clearToken()
          setAutenticado(false)
        }
      })
    
    return () => {
      isMounted = false
    }
  }, [autenticado])

  function onSair() {
    clearToken()
    setAutenticado(false)
    setUsuario(null)
  }

  if (!autenticado) {
    return (
      <div className={styles.app}>
        <main className={styles.main}>
          <Login onAutenticado={() => setAutenticado(true)} />
        </main>
      </div>
    )
  }

  return (
    <div className={styles.app}>
      <header className={styles.header}>
        <div className={styles.logo}>
          <span className={styles.logoIcone} aria-hidden="true">HV</span>
          <span className={styles.logoNome}>HortiVision</span>
        </div>
        <div className={styles.conta}>
          {usuario && <span className={styles.usuario}>{usuario.nome}</span>}
          <button type="button" className={styles.sairBtn} onClick={onSair}>
            Sair
          </button>
        </div>
      </header>

      <main className={styles.main}>
        {pagina === 'identificar' ? <Identificar /> : <Historico />}
      </main>

      <nav className={styles.nav} aria-label="Navegação principal">
        <button
          type="button"
          className={`${styles.navBtn} ${pagina === 'identificar' ? styles.ativo : ''}`}
          onClick={() => setPagina('identificar')}
          aria-current={pagina === 'identificar' ? 'page' : undefined}
        >
          <span className={styles.navIcone} aria-hidden="true">⌾</span>
          <span>Identificar</span>
        </button>
        <button
          type="button"
          className={`${styles.navBtn} ${pagina === 'historico' ? styles.ativo : ''}`}
          onClick={() => setPagina('historico')}
          aria-current={pagina === 'historico' ? 'page' : undefined}
        >
          <span className={styles.navIcone} aria-hidden="true">≡</span>
          <span>Histórico</span>
        </button>
      </nav>
    </div>
  )
}
