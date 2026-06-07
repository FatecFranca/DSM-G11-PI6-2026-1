# Roteiro de Apresentação

1. Abrir `http://localhost:5173` e instalar a PWA.
2. Mostrar o app nativo com `cd mobile && npm start` e Expo Go no celular.
3. Mostrar o desktop com `cd desktop && npm start`.
4. Enviar uma imagem e acompanhar `pendente -> processando -> concluido/erro`.
5. Abrir RabbitMQ em `http://localhost:15672` e mostrar filas, retry e DLQ.
6. Abrir MinIO em `http://localhost:9001` e mostrar o bucket de imagens.
7. Abrir **Dados** e explicar frequência, confiança, série temporal e K-Means.
8. Mostrar duas réplicas com:

```powershell
docker compose ps backend
```

9. Parar uma réplica e demonstrar que a aplicação continua respondendo.
10. Mostrar testes e CI:

```powershell
cd backend
pytest -q
cd ../web
npm run lint
npm run build
cd ../mobile
npm run check
npm run export:android
```

11. Apresentar `deploy/CLOUD.md` como plano de migração para serviços gerenciados.
