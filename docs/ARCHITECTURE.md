# Arquitetura — HortiVision

```mermaid
flowchart LR
  subgraph clients [Clientes]
    PWA["Web/PWA responsiva"]
    Desktop["Desktop Electron"]
    Camera["Câmera ou galeria"]
  end

  Proxy["Nginx / balanceador"]

  subgraph api [Back-end]
    API1["FastAPI réplica 1"]
    API2["FastAPI réplica 2"]
    Analytics["Mineração e indicadores"]
  end

  MQ[("RabbitMQ")]
  Worker["Worker assíncrono"]
  AI["Serviço de IA"]
  DB[("PostgreSQL")]
  Storage[("MinIO / S3")]

  Camera --> PWA
  PWA --> Proxy
  Desktop --> Proxy
  Proxy --> API1
  Proxy --> API2
  API1 --> MQ
  API2 --> MQ
  API1 --> DB
  API2 --> DB
  API1 --> Storage
  API2 --> Storage
  DB --> Analytics
  MQ --> Worker
  Worker --> Storage
  Worker --> AI
  Worker --> DB
```

## Fluxo de identificação

1. Funcionário autentica-se (`POST /auth/login`).
2. Envia imagem por arquivo, câmera ao vivo ou captura (`POST /identificar`).
3. Backend persiste a imagem, registra status `pendente` e publica no RabbitMQ.
4. A API responde `202` e o identificador da tarefa.
5. O worker consome a mensagem, muda o status para `processando` e chama a IA.
6. IA executa inferência com `fruits360_cnn.keras` + `labels.json`.
7. Worker grava o resultado e confirma a mensagem com `ack`.
8. Em falhas temporárias, a tarefa passa pela fila de retry; após o limite, vai à DLQ.
9. O cliente consulta `GET /identificar/{id}` ou acompanha pelo Histórico.

## Disponibilidade e observabilidade

- O Docker Compose inicia duas réplicas da API.
- O Nginx resolve dinamicamente o serviço `backend` e distribui as requisições.
- `GET /health` verifica banco, mensageria e IA e informa a instância atendente.
- Cada requisição produz log JSON com método, rota, status, duração e request ID.
- Imagens ficam no MinIO local usando a mesma API compatível com AWS S3.

## Treino (offline)

O treino roda na máquina de desenvolvimento (`python -m app.model.train`), não no container de inferência em produção leve.

Ver `ai-service/TRAINING.md`.
