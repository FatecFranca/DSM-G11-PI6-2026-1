import { useEffect, useRef, useState } from 'react'
import {
  ActivityIndicator,
  Alert,
  FlatList,
  Image,
  KeyboardAvoidingView,
  Platform,
  Pressable,
  SafeAreaView,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  View,
} from 'react-native'
import { StatusBar } from 'expo-status-bar'
import { CameraView, useCameraPermissions } from 'expo-camera'
import * as ImagePicker from 'expo-image-picker'
import * as SecureStore from 'expo-secure-store'

import {
  API_KEY,
  TOKEN_KEY,
  aguardarResultado,
  buscarHistorico,
  buscarPerfil,
  enviarImagem,
  login,
  registrar,
} from './src/api'

const DEFAULT_API = process.env.EXPO_PUBLIC_API_URL || 'http://192.168.0.165:8100'

function Button({ title, onPress, secondary = false, disabled = false }) {
  return (
    <Pressable
      onPress={onPress}
      disabled={disabled}
      style={({ pressed }) => [
        styles.button,
        secondary && styles.buttonSecondary,
        disabled && styles.disabled,
        pressed && !disabled && styles.pressed,
      ]}
    >
      <Text style={[styles.buttonText, secondary && styles.buttonSecondaryText]}>
        {title}
      </Text>
    </Pressable>
  )
}

function AuthScreen({ apiUrl, setApiUrl, onAuthenticated }) {
  const [mode, setMode] = useState('login')
  const [showSettings, setShowSettings] = useState(false)
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [loading, setLoading] = useState(false)

  async function submit() {
    if (!apiUrl.trim() || !email.trim() || password.length < 6 || (mode === 'register' && !name.trim())) {
      Alert.alert('Revise os dados', 'Informe email, senha e nome no cadastro.')
      return
    }

    setLoading(true)
    try {
      if (mode === 'register') await registrar(apiUrl, name.trim(), email.trim(), password)
      const session = await login(apiUrl, email.trim(), password)
      await SecureStore.setItemAsync(API_KEY, apiUrl.trim())
      await SecureStore.setItemAsync(TOKEN_KEY, session.access_token)
      await onAuthenticated(session.access_token)
    } catch (error) {
      Alert.alert('Nao foi possivel entrar', error.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <KeyboardAvoidingView behavior={Platform.OS === 'ios' ? 'padding' : undefined} style={styles.center}>
      <ScrollView contentContainerStyle={styles.authContent} keyboardShouldPersistTaps="handled">
        <View style={styles.brandMark}><Text style={styles.brandMarkText}>HV</Text></View>
        <Text style={styles.brand}>HortiVision</Text>
        <Text style={styles.subtitle}>Identificacao nativa de frutas e hortalicas</Text>

        <View style={styles.card}>
          <Text style={styles.cardTitle}>{mode === 'login' ? 'Entrar' : 'Criar conta'}</Text>

          {showSettings && (
            <View style={styles.settingsBox}>
              <Text style={styles.label}>Servidor da API</Text>
              <TextInput
                value={apiUrl}
                onChangeText={setApiUrl}
                autoCapitalize="none"
                autoCorrect={false}
                keyboardType="url"
                placeholder="http://IP-DO-PC:8100"
                style={styles.input}
              />
            </View>
          )}

          {mode === 'register' && (
            <>
              <Text style={styles.label}>Nome</Text>
              <TextInput value={name} onChangeText={setName} style={styles.input} />
            </>
          )}

          <Text style={styles.label}>E-mail</Text>
          <TextInput
            value={email}
            onChangeText={setEmail}
            autoCapitalize="none"
            keyboardType="email-address"
            style={styles.input}
          />

          <Text style={styles.label}>Senha</Text>
          <TextInput value={password} onChangeText={setPassword} secureTextEntry style={styles.input} />

          <Button
            title={loading ? 'Aguarde...' : mode === 'login' ? 'Entrar' : 'Criar conta'}
            onPress={submit}
            disabled={loading}
          />

          <Pressable onPress={() => setMode(mode === 'login' ? 'register' : 'login')}>
            <Text style={styles.link}>
              {mode === 'login' ? 'Nao tem conta? Cadastre-se' : 'Ja tem conta? Entrar'}
            </Text>
          </Pressable>

          <Pressable onPress={() => setShowSettings(!showSettings)}>
            <Text style={styles.settingsLink}>
              {showSettings ? 'Ocultar configuracoes' : 'Configuracoes'}
            </Text>
          </Pressable>
        </View>
      </ScrollView>
    </KeyboardAvoidingView>
  )
}

function LiveCamera({ onFrame, scanning, onToggleScanning, disabled }) {
  const [permission, requestPermission] = useCameraPermissions()
  const [cameraRef, setCameraRef] = useState(null)
  const busyRef = useRef(false)

  if (!permission) {
    return <View style={styles.cameraBox}><ActivityIndicator color="#166534" /></View>
  }

  if (!permission.granted) {
    return (
      <View style={styles.cameraBox}>
        <Text style={styles.emptyText}>Permita o uso da camera para abrir a camera ao vivo.</Text>
        <Button title="Permitir camera" onPress={requestPermission} />
      </View>
    )
  }

  async function captureFrame() {
    if (!cameraRef || disabled || busyRef.current) return
    busyRef.current = true
    const photo = await cameraRef.takePictureAsync({ quality: 0.8, skipProcessing: false })
    try {
      await onFrame({
        uri: photo.uri,
        fileName: `camera-ao-vivo-${Date.now()}.jpg`,
        mimeType: 'image/jpeg',
      })
    } finally {
      busyRef.current = false
    }
  }

  useEffect(() => {
    if (!scanning || disabled) return undefined
    captureFrame()
    const intervalId = setInterval(captureFrame, 5000)
    return () => clearInterval(intervalId)
  }, [cameraRef, scanning, disabled])

  return (
    <View style={styles.liveCard}>
      <CameraView ref={setCameraRef} style={styles.liveCamera} facing="back" />
      <Button
        title={scanning ? 'Parar identificacao ao vivo' : 'Iniciar identificacao ao vivo'}
        onPress={onToggleScanning}
        disabled={disabled && !scanning}
      />
      <Text style={styles.liveHint}>
        {scanning
          ? 'Scanner ligado: analisando automaticamente o que aparece na camera.'
          : 'A camera fica ligada. Toque em iniciar para analisar frames automaticamente.'}
      </Text>
    </View>
  )
}

function IdentifyScreen({ apiUrl, token }) {
  const [mode, setMode] = useState('live')
  const [asset, setAsset] = useState(null)
  const [result, setResult] = useState(null)
  const [status, setStatus] = useState(null)
  const [loading, setLoading] = useState(false)
  const [liveScanning, setLiveScanning] = useState(false)
  const [liveError, setLiveError] = useState(null)

  function setSelectedAsset(nextAsset) {
    setAsset(nextAsset)
    setResult(null)
    setStatus(null)
  }

  function changeMode(nextMode) {
    if (loading) return
    if (nextMode !== 'live') setLiveScanning(false)
    setMode(nextMode)
    setAsset(null)
    setResult(null)
    setStatus(null)
    setLiveError(null)
  }

  async function pickFromCamera() {
    const permission = await ImagePicker.requestCameraPermissionsAsync()
    if (!permission.granted) {
      Alert.alert('Permissao necessaria', 'Libere o acesso a camera nas configuracoes.')
      return
    }

    const picked = await ImagePicker.launchCameraAsync({
      mediaTypes: ['images'],
      allowsEditing: true,
      quality: 0.8,
    })
    if (!picked.canceled) setSelectedAsset(picked.assets[0])
  }

  async function pickFromGallery() {
    const permission = await ImagePicker.requestMediaLibraryPermissionsAsync()
    if (!permission.granted) {
      Alert.alert('Permissao necessaria', 'Libere o acesso as fotos nas configuracoes.')
      return
    }

    const picked = await ImagePicker.launchImageLibraryAsync({
      mediaTypes: ['images'],
      allowsEditing: true,
      quality: 0.8,
    })
    if (!picked.canceled) setSelectedAsset(picked.assets[0])
  }

  async function identifyAsset(nextAsset, silent = false) {
    if (!nextAsset) return
    setLoading(true)
    setStatus('enviando')
    setLiveError(null)
    try {
      const task = await enviarImagem(apiUrl, token, nextAsset)
      setStatus(task.status)
      const completed = await aguardarResultado(apiUrl, token, task.identificacao_id, setStatus)
      setResult(completed)
    } catch (error) {
      if (silent) {
        setLiveError(error.message)
      } else {
        Alert.alert('Falha na identificacao', error.message)
      }
    } finally {
      setLoading(false)
    }
  }

  async function identify() {
    await identifyAsset(asset, false)
  }

  const statusText = {
    enviando: 'Enviando imagem...',
    pendente: 'Aguardando na fila...',
    processando: 'Processando pela IA...',
  }[status]

  return (
    <ScrollView contentContainerStyle={styles.screen}>
      <Text style={styles.title}>Identificar produto</Text>
      <Text style={styles.subtitle}>Use a camera ao vivo, tire uma foto ou escolha uma imagem salva.</Text>

      <View style={styles.modeTabs}>
        <Pressable style={[styles.modeTab, mode === 'live' && styles.modeTabActive]} onPress={() => changeMode('live')} disabled={loading}>
          <Text style={[styles.modeTabText, mode === 'live' && styles.modeTabTextActive]}>Camera ao vivo</Text>
        </Pressable>
        <Pressable style={[styles.modeTab, mode === 'photo' && styles.modeTabActive]} onPress={() => changeMode('photo')} disabled={loading}>
          <Text style={[styles.modeTabText, mode === 'photo' && styles.modeTabTextActive]}>Tirar foto</Text>
        </Pressable>
        <Pressable style={[styles.modeTab, mode === 'gallery' && styles.modeTabActive]} onPress={() => changeMode('gallery')} disabled={loading}>
          <Text style={[styles.modeTabText, mode === 'gallery' && styles.modeTabTextActive]}>Galeria</Text>
        </Pressable>
      </View>

      {mode === 'live' && !asset && (
        <LiveCamera
          onFrame={frame => identifyAsset(frame, true)}
          scanning={liveScanning}
          onToggleScanning={() => setLiveScanning(!liveScanning)}
          disabled={loading}
        />
      )}

      {mode === 'photo' && !asset && (
        <View style={styles.empty}>
          <Text style={styles.emptyIcon}>+</Text>
          <Text style={styles.emptyText}>Toque para abrir a camera nativa.</Text>
          <Button title="Tirar foto" onPress={pickFromCamera} />
        </View>
      )}

      {mode === 'gallery' && !asset && (
        <View style={styles.empty}>
          <Text style={styles.emptyIcon}>+</Text>
          <Text style={styles.emptyText}>Escolha uma imagem salva no aparelho.</Text>
          <Button title="Abrir galeria" onPress={pickFromGallery} />
        </View>
      )}

      {asset && (
        <View style={styles.card}>
          <Image source={{ uri: asset.uri }} style={styles.preview} />
          <Button title={loading ? statusText || 'Aguarde...' : 'Identificar'} onPress={identify} disabled={loading} />
          <Button title="Escolher outra imagem" secondary onPress={() => setAsset(null)} disabled={loading} />
        </View>
      )}

      {statusText && loading && <Text style={styles.queueStatus}>{statusText}</Text>}
      {liveError && mode === 'live' && <Text style={styles.errorText}>{liveError}</Text>}

      {result && (
        <View style={[styles.card, styles.resultCard]}>
          <Text style={styles.resultLabel}>Produto identificado</Text>
          <Text style={styles.resultName}>{result.produto_nome}</Text>
          <Text style={styles.resultCode}>PLU {result.produto_codigo}</Text>
          <Text style={styles.confidence}>Confianca: {Math.round((result.confianca || 0) * 100)}%</Text>
          {result.revisar_manualmente && (
            <Text style={styles.warning}>Baixa confianca. Faca uma revisao manual.</Text>
          )}
        </View>
      )}
    </ScrollView>
  )
}

function HistoryScreen({ apiUrl, token }) {
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)

  async function load() {
    setLoading(true)
    try {
      setItems(await buscarHistorico(apiUrl, token))
    } catch (error) {
      Alert.alert('Erro no historico', error.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [])

  return (
    <View style={styles.listScreen}>
      <View style={styles.listHeader}>
        <View>
          <Text style={styles.title}>Historico</Text>
          <Text style={styles.subtitle}>Ultimas identificacoes</Text>
        </View>
        <Pressable onPress={load}><Text style={styles.link}>Atualizar</Text></Pressable>
      </View>
      {loading && <ActivityIndicator color="#166534" size="large" />}
      <FlatList
        data={items}
        keyExtractor={item => String(item.id)}
        contentContainerStyle={items.length ? styles.list : styles.emptyList}
        ListEmptyComponent={!loading ? <Text style={styles.emptyText}>Nenhuma identificacao registrada.</Text> : null}
        renderItem={({ item }) => (
          <View style={styles.historyItem}>
            <View style={styles.historyTop}>
              <Text style={styles.historyName}>{item.produto_nome || 'Aguardando resultado'}</Text>
              <Text style={[styles.status, styles[`status_${item.status}`]]}>{item.status}</Text>
            </View>
            <Text style={styles.historyMeta}>
              {item.produto_codigo ? `PLU ${item.produto_codigo}` : `Registro #${item.id}`}
              {item.confianca != null ? `  -  ${Math.round(item.confianca * 100)}%` : ''}
            </Text>
            <Text style={styles.historyDate}>{new Date(item.created_at).toLocaleString('pt-BR')}</Text>
          </View>
        )}
      />
    </View>
  )
}

export default function App() {
  const [ready, setReady] = useState(false)
  const [token, setToken] = useState(null)
  const [user, setUser] = useState(null)
  const [apiUrl, setApiUrl] = useState(DEFAULT_API)
  const [tab, setTab] = useState('identify')

  useEffect(() => {
    async function restore() {
      const savedApi = await SecureStore.getItemAsync(API_KEY)
      const savedToken = await SecureStore.getItemAsync(TOKEN_KEY)
      if (savedApi) setApiUrl(savedApi)
      if (savedToken && savedApi) {
        try {
          setUser(await buscarPerfil(savedApi, savedToken))
          setToken(savedToken)
        } catch {
          await SecureStore.deleteItemAsync(TOKEN_KEY)
        }
      }
      setReady(true)
    }
    restore()
  }, [])

  async function onAuthenticated(nextToken) {
    setToken(nextToken)
    setUser(await buscarPerfil(apiUrl, nextToken))
  }

  async function logout() {
    await SecureStore.deleteItemAsync(TOKEN_KEY)
    setToken(null)
    setUser(null)
  }

  if (!ready) return <View style={styles.center}><ActivityIndicator color="#166534" size="large" /></View>

  return (
    <SafeAreaView style={styles.app}>
      <StatusBar style="dark" />
      {!token ? (
        <AuthScreen apiUrl={apiUrl} setApiUrl={setApiUrl} onAuthenticated={onAuthenticated} />
      ) : (
        <>
          <View style={styles.header}>
            <View>
              <Text style={styles.headerBrand}>HortiVision</Text>
              <Text style={styles.headerUser}>{user?.nome || 'Funcionario'}</Text>
            </View>
            <Pressable onPress={logout}><Text style={styles.link}>Sair</Text></Pressable>
          </View>
          <View style={styles.content}>
            {tab === 'identify'
              ? <IdentifyScreen apiUrl={apiUrl} token={token} />
              : <HistoryScreen apiUrl={apiUrl} token={token} />}
          </View>
          <View style={styles.nav}>
            <Pressable style={[styles.navItem, tab === 'identify' && styles.navActive]} onPress={() => setTab('identify')}>
              <Text style={[styles.navText, tab === 'identify' && styles.navTextActive]}>Identificar</Text>
            </Pressable>
            <Pressable style={[styles.navItem, tab === 'history' && styles.navActive]} onPress={() => setTab('history')}>
              <Text style={[styles.navText, tab === 'history' && styles.navTextActive]}>Historico</Text>
            </Pressable>
          </View>
        </>
      )}
    </SafeAreaView>
  )
}

const styles = StyleSheet.create({
  app: { flex: 1, backgroundColor: '#f5f7f5' },
  center: { flex: 1, alignItems: 'center', justifyContent: 'center', backgroundColor: '#f5f7f5' },
  authContent: { flexGrow: 1, justifyContent: 'center', padding: 24 },
  brandMark: { alignSelf: 'center', width: 68, height: 68, borderRadius: 20, backgroundColor: '#166534', alignItems: 'center', justifyContent: 'center' },
  brandMarkText: { color: '#fff', fontSize: 25, fontWeight: '800' },
  brand: { marginTop: 14, textAlign: 'center', fontSize: 30, fontWeight: '800', color: '#14532d' },
  title: { fontSize: 25, fontWeight: '800', color: '#163020' },
  subtitle: { marginTop: 4, marginBottom: 20, color: '#647067', fontSize: 15 },
  card: { backgroundColor: '#fff', borderRadius: 18, padding: 18, gap: 12, shadowColor: '#000', shadowOpacity: 0.06, shadowRadius: 12, elevation: 2 },
  cardTitle: { fontSize: 21, fontWeight: '700', color: '#163020' },
  settingsBox: { gap: 8, marginBottom: 4 },
  label: { color: '#34483a', fontWeight: '600', marginTop: 4 },
  input: { borderWidth: 1, borderColor: '#ccd5ce', backgroundColor: '#fff', borderRadius: 11, paddingHorizontal: 14, paddingVertical: 12, fontSize: 16 },
  button: { minHeight: 48, borderRadius: 12, backgroundColor: '#166534', alignItems: 'center', justifyContent: 'center', paddingHorizontal: 14 },
  buttonSecondary: { backgroundColor: '#edf5ef', borderWidth: 1, borderColor: '#b8cfbe' },
  disabled: { opacity: 0.55 },
  pressed: { opacity: 0.82 },
  buttonText: { color: '#fff', fontWeight: '700', fontSize: 16 },
  buttonSecondaryText: { color: '#14532d' },
  link: { color: '#166534', fontWeight: '700', textAlign: 'center', paddingVertical: 10 },
  settingsLink: { color: '#647067', fontWeight: '600', textAlign: 'center', paddingTop: 2 },
  header: { minHeight: 66, paddingHorizontal: 20, borderBottomWidth: 1, borderBottomColor: '#dfe6e0', backgroundColor: '#fff', flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' },
  headerBrand: { color: '#14532d', fontWeight: '800', fontSize: 21 },
  headerUser: { color: '#647067', marginTop: 2 },
  content: { flex: 1 },
  screen: { padding: 20, paddingBottom: 36 },
  modeTabs: { flexDirection: 'row', gap: 8, marginBottom: 16 },
  modeTab: { flex: 1, minHeight: 46, borderRadius: 12, borderWidth: 1, borderColor: '#b8cfbe', backgroundColor: '#edf5ef', alignItems: 'center', justifyContent: 'center', paddingHorizontal: 6 },
  modeTabActive: { backgroundColor: '#166534', borderColor: '#166534' },
  modeTabText: { color: '#14532d', fontWeight: '800', textAlign: 'center', fontSize: 12 },
  modeTabTextActive: { color: '#fff' },
  empty: { minHeight: 260, borderWidth: 2, borderStyle: 'dashed', borderColor: '#b8cfbe', borderRadius: 18, alignItems: 'center', justifyContent: 'center', backgroundColor: '#fbfdfb', gap: 14, padding: 18 },
  emptyIcon: { fontSize: 44, color: '#166534' },
  emptyText: { color: '#647067', textAlign: 'center' },
  cameraBox: { minHeight: 360, borderRadius: 18, alignItems: 'center', justifyContent: 'center', backgroundColor: '#edf5ef', gap: 14, padding: 18 },
  liveCard: { backgroundColor: '#fff', borderRadius: 18, padding: 12, gap: 12, elevation: 2 },
  liveCamera: { width: '100%', height: 430, borderRadius: 14, overflow: 'hidden' },
  liveHint: { color: '#647067', textAlign: 'center', fontSize: 13 },
  preview: { width: '100%', height: 300, borderRadius: 12, resizeMode: 'cover' },
  queueStatus: { textAlign: 'center', color: '#166534', fontWeight: '600', marginTop: 14 },
  errorText: { color: '#991b1b', backgroundColor: '#fee2e2', padding: 10, borderRadius: 10, marginTop: 12, textAlign: 'center' },
  resultCard: { marginTop: 18, borderLeftWidth: 5, borderLeftColor: '#22c55e' },
  resultLabel: { color: '#647067' },
  resultName: { color: '#14532d', fontSize: 25, fontWeight: '800' },
  resultCode: { fontSize: 17, fontWeight: '700', color: '#34483a' },
  confidence: { color: '#34483a' },
  warning: { color: '#92400e', backgroundColor: '#fef3c7', padding: 10, borderRadius: 8 },
  listScreen: { flex: 1, padding: 20 },
  listHeader: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' },
  list: { paddingBottom: 30 },
  emptyList: { flexGrow: 1, alignItems: 'center', justifyContent: 'center' },
  historyItem: { backgroundColor: '#fff', borderRadius: 14, padding: 16, marginBottom: 10, elevation: 1 },
  historyTop: { flexDirection: 'row', gap: 10, alignItems: 'center', justifyContent: 'space-between' },
  historyName: { flex: 1, color: '#163020', fontSize: 16, fontWeight: '700' },
  historyMeta: { marginTop: 7, color: '#46604d' },
  historyDate: { marginTop: 6, color: '#849088', fontSize: 12 },
  status: { overflow: 'hidden', borderRadius: 10, paddingHorizontal: 9, paddingVertical: 4, fontSize: 12, fontWeight: '700', textTransform: 'capitalize' },
  status_pendente: { color: '#854d0e', backgroundColor: '#fef9c3' },
  status_processando: { color: '#1e40af', backgroundColor: '#dbeafe' },
  status_concluido: { color: '#166534', backgroundColor: '#dcfce7' },
  status_erro: { color: '#991b1b', backgroundColor: '#fee2e2' },
  nav: { height: 68, flexDirection: 'row', backgroundColor: '#fff', borderTopWidth: 1, borderTopColor: '#dfe6e0' },
  navItem: { flex: 1, alignItems: 'center', justifyContent: 'center', borderTopWidth: 3, borderTopColor: 'transparent' },
  navActive: { borderTopColor: '#166534', backgroundColor: '#f2f8f3' },
  navText: { color: '#647067', fontWeight: '600' },
  navTextActive: { color: '#14532d', fontWeight: '800' },
})
