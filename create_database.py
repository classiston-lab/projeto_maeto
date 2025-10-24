from src.db import DB
if __name__ == "__main__":
    db = DB("maeto.db")
    db.init_schema()
    db.close()
    print("SQLite criado/validado: maeto.db")
# create_database.py
import os
import sqlite3
from datetime import datetime

DB_FILE = os.path.join(os.path.dirname(__file__), "maeto.db")

DDL = """
CREATE TABLE IF NOT EXISTS products (
    sku TEXT PRIMARY KEY,
    title TEXT,
    price REAL,
    price_pix REAL,
    installment_value REAL,
    installment_count INTEGER,
    tech_info TEXT,
    updated_at TEXT NOT NULL
);
"""

def main():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()

    # configs básicas pro SQLite em app simples
    cur.execute("PRAGMA journal_mode=WAL;")
    cur.execute("PRAGMA synchronous=NORMAL;")

    # cria tabela
    cur.execute(DDL)
    conn.commit()

    # sanity check do schema
    cur.execute("PRAGMA table_info(products);")
    cols = [f"{r[1]} {r[2]}" for r in cur.fetchall()]

    print("SQLite OK")
    print("Schema OK:", ", ".join(cols))
    print("DB path:", DB_FILE)

    conn.close()

if __name__ == "__main__":
    main()
