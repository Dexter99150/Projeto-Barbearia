-- Cria tabelas caso ainda nao existam
CREATE TABLE IF NOT EXISTS clientes (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    telefone VARCHAR(20),
    email VARCHAR(100),
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS agendamentos (
    id SERIAL PRIMARY KEY,
    cliente_id INTEGER NOT NULL,
    servico_id VARCHAR(50) NOT NULL,
    barbeiro VARCHAR(100) NOT NULL,
    data_hora TIMESTAMP NOT NULL,
    status VARCHAR(20) DEFAULT 'agendado',
    observacao TEXT,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Seed: clientes iniciais
INSERT INTO clientes (nome, telefone, email) VALUES
  ('Carlos Souza',   '16991112222', 'carlos@email.com'),
  ('Marcos Lima',    '16993334444', 'marcos@email.com'),
  ('Rafael Mendes',  '16995556666', 'rafael@email.com'),
  ('Bruno Alves',    '16997778888', 'bruno@email.com'),
  ('Lucas Ferreira', '16999990000', 'lucas@email.com')
ON CONFLICT DO NOTHING;
