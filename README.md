# HortiVision

Sistema multiplataforma de identificação de frutas e hortaliças por imagem, utilizando uma CNN treinada no [dataset Fruits-360](https://www.kaggle.com/datasets/moltean/fruits).

> **PI 6º Semestre — Desenvolvimento de Software Multiplataforma | FATEC Franca 2026**

---

## Sumário

- [Escopo](#escopo)
- [Requisitos Funcionais](#requisitos-funcionais)
- [Requisitos Não Funcionais](#requisitos-não-funcionais)
- [Arquitetura do Sistema](#arquitetura-do-sistema)
- [Modelagem do Banco de Dados](#modelagem-do-banco-de-dados)
- [Computação em Nuvem](#computação-em-nuvem)
- [Mineração de Dados](#mineração-de-dados)
- [Cronograma de Sprints](#cronograma-de-sprints)
- [Como Executar](#como-executar)
- [Estrutura do Projeto](#estrutura-do-projeto)
- [Documentação da API](#documentação-da-api)

---

## Escopo

O HortiVision resolve o problema de identificação manual de frutas e hortaliças em caixas de supermercado e varejistas, onde funcionários precisam memorizar centenas de códigos PLU. O sistema permite que o funcionário fotografe o produto com o celular, tablet ou computador e receba instantaneamente o nome e o código PLU correto para registrar a venda.

**Plataformas:** Web · Mobile · Desktop
**Usuário principal:** Funcionário de supermercado / varejista
**IA:** Rede Neural Convolucional (CNN) treinada no dataset Fruits-360 (131 classes)

---

## Requisitos Funcionais

| ID   | Requisito |
|------|-----------|
| RF01 | O sistema deve permitir que o funcionário crie uma conta com nome, e-mail e senha. |
| RF02 | O sistema deve autenticar o funcionário via e-mail e senha, retornando um token JWT. |
| RF03 | O funcionário autenticado deve conseguir enviar uma foto de fruta ou hortaliça para identificação. |
| RF04 | O sistema deve processar a imagem e retornar o nome do produto, o código PLU e o percentual de confiança. |
| RF05 | O sistema deve registrar cada identificação no banco de dados associada ao usuário que a realizou. |
| RF06 | O funcionário deve conseguir consultar o histórico das suas próprias identificações. |
| RF07 | O sistema deve exibir o status de cada identificação (pendente, processando, concluído, erro). |
| RF08 | O sistema deve suportar imagens nos formatos JPEG, PNG e WebP com tamanho máximo de 10 MB. |

---

## Requisitos Não Funcionais

| ID    | Categoria       | Requisito |
|-------|-----------------|-----------|
| RNF01 | Desempenho      | A resposta da identificação deve ser entregue em até 5 segundos em condições normais de rede. |
| RNF02 | Segurança       | As senhas dos usuários devem ser armazenadas com hash bcrypt. |
| RNF03 | Segurança       | Todos os endpoints de identificação e histórico devem exigir token JWT válido. |
| RNF04 | Disponibilidade | O banco de dados não deve ser exposto diretamente ao cliente; apenas o back-end o acessa. |
| RNF05 | Portabilidade   | O sistema deve funcionar em Web, Mobile (Android/iOS) e Desktop (Windows/macOS/Linux). |
| RNF06 | Manutenibilidade| Os serviços devem ser conteinerizados com Docker e orquestrados via Docker Compose. |
| RNF07 | Escalabilidade  | A arquitetura de microsserviços deve permitir escalar o serviço de IA independentemente. |
| RNF08 | Usabilidade     | O fluxo de identificação deve ser concluído em no máximo 3 interações do usuário. |

---

## Arquitetura do Sistema

```mermaid
flowchart TD
    subgraph Clientes
        WEB[🌐 Web\nReact + Vite]
        MOB[📱 Mobile\nReact Native]
        DSK[🖥️ Desktop\nElectron]
    end

    subgraph Backend["Backend (FastAPI :8000)"]
        AUTH["/auth\nRegistro / Login / JWT"]
        API["/identificar\n/historico"]
    end

    subgraph IA["Serviço de IA (FastAPI :8001)"]
        CNN[CNN Fruits-360\nTensorFlow]
    end

    DB[(PostgreSQL\n:5432)]

    WEB -->|HTTPS + JWT| AUTH
    WEB -->|HTTPS + JWT| API
    MOB -->|HTTPS + JWT| AUTH
    MOB -->|HTTPS + JWT| API
    DSK -->|HTTPS + JWT| AUTH
    DSK -->|HTTPS + JWT| API

    API -->|imagem| CNN
    CNN -->|produto + confiança| API
    AUTH --> DB
    API --> DB
```

### Fluxo de Identificação

```mermaid
sequenceDiagram
    actor F as Funcionário
    participant C as Cliente (Web/Mobile/Desktop)
    participant B as Backend API
    participant IA as Serviço de IA
    participant DB as PostgreSQL

    F->>C: Login (e-mail + senha)
    C->>B: POST /auth/login
    B->>DB: Valida credenciais
    B-->>C: JWT token

    F->>C: Envia foto do produto
    C->>B: POST /identificar (imagem + JWT)
    B->>DB: Cria identificacao (status=processando)
    B->>IA: POST /predict (imagem)
    IA-->>B: { produto, código, confiança }
    B->>DB: Salva resultado_ia + produto
    B->>DB: Atualiza status=concluido
    B-->>C: { código PLU, nome, confiança }
    C-->>F: Exibe resultado
```

---

## Modelagem do Banco de Dados

### Diagrama Entidade-Relacionamento

```mermaid
erDiagram
    USUARIOS {
        int id PK
        varchar nome
        varchar email
        varchar senha_hash
        timestamp created_at
    }

    IDENTIFICACOES {
        int id PK
        text imagem_url
        varchar status
        int usuario_id FK
        timestamp created_at
        timestamp processed_at
    }

    RESULTADOS_IA {
        int id PK
        int identificacao_id FK
        int produto_id FK
        numeric confianca
        varchar modelo_versao
        timestamp created_at
    }

    PRODUTOS {
        int id PK
        varchar codigo
        varchar nome
        varchar categoria
        boolean ativo
        timestamp created_at
    }

    USUARIOS ||--o{ IDENTIFICACOES : "realiza"
    IDENTIFICACOES ||--o| RESULTADOS_IA : "gera"
    RESULTADOS_IA }o--|| PRODUTOS : "identifica"
```

### Status da Identificação

```mermaid
stateDiagram-v2
    [*] --> pendente : criada
    pendente --> processando : imagem enviada à IA
    processando --> concluido : IA retornou resultado
    processando --> erro : falha no serviço de IA
    concluido --> [*]
    erro --> [*]
```

---

## Computação em Nuvem

> Disciplina Satélite — Computação em Nuvem II

### Serviços planejados

| Serviço | Provedor | Justificativa |
|---------|----------|---------------|
| Instância de aplicação (Backend + IA) | AWS EC2 / Railway | Hospedagem dos containers Docker com escala manual |
| Banco de dados gerenciado | AWS RDS PostgreSQL | Alta disponibilidade, backups automáticos, sem necessidade de gerenciar servidor |
| Armazenamento de imagens | AWS S3 | Armazenar as imagens enviadas pelos funcionários com URL pública ou privada |
| Deploy automatizado | GitHub Actions + Railway | CI/CD: a cada push na branch main, o sistema é atualizado automaticamente |

### Justificativa da Arquitetura em Nuvem

A separação entre Back-End e Serviço de IA permite escalar apenas o componente de inferência da CNN em períodos de alta demanda, sem replicar o serviço de autenticação e persistência. O banco de dados gerenciado (RDS) elimina a necessidade de configurar backups e atualizações manualmente.

---

## Mineração de Dados

> Disciplina Satélite — Mineração de Dados

### Base de dados

O sistema gera naturalmente uma base de dados de identificações com os seguintes atributos:

| Atributo | Descrição |
|----------|-----------|
| `produto_nome` | Produto identificado pela IA |
| `produto_codigo` | Código PLU do produto |
| `confianca` | Grau de certeza da CNN (0 a 1) |
| `usuario_id` | Funcionário que realizou a identificação |
| `created_at` | Data e hora da identificação |
| `status` | Resultado do processamento |

### Técnicas planejadas

| Técnica | Objetivo |
|---------|----------|
| **Análise de frequência** | Identificar os produtos mais escaneados por período |
| **Análise de confiança** | Detectar produtos com baixa acurácia recorrente (candidatos a retreino do modelo) |
| **Clusterização (K-Means)** | Agrupar padrões de uso por turno/funcionário |
| **Série temporal** | Analisar variação de volume de identificações ao longo do tempo |

---

## Cronograma de Sprints

| Sprint | Data | Status | Entregas |
|--------|------|--------|----------|
| 1ª Sprint | 27/03/2026 | ✅ Concluída | Escopo, requisitos, modelagem do BD, estrutura do back-end, protótipo web, planejamento de nuvem e mineração |
| 2ª Sprint | — | 🔄 Em andamento | Mobile, Desktop, integração com modelo CNN real |
| 3ª Sprint | — | ⏳ Planejada | Deploy em nuvem, CI/CD, análise de dados |
| 4ª Sprint | — | ⏳ Planejada | Ajustes finais, vídeo de demonstração, entrega |

---

## Como Executar

### Com Docker (recomendado)

```bash
cp backend/.env.example backend/.env
cp ai-service/.env.example ai-service/.env

docker compose up --build
```

Serviços disponíveis:
- Backend API + Swagger: http://localhost:8000/docs
- Serviço de IA: http://localhost:8001/docs

### Sem Docker

**Backend**
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

**Serviço de IA**
```bash
cd ai-service
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

**Web**
```bash
cd web
npm install && npm run dev
```

### Ativar modelo real (CNN)

1. Baixe o Fruits-360 do Kaggle
2. Treine a CNN (`ai-service/app/model/classifier.py`)
3. Salve os pesos em `ai-service/app/model/weights/fruits360_cnn.h5`
4. Defina `USE_MOCK=false` em `ai-service/.env`

---

## Estrutura do Projeto

```
HortiVision/
├── backend/                  # API principal (FastAPI)
│   └── app/
│       ├── main.py           # Inicialização e routers
│       ├── config.py         # Variáveis de ambiente
│       ├── auth.py           # JWT + bcrypt
│       ├── schemas.py        # Modelos Pydantic
│       ├── db/
│       │   ├── database.py   # Sessão SQLAlchemy
│       │   └── models.py     # Tabelas: Usuario, Produto, Identificacao, ResultadoIA
│       ├── routes/
│       │   ├── auth.py       # /auth/registro, /auth/login, /auth/me
│       │   └── identify.py   # /identificar, /historico
│       └── services/
│           └── ai_client.py  # Cliente HTTP para o serviço de IA
├── ai-service/               # Serviço de inferência CNN (FastAPI)
│   └── app/
│       ├── model/
│       │   └── classifier.py # Mock + modo real TensorFlow
│       └── routes/
│           └── predict.py    # POST /predict
├── database/
│   ├── schema.sql            # Schema completo
│   └── migrations/
│       ├── 001_initial.sql
│       └── 002_refactor_schema.sql
├── web/                      # Frontend web (React + Vite)
├── mobile/                   # App mobile (React Native) — em desenvolvimento
├── desktop/                  # App desktop (Electron) — em desenvolvimento
├── docs/
│   └── API.md                # Referência completa da API
└── docker-compose.yml
```

---

## Documentação da API

Veja [docs/API.md](docs/API.md) ou acesse o Swagger interativo em `http://localhost:8000/docs`.
