# Roteiro de Apresentação

1. Abrir `http://localhost:5173` e instalar a PWA.
2. Mostrar o desktop com `cd desktop && npm start`.
3. Enviar uma imagem e acompanhar `pendente → processando → concluído/erro`.
4. Abrir RabbitMQ em `http://localhost:15672` e mostrar filas, retry e DLQ.
5. Abrir MinIO em `http://localhost:9001` e mostrar o bucket de imagens.
6. Abrir **Dados** e explicar frequência, confiança, série temporal e K-Means.
7. Mostrar duas réplicas com:

```powershell
docker compose ps backend
```

8. Parar uma réplica e demonstrar que a aplicação continua respondendo.
9. Mostrar testes e CI:

```powershell
cd backend
pytest -q
cd ../web
npm run lint
npm run build
```

10. Apresentar `deploy/CLOUD.md` como plano de migração para serviços gerenciados.
