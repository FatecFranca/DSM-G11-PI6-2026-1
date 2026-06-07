-- HortiVision — Schema do Banco de Dados

-- Produto cadastrado no sistema
CREATE TABLE IF NOT EXISTS produtos (
    id         SERIAL PRIMARY KEY,
    codigo     VARCHAR(50)  UNIQUE NOT NULL,
    nome       VARCHAR(100) NOT NULL,
    categoria  VARCHAR(50),
    ativo      BOOLEAN      DEFAULT TRUE,
    created_at TIMESTAMP    DEFAULT CURRENT_TIMESTAMP
);

-- Usuário (funcionário) do sistema
CREATE TABLE IF NOT EXISTS usuarios (
    id         SERIAL PRIMARY KEY,
    nome       VARCHAR(100),
    email      VARCHAR(100) UNIQUE,
    senha_hash VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Registro de identificação iniciada pelo funcionário
CREATE TABLE IF NOT EXISTS identificacoes (
    id           SERIAL PRIMARY KEY,
    imagem_url   TEXT,
    status       VARCHAR(20)  NOT NULL DEFAULT 'pendente'
                 CHECK (status IN ('pendente', 'processando', 'concluido', 'erro')),
    usuario_id   INTEGER      REFERENCES usuarios(id),
    created_at   TIMESTAMP    DEFAULT CURRENT_TIMESTAMP,
    processed_at TIMESTAMP,
    erro_mensagem TEXT,
    tentativas   INTEGER      NOT NULL DEFAULT 0
);

-- Resultado retornado pelo serviço de IA
CREATE TABLE IF NOT EXISTS resultados_ia (
    id                SERIAL PRIMARY KEY,
    identificacao_id  INTEGER      REFERENCES identificacoes(id) ON DELETE CASCADE,
    produto_id        INTEGER      REFERENCES produtos(id),
    confianca         NUMERIC(5,4) CHECK (confianca BETWEEN 0 AND 1),
    modelo_versao     VARCHAR(50),
    created_at        TIMESTAMP    DEFAULT CURRENT_TIMESTAMP
);

-- Índices
CREATE INDEX IF NOT EXISTS idx_identificacoes_usuario    ON identificacoes (usuario_id);
CREATE INDEX IF NOT EXISTS idx_identificacoes_status     ON identificacoes (status);
CREATE INDEX IF NOT EXISTS idx_identificacoes_created_at ON identificacoes (created_at DESC);
CREATE INDEX IF NOT EXISTS idx_resultados_identificacao  ON resultados_ia (identificacao_id);
CREATE INDEX IF NOT EXISTS idx_produtos_codigo           ON produtos (codigo);
