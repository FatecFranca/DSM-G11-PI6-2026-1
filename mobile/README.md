# HortiVision Mobile

Aplicativo nativo Android/iOS feito com React Native e Expo.

## Testar no celular

1. Na raiz do projeto, inicie os serviços:

```powershell
docker compose up --build -d
```

2. Descubra o IPv4 do computador com `ipconfig`.
3. Instale **Expo Go** no celular e conecte celular e computador ao mesmo Wi-Fi.
4. Inicie o aplicativo:

```powershell
cd mobile
npm install
npm start
```

5. Leia o QR Code com o Expo Go.
6. Faça login. Se precisar trocar o endereço da API, toque em **Configurações**
   e informe `http://IP-DO-PC:8100`.

O endereço e o token são salvos no armazenamento seguro do aparelho. HTTP local
funciona para desenvolvimento com Expo Go; um APK publicado deve usar uma API
HTTPS ou configurar cleartext no projeto nativo gerado.

## Gerar APK

```powershell
npm install --global eas-cli
eas login
eas build:configure
eas build --platform android --profile preview
```
