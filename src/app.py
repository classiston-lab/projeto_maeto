import sys, datetime
from .scraping import search_listing, fetch_product
from .db import DB
from .models import Product
from .utils import polite_sleep

DB_PATH = "maeto.db"

def main():
    if len(sys.argv) < 2:
        term = input("Digite o termo de busca: ").strip()
    else:
        term = " ".join(sys.argv[1:]).strip()

    print(f"[INFO] Rodando busca para: '{term}'")
    db = DB(DB_PATH)
    db.init_schema()

    page = 1
    total_insert_update = 0
    seen_urls = set()

    while True:
        print(f"[INFO] Página {page}")
        result = search_listing(term, page=page)
        items = result["items"]

        if not items:
            if page == 1:
                print("[WARN] Nenhum item encontrado.")
            break

        for it in items:
            url = it["url"]
            if url in seen_urls:
                continue
            seen_urls.add(url)

            try:
                product = fetch_product(url)
            except Exception as e:
                print(f"[ERROR] Falha ao carregar produto {url}: {e}")
                continue

            sku = product.get("sku")
            if not sku:
                print(f"[WARN] SKU não encontrado em {url}; ignorando.")
                continue

            p = Product(
                sku = sku,
                title = product.get("title") or it.get("title") or "Sem Título",
                price = product.get("price"),
                pix_price = product.get("pix_price"),
                installment_value = product.get("installment_value"),
                installment_count = product.get("installment_count"),
                tech_info_raw = product.get("tech_info_raw"),
                product_url = url if url.startswith("http") else f"https://www.lojamaeto.com{url}",
                last_seen = datetime.datetime.now().isoformat(timespec="seconds")
            )
            db.upsert_product(p)
            total_insert_update += 1
            print(f"[OK] Upsert SKU={p.sku} | {p.title[:60]}")

            polite_sleep()

        page += 1
        if page > 5:
            break

    db.close()
    print(f"[DONE] Registros inseridos/atualizados: {total_insert_update}")

if __name__ == '__main__':
    main()
