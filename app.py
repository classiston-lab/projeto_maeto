# app.py
from src.scraping import search_listing, fetch_product
from src.db import upsert_product

BANNER = """
=============================================
   Loja Maeto Scraper — MVP CLI
   (busca -> escolher -> salvar no SQLite)
   Comandos:
     - Digite um termo (ex.: cabo, lampada, tomada)
     - 'sair' para encerrar
=============================================
"""

def ask(prompt: str) -> str:
    try:
        return input(prompt).strip()
    except KeyboardInterrupt:
        print("\nSaindo...")
        return "sair"

def main():
    print(BANNER)
    while True:
        term = ask("Termo de busca: ")
        if not term:
            continue
        if term.lower() in ("sair", "exit", "quit"):
            print("Encerrado. Valeu!")
            break

        items = search_listing(term, max_items=20)
        if not items:
            print("Nenhum resultado encontrado. Tente outro termo.\n")
            continue

        print(f"\nEncontrados {len(items)} resultado(s):")
        for i, it in enumerate(items, 1):
            print(f"{i:02d}. {it['title'][:80]} -> {it['url']}")

        while True:
            sel = ask("\nEscolha o número do produto (ENTER=Nova busca | 'voltar' | 'sair'): ")
            if sel == "":
                # volta pra nova busca
                break
            low = sel.lower()
            if low in ("voltar", "v"):
                break
            if low in ("sair", "exit", "quit"):
                print("Encerrado. Valeu!")
                return

            if not sel.isdigit():
                print("Entrada inválida. Digite um número da lista, 'voltar' ou 'sair'.")
                continue

            idx = int(sel)
            if idx < 1 or idx > len(items):
                print("Fora do range. Tente novamente.")
                continue

            chosen = items[idx - 1]
            print(f"\n[INFO] Carregando PDP: {chosen['url']}")
            prod = fetch_product(chosen["url"])

            if not prod.get("sku"):
                print("[WARN] Não consegui extrair SKU. Abortando este item.\n")
                continue

            sku, changed = upsert_product(prod)
            print(f"[OK] Gravado no SQLite -> sku={sku} rows_changed={changed}")
            print(f"[OK] Título: {prod.get('title')}")
            print(f"[OK] Preço: {prod.get('price')}")
            print(f"[OK] Preço PIX: {prod.get('price_pix')}")
            print(f"[OK] Parcelas: {prod.get('installment_count')}x de {prod.get('installment_value')}")
            print(f"[OK] URL: {prod.get('product_url')}\n")

if __name__ == "__main__":
    main()
