# Roteiro do vídeo de entrega — HortiVision

> **Tempo alvo: 4-5 minutos** (limite do manual PI: 5 min)
> **Importante:** O manual exige que **todos os membros tenham fala**.
> Os parágrafos marcados como **[INTEGRANTE X]** são placeholders pra cada
> pessoa do grupo aparecer. Distribua entre os 4 antes de gravar.

---

## 🎬 Sugestão de divisão

- **Nathan** → abertura + demo + encerramento (parte mais longa)
- **Bruno** → arquitetura + mensageria
- **Vinícius** → IA / treino / mineração de dados
- **VNCS** → banco de dados + cloud

---

## 📝 Script

### 0:00 — Abertura *(Nathan, sorrindo, câmera ligada)*

> "Oi gente! Tudo bem? A gente é o grupo do **HortiVision**, projeto interdisciplinar do **sexto semestre** de Desenvolvimento de Software Multiplataforma, lá da **Fatec Franca**. Hoje a gente vai mostrar o que fez nesse semestre em uns 5 minutinhos. Bora lá!"

### 0:15 — Problema *(Nathan)*

> "A ideia surgiu de um problema bem simples: quando você vai no caixa do supermercado e o funcionário precisa **decorar o código PLU** de cada fruta e verdura, **são mais de cem códigos diferentes**. Isso gera fila, atraso e até cobrança errada. O HortiVision resolve isso: o funcionário tira uma foto, e o sistema fala na hora qual é a fruta e qual é o código."

### 0:40 — O que foi construído *(Bruno)*

> "A gente entregou um sistema **multiplataforma de verdade**: tem **Web**, que roda como **PWA** instalável no celular; tem **Mobile nativo** com **React Native e Expo**; e tem **Desktop** em **Electron** pra Windows, Mac e Linux. As três interfaces conversam com a mesma API."

### 1:00 — Arquitetura *(Bruno, pode mostrar diagrama na tela)*

> "Por baixo, a arquitetura é de **microsserviços**. A gente tem um **back-end em FastAPI** com **duas réplicas** atrás de um balanceador, um **serviço de IA separado** que roda o modelo, um **worker** que processa as identificações em background, **RabbitMQ** como fila de mensageria, **PostgreSQL** pro banco relacional e **MinIO** como storage S3 pras imagens. Tudo orquestrado com **Docker Compose**."

### 1:30 — Demo prática *(Nathan, compartilhando tela)*

> "Agora bora pra prática. Eu abro o app no navegador, faço login... vou em **Identificar**... mando uma **foto de banana**..."

*(silêncio de 2 segundos enquanto identifica)*

> "Olha aí: **Banana, código PLU 4011, 100% de confiança**. Vou mandar uma maçã agora... uma laranja... um abacaxi..."

*(mostra 3-4 frutas que você sabe que funcionam, da pasta `demo_apresentacao/`)*

> "Tudo cai automaticamente no **Histórico** do usuário... E aqui no **Analytics** a gente vê estatísticas das identificações, que é a parte de **Mineração de Dados** consumindo o banco."

### 2:30 — IA e Mineração de Dados *(Vinícius)*

> "O cérebro do sistema é uma **rede neural convolucional** que a gente treinou com **transfer learning** em cima da **MobileNetV2 pré-treinada em ImageNet**. O dataset foi o **Fruits-360**, com **260 classes de frutas e verduras**, mais de **130 mil imagens**. A gente fez **augmentation pesada** — rotação, zoom, brilho, contraste — pra forçar o modelo a generalizar pra fotos reais de celular. O treino rodou aqui na **GPU Metal do Apple M4** em cerca de uma hora. A acurácia final ficou em **89% no test set** com **fine-tuning** das últimas camadas."

### 3:10 — UX defensiva *(Vinícius ou Nathan)*

> "Uma coisa legal que a gente fez: quando o modelo não tem certeza, ele **não chuta**. Se a confiança cai abaixo de **85%**, o sistema mostra **'Não identificado'** e oferece as **três alternativas mais prováveis** pro caixa escolher. Isso evita cobrança errada e é uma **decisão de UX consciente**."

### 3:30 — Banco de dados, mensageria e nuvem *(VNCS)*

> "No back, a gente usou **PostgreSQL** com **Alembic** pra migrations versionadas. A comunicação entre o back e o worker é toda **assíncrona via RabbitMQ**, então a API responde **202 Accepted** na hora e o processamento pesado roda em background. Pra cloud, a gente documentou no `deploy/CLOUD.md` o mapeamento dos serviços pra AWS, Azure e GCP, mostrando como o sistema sobe pra produção com alta disponibilidade."

### 4:00 — Testes e qualidade *(VNCS ou Bruno)*

> "Seguindo **TDD**, a gente tem suíte de testes em **pytest** cobrindo autenticação, identificação, mensageria, storage e analytics. Tudo versionado no **GitHub** com pipeline de **CI no GitHub Actions** rodando os testes em cada push."

### 4:15 — Encerramento *(Nathan, todos aparecem na câmera se possível)*

> "E é isso! O **HortiVision** mostra na prática a **integração entre web, mobile e desktop**, com **back-end em microsserviços**, **mensageria**, **banco relacional**, **IA com transfer learning** e arquitetura **pronta pra nuvem**. O código tá todo no **GitHub do projeto** com a documentação completa. Valeu, gente! Até a próxima!"

*(acena, encerra)*

---

## 🎯 Dicas pra gravação

- **Use OBS, Quicktime ou Loom** pra captura de tela + webcam no canto.
- **Grave em pedaços** — não tem que ser tomada única. Edita depois (CapCut, DaVinci).
- **Não leia robótico** — pode parafrasear, errar e continuar é mais natural que parecer ensaiado.
- **Fundo limpo + boa iluminação** valem mais que mil edições.
- **Áudio bom > vídeo bom.** Fone com microfone resolve.
- **Antes de mandar a demo ao vivo**, abra a UI e teste UMA fruta pra garantir que o ai-service está respondendo.
- **Suba o stack antes**:
  ```bash
  cd ~/repos/HortiVision && docker-compose up -d
  # aguarda ~20s
  curl http://localhost:8001/health/model   # checa se IA tá pronto
  ```

## ✅ Antes de gravar — checklist

- [ ] Docker rodando (`docker-compose ps` mostra tudo "Up")
- [ ] Health check do ai-service OK
- [ ] Conta de teste criada e logada
- [ ] Fotos da pasta `demo_apresentacao/` separadas no Desktop
- [ ] Histórico limpo (opcional — pode rodar `DELETE FROM identificacoes;` no Postgres pra começar zerado)
- [ ] Som testado (gravou 10s e ouviu)
- [ ] Webcam testada
- [ ] Microfone testado

## 📤 Depois de gravar

1. Sobe no YouTube como **público** (ou não-listado se preferir, mas o manual pede público).
2. Cola o link no **README.md** do projeto na primeira seção.
3. Submete via formulário: https://forms.office.com/r/nknRMxzwzN
