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
          <span className={styles.logoIcone}>🌿</span>
          <span className={styles.logoNome}>HortiVision</span>
        </div>
        <nav className={styles.nav}>
          <button
            type="button"
            className={`${styles.navBtn} ${pagina === 'identificar' ? styles.ativo : ''}`}
            onClick={() => setPagina('identificar')}
          >
            Identificar
          </button>
          <button
            type="button"
            className={`${styles.navBtn} ${pagina === 'historico' ? styles.ativo : ''}`}
            onClick={() => setPagina('historico')}
          >
            Histórico
          </button>
          {usuario && <span className={styles.usuario}>{usuario.nome}</span>}
          <button type="button" className={styles.navBtn} onClick={onSair}>
            Sair
          </button>
        </nav>
      </header>

      <main className={styles.main}>
        {pagina === 'identificar' ? <Identificar /> : <Historico />}
      </main>
    </div>
  )
}
