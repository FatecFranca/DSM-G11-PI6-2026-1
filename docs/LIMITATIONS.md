# Limitações conhecidas

## Modelo de IA

- É necessário **treinar** o modelo com o dataset Fruits-360 antes da inferência real.
- As 131 classes do Fruits-360 **não cobrem** todos os produtos de um supermercado real.
- Códigos PLU são reais apenas quando mapeados em `plu_overrides.csv` / `plu_map.py`; demais usam faixa sintética `4300+`.
- Acurácia depende de iluminação, ângulo e fundo da foto.

## Câmera ao vivo (web)

- Requer permissão do navegador; em celular, **HTTPS** (ou `localhost`) para `getUserMedia`.
- Identificação “ao vivo” envia um frame a cada ~2,5 s — não é inferência em cada frame (limitação de rede e CPU).
- Para latência mínima em escala, seria necessário modelo no dispositivo (ex.: TensorFlow.js).

## Infraestrutura

- Armazenamento de imagens é **local** (`uploads/`); produção deve usar S3 ou equivalente.
- `schema.sql` inicializa o Postgres no Docker; migrações futuras via Alembic (`backend/alembic/`).
- Serviço de IA sem modelo retorna `503` / health `waiting_for_model`.

## Segurança

- Altere `JWT_SECRET` em produção.
- Configure `CORS_ORIGINS` apenas para domínios confiáveis.
