# tools/export_csv.py
import os
import csv
import sqlite3

ROOT = os.path.dirname(os.path.dirname(__file__))
DB_FILE = os.path.join(ROOT, "maeto.db")
OUT_FILE = os.path.join(ROOT, "products.csv")

# Ordem e aliases de colunas suportados
PREFERRED_COLS = [
    "sku",
    "title",
    "price",
    "price_pix",       # alias: pix_price
    "installment_value",
    "installment_count",
    "tech_info",       # alias: tech_info_raw
    "product_url",
    "updated_at",      # alias: last_seen
]

ALIASES = {
    "price_pix": ["pix_price"],
    "tech_info": ["tech_info_raw"],
    "updated_at": ["last_seen"],
}

def resolve_columns(conn, table="products"):
    cur = conn.execute(f"PRAGMA table_info({table});")
    cols = [row[1] for row in cur.fetchall()]  # [name, type...]
    resolved = []

    for col in PREFERRED_COLS:
        if col in cols:
            resolved.append(col)
            continue
        # tenta aliases
        found = None
        for alias in ALIASES.get(col, []):
            if alias in cols:
                found = alias
                break
        resolved.append(found or col)  # se não existir, ficará como nome preferido (vai virar vazio na export)
    return cols, resolved

def row_to_out(row_dict, resolved_cols):
    out = []
    for col in resolved_cols:
        val = row_dict.get(col)
        # normaliza None pra string vazia
        if val is None:
            val = ""
        out.append(val)
    return out

def main():
    if not os.path.exists(DB_FILE):
        print(f"[ERRO] Banco não encontrado: {DB_FILE}")
        return

    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    try:
        existing_cols, resolved_cols = resolve_columns(conn, "products")

        # SELECT dinâmico apenas das colunas que existem
        select_cols = [c for c in resolved_cols if c in existing_cols]
        if not select_cols:
            print("[ERRO] Nenhuma coluna encontrada na tabela 'products'.")
            return

        sql = f"SELECT {', '.join(select_cols)} FROM products ORDER BY sku"
        rows = list(conn.execute(sql))

        # Header final mostra os nomes “preferidos”
        header = PREFERRED_COLS

        # Export CSV com BOM UTF-8 para abrir 100% no Excel
        with open(OUT_FILE, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f, delimiter=";")
            writer.writerow(header)

            for r in rows:
                # monta um dict com as colunas existentes
                rdict = {k: r[k] for k in select_cols}
                # mapeia aliases para preferidos
                normalized = {}
                for pref in PREFERRED_COLS:
                    if pref in rdict:
                        normalized[pref] = rdict[pref]
                    else:
                        # tenta mapear a partir dos aliases
                        mapped = ""
                        for alias in ALIASES.get(pref, []):
                            if alias in rdict:
                                mapped = rdict[alias]
                                break
                        normalized[pref] = mapped
                writer.writerow(row_to_out(normalized, PREFERRED_COLS))

        print(f"[OK] Export finalizado: {OUT_FILE}")
        print(f"[OK] Linhas exportadas: {len(rows)}")
    finally:
        conn.close()

if __name__ == "__main__":
    main()
