# Treinar a CNN — HortiVision

Identificação real usa **MobileNetV2** fine-tuned no [Fruits-360](https://www.kaggle.com/datasets/moltean/fruits) (131 classes, imagens 100×100).

## 1. Baixar o dataset

1. Crie conta no [Kaggle](https://www.kaggle.com/) e aceite as regras do dataset.
2. Baixe **Fruits-360** e extraia em:

```
ai-service/data/fruits-360/
  Training/
    Apple Braeburn/
    Strawberry/
    ...
  Test/
    ...
```

Outros layouts também funcionam (`fruits-360/Training`, etc.) — o script detecta automaticamente.

## 2. Ambiente Python (treino na sua máquina)

Recomendado treinar **fora do Docker** (mais rápido com GPU local).

```powershell
cd ai-service
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-train.txt
```

## 3. Treinar

**Treino completo** (131 classes, pode levar 1–3 h na CPU, menos com GPU):

```powershell
python -m app.model.train
```

**Teste rápido** (10 classes, 80 imagens/classe — só para validar o pipeline):

```powershell
python -m app.model.train --subset-classes 10 --max-per-class 80 --epochs 3 --fine-tune-epochs 2
```

Arquivos gerados:

| Arquivo | Descrição |
|---------|-----------|
| `app/model/weights/fruits360_cnn.keras` | Pesos da rede |
| `app/model/weights/labels.json` | Classes + códigos PLU |
| `app/model/weights/train_metrics.json` | Acurácia de validação |

## 4. Ativar na API

```powershell
copy .env.example .env
# Confirme: USE_MOCK=false
```

Na raiz do projeto:

```powershell
docker compose up --build -d
```

O `docker-compose.yml` monta a pasta `weights/` no container de IA.

## 5. Testar

- Swagger IA: http://localhost:8001/docs → `POST /predict`
- App web: http://localhost:5173/

## Opções do treino

| Parâmetro | Padrão | Descrição |
|-----------|--------|-----------|
| `--data-dir` | `data/fruits-360` | Pasta do dataset |
| `--epochs` | 15 | Épocas fase 1 |
| `--fine-tune-epochs` | 5 | Épocas fine-tuning |
| `--batch-size` | 32 | Tamanho do lote |
| `--subset-classes` | 0 | Limitar classes (0 = todas) |
| `--max-per-class` | 0 | Limitar imagens/classe |

## PLU

Códigos PLU reais são aplicados quando o nome da classe contém palavras-chave conhecidas (ex.: `Strawberry` → `3176`). Demais classes recebem código `4300+índice` até você editar `app/model/plu_map.py`.

## Problemas comuns

| Erro | Solução |
|------|---------|
| `Não encontrei a pasta Training` | Verifique o caminho em `data/` |
| `Modelo não encontrado` no Docker | Rode o treino e confira `weights/fruits360_cnn.keras` |
| Pouca memória RAM | `--batch-size 16` ou `--subset-classes 30` |
| Treino muito lento | Use GPU + drivers CUDA, ou subset para testes |
