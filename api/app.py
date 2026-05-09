import os
import sqlite3

import psycopg2
from flask import Flask, jsonify, request

app = Flask(__name__)


def get_db():
    if os.environ.get("TESTING") == "true":
        conn = sqlite3.connect(":memory:")
        conn.row_factory = sqlite3.Row
        return conn
    return psycopg2.connect(
        host=os.environ["POSTGRES_HOST"],
        port=os.environ["POSTGRES_PORT"],
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
    )


def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id SERIAL PRIMARY KEY,
            name TEXT NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 0,
            category TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT NOW()
        )
    """)
    conn.commit()
    cur.close()
    conn.close()


@app.route("/api/health")
def health():
    try:
        conn = get_db()
        conn.close()
        return jsonify({"status": "ok", "db": "reachable"}), 200
    except Exception:
        return jsonify({"status": "error", "db": "unreachable"}), 503


@app.route("/api/items", methods=["GET"])
def get_items():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, name, quantity, category, created_at FROM items ORDER BY created_at DESC")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify(
        [{"id": r[0], "name": r[1], "quantity": r[2], "category": r[3], "created_at": r[4].isoformat()} for r in rows]
    )


@app.route("/api/items", methods=["POST"])
def create_item():
    data = request.get_json()
    name = data.get("name", "").strip()
    quantity = data.get("quantity")
    category = data.get("category", "").strip()

    if not name:
        return jsonify({"error": "name is required"}), 400
    if quantity is None or not isinstance(quantity, int) or quantity < 0:
        return jsonify({"error": "quantity must be a non-negative integer"}), 400
    if not category:
        return jsonify({"error": "category is required"}), 400

    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO items (name, quantity, category) VALUES (%s, %s, %s) RETURNING id, created_at",
        (name, quantity, category),
    )
    row = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    return jsonify(
        {"id": row[0], "name": name, "quantity": quantity, "category": category, "created_at": row[1].isoformat()}
    ), 201


@app.route("/api/items/<int:item_id>", methods=["DELETE"])
def delete_item(item_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM items WHERE id = %s RETURNING id", (item_id,))
    deleted = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    if not deleted:
        return jsonify({"error": "item not found"}), 404
    return "", 204


if os.environ.get("TESTING") != "true":
    with app.app_context():
        init_db()
