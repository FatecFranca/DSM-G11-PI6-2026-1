# Arquitetura — HortiVision

```mermaid
flowchart LR
  subgraph client [Cliente]
    Web[Web React + Vite]
    Cam[Camera getUserMedia]
  end

  subgraph api [Backend FastAPI]
    Auth[JWT / Auth]
    Ident[Identificar + Histórico]
    Store[Storage uploads/]
  end

  subgraph ai [AI Service]
    CNN[MobileNetV2 CNN]
    W[(weights/)]
  end

  DB[(PostgreSQL)]

  Cam --> Web
  Web -->|REST /api/v1| Auth
  Web --> Ident
  Ident --> Store
  Ident -->|HTTP /predict| CNN
  CNN --> W
  Auth --> DB
  Ident --> DB
```

## Fluxo de identificação

1. Funcionário autentica-se (`POST /auth/login`).
2. Envia imagem por arquivo, câmera ao vivo ou captura (`POST /identificar`).
3. Backend persiste imagem em `uploads/`, registra identificação e chama o serviço de IA.
4. IA executa inferência com `fruits360_cnn.keras` + `labels.json`.
5. Backend grava produto, resultado e devolve PLU + confiança.
6. Histórico consulta identificações do usuário (`GET /historico`).

## Treino (offline)

O treino roda na máquina de desenvolvimento (`python -m app.model.train`), não no container de inferência em produção leve.

Ver `ai-service/TRAINING.md`.
