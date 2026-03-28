-- Migration 001: Initial schema
-- Date: 2026-03-27

CREATE TABLE IF NOT EXISTS identifications (
    id            SERIAL PRIMARY KEY,
    product_name  VARCHAR(128)     NOT NULL,
    product_code  VARCHAR(16)      NOT NULL,
    confidence    DECIMAL(5, 4)    NOT NULL CHECK (confidence BETWEEN 0 AND 1),
    image_filename VARCHAR(256),
    timestamp     TIMESTAMPTZ      NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_identifications_timestamp ON identifications (timestamp DESC);
CREATE INDEX idx_identifications_product_name ON identifications (product_name);
