# test_search.py
from src.scraping import search_listing

def main():
    term = "cabo"  # você pode trocar por outro depois
    items = search_listing(term, max_items=10)
    print(f"Resultados para '{term}': {len(items)}")
    for i, it in enumerate(items, 1):
        print(f"{i:02d}. {it['title'][:80]} -> {it['url']}")

if __name__ == "__main__":
    main()
