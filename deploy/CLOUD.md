# Migração para Nuvem

## Mapeamento

| Local | AWS | Azure | GCP |
|---|---|---|---|
| Web Nginx | ECS/App Runner | Container Apps | Cloud Run |
| FastAPI (2 réplicas) | ECS/App Runner | Container Apps | Cloud Run |
| Worker | ECS Service | Container Apps Job | Cloud Run Worker |
| PostgreSQL | RDS Multi-AZ | Azure Database | Cloud SQL HA |
| RabbitMQ | Amazon MQ | CloudAMQP | CloudAMQP |
| MinIO | S3 | Blob Storage com gateway S3 | Cloud Storage |

## Ordem de migração

1. Criar PostgreSQL gerenciado com backup e alta disponibilidade.
2. Criar bucket privado e aplicar política de retenção.
3. Criar RabbitMQ gerenciado com TLS.
4. Publicar imagens Docker da API, worker, IA e web.
5. Configurar as variáveis de `deploy/.env.cloud.example`.
6. Subir duas réplicas da API e pelo menos dois workers.
7. Configurar domínio HTTPS, health check e autoscaling.
8. Executar `alembic upgrade head`.

## Alta disponibilidade

- A API é stateless: JWT, PostgreSQL, RabbitMQ e S3 ficam externos.
- Duas ou mais réplicas podem receber requisições pelo balanceador.
- Workers podem ser escalados independentemente.
- Mensagens persistentes sobrevivem à reinicialização dos consumidores.
- PostgreSQL deve usar Multi-AZ e backup automático.
- Object storage deve usar versionamento e lifecycle.

## Segurança e custo

- Nunca versionar segredos; usar Secrets Manager/Key Vault/Secret Manager.
- Bucket privado; imagens são servidas pela API.
- TLS obrigatório para HTTP, AMQP e PostgreSQL.
- Começar com instâncias pequenas e autoscaling baseado em CPU/tamanho da fila.
