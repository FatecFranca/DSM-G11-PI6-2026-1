# Plano de Apresentação — HortiVision

## Estratégia anti-fiasco

O modelo atual (CNN do zero, Fruits-360) **não generaliza bem para fotos reais**.
Para a apresentação, use **as três camadas de defesa** abaixo.

---

## Camada 1 — Demo controlada (NUNCA dependa de foto ao vivo no Q&A)

1. **Pré-teste TODAS as imagens que você vai usar**, antes da apresentação:
   ```bash
   # estrutura: demo_images/<familia_esperada>/<fotos>
   mkdir -p demo_images/{banana,maca,laranja,uva,morango,tomate,manga}
   # cole 3-5 fotos em cada pasta

   cd ai-service
   python smoke_test.py ../demo_images --threshold 0.85
   ```
2. **Use só as imagens marcadas ✅** no relatório (`smoke_report.json`).
3. Tenha-as **salvas no celular/laptop** com nomes claros (`banana_ok.jpg`).

### Dicas para foto que o modelo gosta
- Fundo claro (papel branco, mesa branca).
- 1 fruta única, centralizada, sem mão na foto.
- Iluminação difusa, sem sombra dura.
- Ângulo "de cima" ou levemente inclinado.
- Evite: cachos, várias frutas, mão segurando, fundo bagunçado.

---

## Camada 2 — UI com threshold + alternativas

Já implementado:
- `CONFIDENCE_THRESHOLD=0.85` no `ai-service/.env.example`.
- Se o modelo não passar do threshold → retorna **"Não identificado"** + top-3.
- Backend já marca `revisar_manualmente` para confiança baixa.

**No discurso:** se a IA errar, mostre as **top-3** e diga
> "O sistema é desenhado para apresentar alternativas ao operador quando
> a confiança é baixa, evitando cobranças incorretas no caixa."

Isso transforma erro em **feature de UX**.

---

## Camada 3 — Modelo melhor (transfer learning)

Se tiver tempo antes da apresentação, retreine com **MobileNetV2 + augmentation**:

```bash
# 1) baixar Fruits-360 (~1 GB)
#    https://www.kaggle.com/datasets/moltean/fruits
#    extrair em ai-service/data/fruits-360/
ls ai-service/data/fruits-360/Training | head

# 2) treinar (CPU: ~2-4h; GPU: 20-40min)
cd ai-service
python -m app.model.train \
    --dataset-path ./data/fruits-360 \
    --image-size 100 \
    --batch-size 32 \
    --epochs 8

# 3) rebuildar e testar
docker-compose up -d --build ai-service
curl -X POST http://localhost:8001/predict -F "file=@minha_banana.jpg"
```

O novo `train.py`:
- Usa **MobileNetV2 pré-treinada em ImageNet** (já sabe "ver" o mundo real).
- Augmentation pesada (flip, rotation, zoom, brilho, contraste) — força o
  modelo a aprender invariâncias úteis em fotos de celular.
- Faz **2 fases**: classifier first (backbone congelado), depois fine-tuning
  das últimas 30 camadas (`TRAIN_FINE_TUNE_EPOCHS=5`).

Expectativa: salto de 50-90% para >95% em imagens reais.

---

## Roteiro sugerido (15-20 min)

1. **Problema** (2 min) — caixa lento, erro de cobrança, treinamento de funcionário.
2. **Arquitetura** (4 min) — diagrama: PWA web + mobile + backend FastAPI + RabbitMQ +
   worker + AI service + Postgres + MinIO. Destaque: **assíncrono e escalável**.
3. **Demo controlada** (5 min) — 3 frutas pré-testadas. Mostre histórico + analytics.
4. **Plano B intencional** (2 min) — faça uma identificação propositalmente difícil
   e mostre como o sistema **pergunta ao operador** (top-3) em vez de chutar.
5. **Modelo & dados** (3 min) — Fruits-360, transfer learning com MobileNetV2,
   augmentation. Cite acurácia no test set (93,57%) e limitações de domain shift.
6. **Próximos passos** (1 min) — coleta de dados reais em PDV piloto + fine-tuning.

---

## Comandos rápidos

```bash
# subir tudo
make up

# logs ao vivo
docker-compose logs -f ai-service worker

# health do modelo
curl http://localhost:8001/health/model

# mudar threshold sem rebuild (já editado no .env.example)
docker-compose restart ai-service

# testar imagens
python ai-service/smoke_test.py ./demo_images
```
