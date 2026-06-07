import { useEffect, useState } from 'react'
import styles from './InstallApp.module.css'

export default function InstallApp() {
  const [prompt, setPrompt] = useState(null)

  useEffect(() => {
    function onBeforeInstall(event) {
      event.preventDefault()
      setPrompt(event)
    }

    window.addEventListener('beforeinstallprompt', onBeforeInstall)
    return () => window.removeEventListener('beforeinstallprompt', onBeforeInstall)
  }, [])

  if (!prompt) return null

  async function instalar() {
    await prompt.prompt()
    await prompt.userChoice
    setPrompt(null)
  }

  return (
    <button type="button" className={styles.btn} onClick={instalar}>
      Instalar app
    </button>
  )
}
