import { useState } from 'react'
import Identificar from './pages/Identificar'
import Historico from './pages/Historico'
import styles from './App.module.css'

export default function App() {
  const [pagina, setPagina] = useState('identificar')

  return (
    <div className={styles.app}>
      <header className={styles.header}>
        <div className={styles.logo}>
          <span className={styles.logoIcone}>🌿</span>
          <span className={styles.logoNome}>HortiVision</span>
        </div>
        <nav className={styles.nav}>
          <button
            className={`${styles.navBtn} ${pagina === 'identificar' ? styles.ativo : ''}`}
            onClick={() => setPagina('identificar')}
          >
            Identificar
          </button>
          <button
            className={`${styles.navBtn} ${pagina === 'historico' ? styles.ativo : ''}`}
            onClick={() => setPagina('historico')}
          >
            Histórico
          </button>
        </nav>
      </header>

      <main className={styles.main}>
        {pagina === 'identificar' ? <Identificar /> : <Historico />}
      </main>
    </div>
  )
}
