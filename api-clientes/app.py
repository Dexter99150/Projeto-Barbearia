from flask import Flask, request, jsonify
from flask_cors import CORS
import psycopg2
import os
import time

app = Flask(__name__)
CORS(app)

def get_conn():
    return psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "postgres-db"),
        database=os.environ.get("POSTGRES_DB", "barbearia"),
        user=os.environ.get("POSTGRES_USER", "admin"),
        password=os.environ.get("POSTGRES_PASSWORD", "senha123")
    )

def init_db():
    for i in range(10):
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS clientes (
                    id SERIAL PRIMARY KEY,
                    nome VARCHAR(100) NOT NULL,
                    telefone VARCHAR(20),
                    email VARCHAR(100),
                    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()
            cur.close()
            conn.close()
            print("Banco inicializado com sucesso!")
            return
        except Exception as e:
            print(f"Tentativa {i+1}: aguardando banco... {e}")
            time.sleep(3)

@app.route("/clientes", methods=["GET"])
def listar_clientes():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, nome, telefone, email FROM clientes ORDER BY id")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    clientes = [{"id": r[0], "nome": r[1], "telefone": r[2], "email": r[3]} for r in rows]
    return jsonify(clientes)

@app.route("/clientes/<int:id>", methods=["GET"])
def buscar_cliente(id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, nome, telefone, email FROM clientes WHERE id = %s", (id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    if row is None:
        return jsonify({"erro": "Cliente não encontrado"}), 404
    return jsonify({"id": row[0], "nome": row[1], "telefone": row[2], "email": row[3]})

@app.route("/clientes", methods=["POST"])
def cadastrar_cliente():
    data = request.get_json()
    if not data or not data.get("nome"):
        return jsonify({"erro": "Campo 'nome' é obrigatório"}), 400
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO clientes (nome, telefone, email) VALUES (%s, %s, %s) RETURNING id",
        (data["nome"], data.get("telefone"), data.get("email"))
    )
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"mensagem": "Cliente cadastrado com sucesso", "id": new_id}), 201

@app.route("/clientes/<int:id>", methods=["PUT"])
def atualizar_cliente(id):
    data = request.get_json()
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "UPDATE clientes SET nome=%s, telefone=%s, email=%s WHERE id=%s",
        (data.get("nome"), data.get("telefone"), data.get("email"), id)
    )
    if cur.rowcount == 0:
        cur.close()
        conn.close()
        return jsonify({"erro": "Cliente não encontrado"}), 404
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"mensagem": "Cliente atualizado com sucesso"})

@app.route("/clientes/<int:id>", methods=["DELETE"])
def deletar_cliente(id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM clientes WHERE id = %s", (id,))
    if cur.rowcount == 0:
        cur.close()
        conn.close()
        return jsonify({"erro": "Cliente não encontrado"}), 404
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"mensagem": "Cliente removido com sucesso"})

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "servico": "api-clientes"})

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)
