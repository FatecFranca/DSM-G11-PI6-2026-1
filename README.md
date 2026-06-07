# HortiVision

Sistema multiplataforma de identificação de frutas e hortaliças por imagem, utilizando uma CNN treinada no [dataset Fruits-360](https://www.kaggle.com/datasets/moltean/fruits).

> **PI 6º Semestre — Desenvolvimento de Software Multiplataforma | FATEC Franca 2026**

---

## Sumário

- [Escopo](#escopo)
- [Requisitos Funcionais](#requisitos-funcionais)
- [Requisitos Não Funcionais](#requisitos-não-funcionais)
- [Modelagem do Banco de Dados](#modelagem-do-banco-de-dados)
- [Computação em Nuvem](#computação-em-nuvem)
- [Mineração de Dados](#mineração-de-dados)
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

## Modelagem do Banco de Dados

### Diagrama Entidade-Relacionamento

```mermaid
%%{init: {'er': {'layoutDirection': 'TB'}}}%%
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

## Como Executar

### Com Docker (recomendado)

```bash
cp backend/.env.example backend/.env
cp ai-service/.env.example ai-service/.env

docker compose up --build
```

Serviços disponíveis:
- **Web (câmera + upload):** http://localhost:5173/
- Backend API + Swagger: http://localhost:8000/docs
- Serviço de IA: http://localhost:8001/docs

### Abrir no celular

1. Conecte o celular e o computador à mesma rede Wi-Fi.
2. No Windows, descubra o IP do computador:

```powershell
ipconfig
```

3. Procure o endereço **IPv4** da rede Wi-Fi, por exemplo `192.168.1.10`.
4. No navegador do celular, abra `http://SEU-IP:5173`, por exemplo:

```text
http://192.168.1.10:5173
```

Se o Firewall do Windows perguntar, permita o acesso em redes privadas. Use
**Galeria** para escolher uma imagem salva e **Tirar foto** para abrir a câmera
nativa do aparelho. Por segurança, Chrome e Safari exigem HTTPS para o modo
**Câmera ao vivo** quando o acesso não é feito por `localhost`; use um endereço
HTTPS válido para esse modo.

### Testar a câmera ao vivo com HTTPS

O projeto possui um túnel HTTPS temporário para testes. Inicie os serviços com:

```powershell
docker compose --profile https up --build
```

Procure no terminal uma linha do serviço `https-tunnel` contendo um endereço
parecido com:

```text
https://nome-aleatorio.trycloudflare.com
```

Abra esse endereço no celular e permita o uso da câmera quando o navegador
perguntar. O endereço muda quando o túnel é reiniciado e fica publicamente
acessível enquanto o comando estiver rodando. Para encerrar:

```powershell
docker compose --profile https down
```

Documentação: [Arquitetura](docs/ARCHITECTURE.md) · [Limitações](docs/LIMITATIONS.md)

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

O Vite está configurado para aceitar conexões da rede local. Sem Docker, mantenha
também o backend e o serviço de IA em execução antes de acessar pelo celular.

### Treinar a CNN (identificação real)

O modo demonstração foi removido. É necessário treinar o modelo antes de identificar frutas.

1. Baixe o [Fruits-360 no Kaggle](https://www.kaggle.com/datasets/moltean/fruits) e extraia em `ai-service/data/fruits-360/`
2. Siga o guia completo: **[ai-service/TRAINING.md](ai-service/TRAINING.md)**

```powershell
cd ai-service
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-train.txt
python -m app.model.train
```

3. Reinicie o Docker (a pasta `weights/` é montada automaticamente):

```powershell
docker compose up --build -d
```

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
│       │   ├── classifier.py # Inferência TensorFlow
│       │   ├── train.py      # Treino Fruits-360
│       │   └── weights/      # fruits360_cnn.keras + labels.json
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
