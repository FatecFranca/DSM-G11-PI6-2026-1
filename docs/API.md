# HortiVision — Referência da API

URL base: `http://localhost:8000/api/v1`

Documentação interativa (Swagger): `http://localhost:8000/docs`

---

## Autenticação

### POST /auth/registro

Cria uma nova conta de funcionário.

**Corpo (JSON)**

| Campo | Tipo   | Obrigatório |
|-------|--------|-------------|
| nome  | string | Sim         |
| email | string | Sim         |
| senha | string | Sim         |

**Resposta 201**
```json
{ "id": 1, "nome": "João", "email": "joao@empresa.com" }
```

---

### POST /auth/login

Autentica e retorna o token JWT.

**Corpo (JSON)**

| Campo | Tipo   |
|-------|--------|
| email | string |
| senha | string |

**Resposta 200**
```json
{ "access_token": "<jwt>", "token_type": "bearer" }
```

**Erros**

| Código | Significado              |
|--------|--------------------------|
| 401    | E-mail ou senha incorretos |

---

### GET /auth/me

Retorna dados do usuário autenticado.

**Header:** `Authorization: Bearer <token>`

**Resposta 200**
```json
{ "id": 1, "nome": "João", "email": "joao@empresa.com" }
```

---

## Identificação

> Todos os endpoints abaixo exigem `Authorization: Bearer <token>`

### POST /identificar

Envia uma imagem, cria a identificação e publica uma tarefa persistente no RabbitMQ.

**Requisição:** `multipart/form-data`

| Campo | Tipo    | Descrição                             |
|-------|---------|---------------------------------------|
| file  | arquivo | Imagem JPEG, PNG ou WebP (máx. 10 MB) |

**Resposta 202**
```json
{
  "identificacao_id": 42,
  "status": "pendente",
  "created_at": "2026-06-06T10:30:00",
  "processed_at": null,
  "produto_codigo": null,
  "produto_nome": null,
  "confianca": null,
  "revisar_manualmente": false,
  "erro": null
}
```

**Erros**

| Código | Significado                   |
|--------|-------------------------------|
| 401    | Token ausente ou inválido     |
| 413    | Imagem maior que 10 MB        |
| 415    | Formato não suportado         |
| 503    | RabbitMQ indisponível         |

---

### GET /identificar/{id}

Consulta uma identificação do usuário autenticado. Enquanto o worker executa a
tarefa, o status será `pendente` ou `processando`. Quando finalizada, a resposta
contém produto, PLU e confiança. Após as retentativas falharem, o status será
`erro` e o campo `erro` conterá a causa.

---

### GET /status/mensageria

Retorna a disponibilidade do RabbitMQ.

```json
{ "disponivel": true, "status": "ok" }
```

---

### GET /historico

Retorna o histórico de identificações do usuário autenticado.

**Parâmetros de consulta**

| Parâmetro | Padrão | Descrição                              |
|-----------|--------|----------------------------------------|
| limit     | 20     | Número de registros (máx. 100)         |

**Resposta 200**
```json
[
  {
    "id": 42,
    "status": "concluido",
    "imagem_url": "banana.jpg",
    "created_at": "2026-03-27T12:00:00",
    "produto_nome": "Banana",
    "produto_codigo": "4011",
    "confianca": 0.9871
  }
]
```

---

## Serviço de IA (interno)

URL base: `http://localhost:8001` — não exposto ao cliente.

### POST /predict

Recebe a imagem e retorna a classificação.

```json
{ "product_name": "Banana", "product_code": "4011", "confidence": 0.9871 }
```
