# test_discovery.py
from src.http_client import get_html
from bs4 import BeautifulSoup

CANDIDATES = [
    "https://www.lojamaeto.com",     # <- domínio correto
    "https://lojamaeto.com",         # variação (provavelmente redireciona/falha)
]


def try_fetch(url: str):
    try:
        html = get_html(url, timeout=15, max_retries=1)
        soup = BeautifulSoup(html, "lxml")
        title = (soup.title.string.strip() if soup.title and soup.title.string else "(sem <title>)")
        print(f"[OK] {url} -> title: {title[:120]}")
    except Exception as e:
        print(f"[FAIL] {url} -> {type(e).__name__}: {e}")

def main():
    print("=== Descoberta de domínio Loja Maeto ===")
    for url in CANDIDATES:
        try_fetch(url)

if __name__ == "__main__":
    main()
