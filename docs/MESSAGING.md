# Mensageria

O HortiVision usa RabbitMQ e o protocolo AMQP 0-9-1 para processar
identificações de forma assíncrona.

## Fluxo

```mermaid
sequenceDiagram
    participant U as Web/Mobile
    participant A as FastAPI
    participant Q as RabbitMQ
    participant W as Worker
    participant I as Serviço de IA
    participant D as PostgreSQL

    U->>A: POST /api/v1/identificar
    A->>D: Cria identificação pendente
    A->>Q: Publica tarefa persistente
    A-->>U: 202 + identificacao_id
    Q->>W: Entrega mensagem
    W->>D: Status processando
    W->>I: Classifica imagem
    I-->>W: Produto, PLU e confiança
    W->>D: Status concluído + resultado
    W->>Q: ACK manual
    U->>A: GET /api/v1/identificar/{id}
    A-->>U: Status ou resultado
```

## Topologia

| Recurso | Nome | Finalidade |
|---|---|---|
| Exchange principal | `hortivision.identificacoes` | Recebe tarefas novas |
| Fila principal | `identificacoes.processar` | Entrega tarefas aos workers |
| Exchange de retry | `hortivision.identificacoes.retry` | Recebe falhas temporárias |
| Fila de retry | `identificacoes.retry` | Aguarda 5 segundos antes de reenviar |
| Dead-letter exchange | `hortivision.identificacoes.dlx` | Recebe falhas definitivas |
| Dead-letter queue | `identificacoes.dlq` | Preserva mensagens após 3 retries |

As filas, exchanges e mensagens são duráveis. O worker usa `prefetch_count=1`
e confirmação manual (`ack`). Uma mensagem só é confirmada depois de concluir o
processamento ou ser republicada com segurança para retry/DLQ.

## Execução e monitoramento

```powershell
docker compose up --build
```

- Aplicação: http://localhost:5173
- RabbitMQ Management: http://localhost:15672
- Usuário: `hortivision`
- Senha: `hortivision`

No painel, observe as filas em **Queues and Streams**. Para demonstrar a DLQ,
interrompa o serviço de IA ou deixe o modelo indisponível e envie uma imagem.

## Escalabilidade

É possível iniciar mais consumidores sem alterar a API:

```powershell
docker compose up --scale worker=3
```

RabbitMQ distribui as mensagens entre os workers ativos.
