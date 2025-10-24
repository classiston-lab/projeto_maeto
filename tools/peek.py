# tools/peek.py
import os, sqlite3

DB_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "maeto.db")

if not os.path.exists(DB_FILE):
    print("Banco nao encontrado:", DB_FILE)
    input("\nPressione ENTER para voltar...")
    raise SystemExit(1)

conn = sqlite3.connect(DB_FILE)
try:
    cur = conn.execute("SELECT sku, title, price FROM products ORDER BY rowid DESC LIMIT 10;")
    rows = cur.fetchall()
    print("\nUltimos produtos:")
    for sku, title, price in rows:
        title = (title or "")[:40]
        print(f"{sku} | {title} | R$ {price}")
finally:
    conn.close()

input("\nPressione ENTER para voltar...")
