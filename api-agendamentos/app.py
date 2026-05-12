from flask import Flask, request, jsonify
from flask_cors import CORS
import psycopg2
import requests
import os
import time

app = Flask(__name__)
CORS(app)

API_CLIENTES = os.environ.get("API_CLIENTES_URL", "http://api-clientes:5000")
API_SERVICOS = os.environ.get("API_SERVICOS_URL", "http://api-servicos:5001")

def get_conn():
    return psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "postgres-db"),
        database=os.environ.get("POSTGRES_DB", "barbearia"),
        user=os.environ.get("POSTGRES_USER", "admin"),
        password=os.environ.get("POSTGRES_PASSWORD", "senha123")
    )

def init_db():
    for i in range(15):
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS agendamentos (
                    id SERIAL PRIMARY KEY,
                    cliente_id INTEGER NOT NULL,
                    servico_id VARCHAR(50) NOT NULL,
                    barbeiro VARCHAR(100) NOT NULL,
                    data_hora TIMESTAMP NOT NULL,
                    status VARCHAR(20) DEFAULT 'agendado',
                    observacao TEXT,
                    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()
            cur.close()
            conn.close()
            print("Tabela de agendamentos inicializada!")
            return
        except Exception as e:
            print(f"Tentativa {i+1}: aguardando banco... {e}")
            time.sleep(3)

@app.route("/agendamentos", methods=["GET"])
def listar_agendamentos():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, cliente_id, servico_id, barbeiro, data_hora, status, observacao
        FROM agendamentos ORDER BY data_hora
    """)
    rows = cur.fetchall()
    cur.close()
    conn.close()

    agendamentos = []
    for r in rows:
        agendamentos.append({
            "id": r[0],
            "cliente_id": r[1],
            "servico_id": r[2],
            "barbeiro": r[3],
            "data_hora": str(r[4]),
            "status": r[5],
            "observacao": r[6]
        })
    return jsonify(agendamentos)

@app.route("/agendamentos/<int:id>", methods=["GET"])
def buscar_agendamento(id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, cliente_id, servico_id, barbeiro, data_hora, status, observacao
        FROM agendamentos WHERE id = %s
    """, (id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    if row is None:
        return jsonify({"erro": "Agendamento não encontrado"}), 404

    agendamento = {
        "id": row[0],
        "cliente_id": row[1],
        "servico_id": row[2],
        "barbeiro": row[3],
        "data_hora": str(row[4]),
        "status": row[5],
        "observacao": row[6]
    }

    # Buscar dados do cliente na api-clientes
    try:
        resp = requests.get(f"{API_CLIENTES}/clientes/{row[1]}", timeout=3)
        if resp.status_code == 200:
            agendamento["cliente"] = resp.json()
    except Exception:
        agendamento["cliente"] = None

    # Buscar dados do serviço na api-servicos
    try:
        resp = requests.get(f"{API_SERVICOS}/servicos/{row[2]}", timeout=3)
        if resp.status_code == 200:
            agendamento["servico"] = resp.json()
    except Exception:
        agendamento["servico"] = None

    return jsonify(agendamento)

@app.route("/agendamentos", methods=["POST"])
def criar_agendamento():
    data = request.get_json()
    campos = ["cliente_id", "servico_id", "barbeiro", "data_hora"]
    for campo in campos:
        if not data or not data.get(campo):
            return jsonify({"erro": f"Campo '{campo}' é obrigatório"}), 400

    # Verificar se cliente existe
    try:
        resp = requests.get(f"{API_CLIENTES}/clientes/{data['cliente_id']}", timeout=3)
        if resp.status_code != 200:
            return jsonify({"erro": "Cliente não encontrado"}), 404
    except Exception:
        return jsonify({"erro": "Serviço de clientes indisponível"}), 503

    # Verificar se serviço existe
    try:
        resp = requests.get(f"{API_SERVICOS}/servicos/{data['servico_id']}", timeout=3)
        if resp.status_code != 200:
            return jsonify({"erro": "Serviço não encontrado"}), 404
    except Exception:
        return jsonify({"erro": "Serviço de serviços indisponível"}), 503

    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO agendamentos (cliente_id, servico_id, barbeiro, data_hora, observacao)
        VALUES (%s, %s, %s, %s, %s) RETURNING id
    """, (
        data["cliente_id"],
        data["servico_id"],
        data["barbeiro"],
        data["data_hora"],
        data.get("observacao")
    ))
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"mensagem": "Agendamento criado com sucesso", "id": new_id}), 201

@app.route("/agendamentos/<int:id>", methods=["PUT"])
def atualizar_agendamento(id):
    data = request.get_json()
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        UPDATE agendamentos SET barbeiro=%s, data_hora=%s, status=%s, observacao=%s
        WHERE id=%s
    """, (
        data.get("barbeiro"),
        data.get("data_hora"),
        data.get("status", "agendado"),
        data.get("observacao"),
        id
    ))
    if cur.rowcount == 0:
        cur.close()
        conn.close()
        return jsonify({"erro": "Agendamento não encontrado"}), 404
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"mensagem": "Agendamento atualizado com sucesso"})

@app.route("/agendamentos/<int:id>", methods=["DELETE"])
def cancelar_agendamento(id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM agendamentos WHERE id = %s", (id,))
    if cur.rowcount == 0:
        cur.close()
        conn.close()
        return jsonify({"erro": "Agendamento não encontrado"}), 404
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"mensagem": "Agendamento removido com sucesso"})

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "servico": "api-agendamentos"})

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5002, debug=True)
