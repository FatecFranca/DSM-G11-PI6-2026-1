# HortiVision Desktop

O desktop reutiliza a interface web e mantém o Node.js isolado por
`contextIsolation`.

```powershell
docker compose up --build
cd desktop
npm install
npm start
```

Por padrão, o aplicativo abre `http://localhost:5173`. Para apontar para uma URL
publicada:

```powershell
$env:HORTIVISION_URL="https://seu-endereco"
npm start
```
