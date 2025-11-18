-- Script: setup_agente_qa.sql

-- 1. Criar o banco (executar fora do banco ou com superusuário)
CREATE DATABASE agente_qa;

-- 2. Conectar ao banco
-- \c agente_qa

-- 3. Criar o schema específico
CREATE SCHEMA IF NOT EXISTS agenteqa;

-- 4. Habilitar a extensão pgvector
CREATE EXTENSION IF NOT EXISTS vector;

-- 5. Criar as tabelas no schema agenteqa

CREATE TABLE agenteqa.questions (
    id TEXT PRIMARY KEY,
    texto TEXT NOT NULL,
    autor TEXT,
    grupo TEXT NOT NULL,
    embedding vector(1536) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE agenteqa.answers (
    id TEXT PRIMARY KEY,
    texto TEXT NOT NULL,
    autor TEXT,
    pergunta_id TEXT NOT NULL REFERENCES agenteqa.questions(id) ON DELETE CASCADE
);
