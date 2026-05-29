import { useState } from 'react'
import { login, registro } from '../api/client'
import styles from './Login.module.css'

export default function Login({ onAutenticado }) {
  const [modo, setModo] = useState('login')
  const [nome, setNome] = useState('')
  const [email, setEmail] = useState('')
  const [senha, setSenha] = useState('')
  const [carregando, setCarregando] = useState(false)
  const [erro, setErro] = useState(null)

  async function onSubmit(e) {
    e.preventDefault()
    setCarregando(true)
    setErro(null)
    try {
      if (modo === 'registro') {
        await registro(nome, email, senha)
      }
      await login(email, senha)
      onAutenticado()
    } catch (err) {
      setErro(err.message)
    } finally {
      setCarregando(false)
    }
  }

  return (
    <div className={styles.pagina}>
      <div className={styles.card}>
        <h1 className={styles.titulo}>HortiVision</h1>
        <p className={styles.subtitulo}>
          {modo === 'login' ? 'Entre com sua conta de funcionário' : 'Crie sua conta'}
        </p>

        <form className={styles.form} onSubmit={onSubmit}>
          {modo === 'registro' && (
            <label className={styles.label}>
              Nome
              <input
                type="text"
                value={nome}
                onChange={e => setNome(e.target.value)}
                required
                autoComplete="name"
              />
            </label>
          )}
          <label className={styles.label}>
            E-mail
            <input
              type="email"
              value={email}
              onChange={e => setEmail(e.target.value)}
              required
              autoComplete="email"
            />
          </label>
          <label className={styles.label}>
            Senha
            <input
              type="password"
              value={senha}
              onChange={e => setSenha(e.target.value)}
              required
              minLength={6}
              autoComplete={modo === 'login' ? 'current-password' : 'new-password'}
            />
          </label>

          {erro && <p className={styles.erro}>{erro}</p>}

          <button type="submit" className={styles.btn} disabled={carregando}>
            {carregando ? 'Aguarde...' : modo === 'login' ? 'Entrar' : 'Criar conta'}
          </button>
        </form>

        <button
          type="button"
          className={styles.alternar}
          onClick={() => {
            setModo(modo === 'login' ? 'registro' : 'login')
            setErro(null)
          }}
        >
          {modo === 'login' ? 'Não tem conta? Cadastre-se' : 'Já tem conta? Entrar'}
        </button>
      </div>
    </div>
  )
}
