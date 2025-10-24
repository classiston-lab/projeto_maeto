# test_fetch.py
from src.scraping import fetch_product
from src.db import upsert_product

URL = "https://www.lojamaeto.com/soquete-bocal-e27-blindado-com-cabo-15cm"  # do seu resultado

prod = fetch_product(URL)
print("RAW:", prod)

sku, changed = upsert_product(prod)
print(f"UPSERT PDP -> sku={sku} rows_changed={changed}")
