import sqlite3
from typing import Iterable
from .models import Product

SCHEMA_SQL = '''
CREATE TABLE IF NOT EXISTS products (
    sku TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    price REAL,
    pix_price REAL,
    installment_value REAL,
    installment_count INTEGER,
    tech_info_raw TEXT,
    product_url TEXT NOT NULL,
    last_seen TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_products_title ON products(title);
'''

class DB:
    def __init__(self, path: str):
        self.path = path
        self.conn = sqlite3.connect(path)
        self.conn.execute('PRAGMA journal_mode=WAL;')
        self.conn.execute('PRAGMA synchronous=NORMAL;')
        self.conn.execute('PRAGMA foreign_keys=ON;')

    def init_schema(self):
        self.conn.executescript(SCHEMA_SQL)
        self.conn.commit()

    def upsert_product(self, p: Product):
        sql = '''
        INSERT INTO products (sku, title, price, pix_price, installment_value, installment_count, tech_info_raw, product_url, last_seen)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(sku) DO UPDATE SET
            title=excluded.title,
            price=excluded.price,
            pix_price=excluded.pix_price,
            installment_value=excluded.installment_value,
            installment_count=excluded.installment_count,
            tech_info_raw=excluded.tech_info_raw,
            product_url=excluded.product_url,
            last_seen=excluded.last_seen;
        '''
        self.conn.execute(sql, (p.sku, p.title, p.price, p.pix_price, p.installment_value, p.installment_count, p.tech_info_raw, p.product_url, p.last_seen))
        self.conn.commit()

    def upsert_many(self, products: Iterable[Product]):
        for p in products:
            self.upsert_product(p)

    def close(self):
        self.conn.close()

# src/db.py
import os
import sqlite3
from datetime import datetime
from typing import Dict, Any, Tuple, List

DB_FILE = os.path.join(os.path.dirname(__file__), "..", "maeto.db")

def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_FILE)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    return conn

def _table_columns(conn: sqlite3.Connection, table: str) -> List[str]:
    cur = conn.execute(f"PRAGMA table_info({table});")
    return [row[1] for row in cur.fetchall()]

def _normalize_keys_for_table(input_data: Dict[str, Any], table_cols: List[str]) -> Dict[str, Any]:
    """
    Mapeia chaves "padrão" para as colunas reais da tabela,
    cobrindo as variações vistas no seu schema.
    """
    data = dict(input_data)  # cópia

    # Aliases -> target
    alias_map = {
        # price_pix pode ser pix_price na tabela
        "price_pix": "price_pix" if "price_pix" in table_cols else ("pix_price" if "pix_price" in table_cols else "price_pix"),
        # tech_info -> tech_info_raw
        "tech_info": "tech_info" if "tech_info" in table_cols else ("tech_info_raw" if "tech_info_raw" in table_cols else "tech_info"),
        # updated_at -> last_seen
        "updated_at": "updated_at" if "updated_at" in table_cols else ("last_seen" if "last_seen" in table_cols else "updated_at"),
    }

    normalized = {}
    for k, v in data.items():
        if k in ("price_pix", "tech_info", "updated_at"):
            tgt = alias_map[k]
            normalized[tgt] = v
        else:
            normalized[k] = v

    # Preenche timestamps se não vierem
    if ("updated_at" in table_cols or "last_seen" in table_cols):
        tscol = "updated_at" if "updated_at" in table_cols else "last_seen"
        normalized.setdefault(tscol, datetime.utcnow().isoformat(timespec="seconds"))

    return normalized

def upsert_product(product: Dict[str, Any]) -> Tuple[str, int]:
    """
    Faz INSERT ou UPDATE pelo sku.
    Retorna (sku, rows_changed).
    """
    if "sku" not in product or not product["sku"]:
        raise ValueError("Produto sem 'sku' — impossível upsert.")

    conn = _connect()
    try:
        cols = _table_columns(conn, "products")
        pdata = _normalize_keys_for_table(product, cols)

        # mantém só as colunas que de fato existem na tabela
        valid_cols = [c for c in pdata.keys() if c in cols]

        # garante que sku esteja na lista
        if "sku" not in valid_cols:
            valid_cols = ["sku"] + valid_cols

        placeholders = ", ".join(["?"] * len(valid_cols))
        col_list = ", ".join(valid_cols)
        excluded = ", ".join([f"{c}=excluded.{c}" for c in valid_cols if c != "sku"])

        sql = f"""
            INSERT INTO products ({col_list})
            VALUES ({placeholders})
            ON CONFLICT(sku) DO UPDATE SET
            {excluded}
        """

        values = [pdata[c] for c in valid_cols]
        cur = conn.execute(sql, values)
        conn.commit()
        return product["sku"], cur.rowcount
    finally:
        conn.close()

