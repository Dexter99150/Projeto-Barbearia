# Sistema de Controle de Barbearia — Docker

Projeto desenvolvido para a disciplina de **Sistemas Operacionais**, demonstrando o uso de containers Docker com aplicações distribuídas em Python.

---

## Arquitetura

```
[api-clientes]      --> postgres-db
[api-servicos]      --> mongo-db
[api-agendamentos]  --> postgres-db
                    --> api-clientes  (comunicacao entre containers)
                    --> api-servicos  (comunicacao entre containers)
```

---

## Containers

| Container          | Tipo           | Porta | Descricao                             |
|--------------------|----------------|-------|---------------------------------------|
| api-clientes       | Python (Flask) | 5000  | CRUD de clientes                      |
| api-servicos       | Python (Flask) | 5001  | CRUD de servicos da barbearia         |
| api-agendamentos   | Python (Flask) | 5002  | Agendamentos (integra as outras APIs) |
| postgres-db        | PostgreSQL 15  | 5432  | Dados de clientes e agendamentos      |
| mongo-db           | MongoDB 6      | 27017 | Dados dos servicos oferecidos         |

---

## Tecnologias Utilizadas

- Python 3.11 com Flask
- PostgreSQL 15 (banco relacional)
- MongoDB 6 (banco NoSQL)
- Docker e Docker Compose
- Redes Docker para comunicacao entre containers
- Volumes Docker para persistencia de dados

---

## Estrutura do Projeto

```
barbearia/
|
+-- api-clientes/
|   +-- app.py
|   +-- Dockerfile
|
+-- api-servicos/
|   +-- app.py
|   +-- Dockerfile
|
+-- api-agendamentos/
|   +-- app.py
|   +-- Dockerfile
|
+-- docker-compose.yml
+-- README.md
```

---

## Como Rodar

### Pre-requisitos

- Docker Desktop instalado e rodando

### 1. Abra o terminal na pasta do projeto

```bash
cd caminho/para/barbearia
```

### 2. Suba todos os containers

```bash
docker compose up --build
```

Na primeira vez o Docker vai baixar as imagens e construir as APIs. Aguarde ate ver as mensagens de banco inicializado.

### 3. Verifique se esta tudo rodando

```bash
docker compose ps
```

Todos os containers devem aparecer com status Up.

### 4. Parar o projeto

```bash
docker compose down
```

Para parar e apagar os dados (volumes):

```bash
docker compose down -v
```

---

## Endpoints

### API Clientes — http://localhost:5000

| Metodo | Rota               | Descricao             |
|--------|--------------------|-----------------------|
| GET    | /clientes          | Lista todos           |
| GET    | /clientes/{id}     | Busca por ID          |
| POST   | /clientes          | Cadastra novo cliente |
| PUT    | /clientes/{id}     | Atualiza cliente      |
| DELETE | /clientes/{id}     | Remove cliente        |

Exemplo de body para POST/PUT:

```json
{
  "nome": "Joao Silva",
  "telefone": "16999998888",
  "email": "joao@email.com"
}
```

---

### API Servicos — http://localhost:5001

| Metodo | Rota              | Descricao              |
|--------|-------------------|------------------------|
| GET    | /servicos         | Lista todos            |
| GET    | /servicos/{id}    | Busca por ID           |
| POST   | /servicos         | Cadastra novo servico  |
| PUT    | /servicos/{id}    | Atualiza servico       |
| DELETE | /servicos/{id}    | Remove servico         |

Exemplo de body para POST/PUT:

```json
{
  "nome": "Corte Simples",
  "preco": 25.00,
  "duracao_min": 30
}
```

Os seguintes servicos sao inseridos automaticamente ao iniciar:

- Corte Simples — R$ 25,00 — 30 min
- Corte + Barba — R$ 45,00 — 60 min
- Barba — R$ 25,00 — 30 min
- Hidratacao — R$ 35,00 — 45 min

---

### API Agendamentos — http://localhost:5002

| Metodo | Rota                    | Descricao                |
|--------|-------------------------|--------------------------|
| GET    | /agendamentos           | Lista todos              |
| GET    | /agendamentos/{id}      | Busca com detalhes       |
| POST   | /agendamentos           | Cria agendamento         |
| PUT    | /agendamentos/{id}      | Atualiza agendamento     |
| DELETE | /agendamentos/{id}      | Remove agendamento       |

Exemplo de body para POST:

```json
{
  "cliente_id": 1,
  "servico_id": "id_do_servico_mongo",
  "barbeiro": "Carlos",
  "data_hora": "2025-06-15 10:00:00",
  "observacao": "Cliente prefere tesoura"
}
```

O GET por ID retorna os dados completos do cliente e do servico vinculados ao agendamento.

---

## Testando via PowerShell (sem Postman)

Cadastrar cliente:

```powershell
curl -Method POST -Uri "http://localhost:5000/clientes" -ContentType "application/json" -Body '{"nome": "Joao Silva", "telefone": "16999998888", "email": "joao@email.com"}'
```

Listar clientes (tambem funciona pelo navegador):

```
http://localhost:5000/clientes
```
