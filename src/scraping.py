import requests
from typing import Optional, Dict
from .parsers import parse_listing, parse_product_page

BASE = "https://www.lojamaeto.com"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
}


def get(url: str, params: Optional[dict] = None) -> requests.Response:
    resp = requests.get(url, params=params, headers=HEADERS, timeout=20)
    resp.raise_for_status()
    return resp

def search_listing(term: str, page: int = 1) -> Dict:
    url = f"{BASE}/search/"
    params = {"q": term, "page": page}
    r = get(url, params=params)
    html = r.text
    items = parse_listing(html)
    return {"items": items, "html": html}

def fetch_product(url: str) -> Dict:
    if url.startswith("/"):
        url = f"{BASE}{url}"
    r = get(url)
    return parse_product_page(r.text)

# src/scraping.py
from typing import List, Dict
from urllib.parse import quote
from bs4 import BeautifulSoup
from .http_client import get_html

BASE = "https://www.lojamaeto.com"

def _try_urls(term: str) -> List[str]:
    q = quote(term)
    return [
        f"{BASE}/search?q={q}",          # rota real da loja
        f"{BASE}/search?type=product&q={q}",  # fallback
        f"{BASE}/search?q={q}&type=product",  # variação
        f"{BASE}/busca?q={q}",
        f"{BASE}/?s={q}",
        f"{BASE}/collections/all?q={q}",
    ]



def _extract_items_shopify(soup: BeautifulSoup) -> List[Dict]:
    items = []
    # padrões comuns de cards em Shopify themes
    for a in soup.select('a[href*="/products/"]'):
        href = a.get("href", "")
        title = (a.get("title") or a.get_text(" ", strip=True) or "").strip()
        if not href or not title:
            continue
        if href.startswith("/"):
            href = BASE + href
        items.append({"title": title, "url": href})
    # dedup por url
    seen = set()
    result = []
    for it in items:
        if it["url"] not in seen:
            seen.add(it["url"])
            result.append(it)
    return result

def _extract_items_generic(soup: BeautifulSoup) -> List[Dict]:
    items = []

    # 1) padrão mais confiável no tema atual: títulos de card são <h4> com <a>
    for a in soup.select("h4 a[href]"):
        href = a.get("href", "").strip()
        title = (a.get("title") or a.get_text(" ", strip=True) or "").strip()
        if not href or not title:
            continue
        # evita navegação e páginas internas que não são produto
        if any(seg in href.lower() for seg in ["/search", "/login", "/cadastre", "/carrinho", "/conta", "/politica"]):
            continue
        if href.startswith("/"):
            href = BASE + href
        items.append({"title": title, "url": href})

    # 2) fallback: qualquer <a> com cara de PDP (slug raiz) próximo de preço
    if not items:
        for card in soup.select("a[href]"):
            href = card.get("href", "").strip()
            text = card.get_text(" ", strip=True)[:120]
            if not href or not text:
                continue
            bad = ["/search", "/login", "/cadastre", "/contato", "/politica", "/como-comprar", "/construcao", "/iluminacao", "/material-eletrico", "/lancamentos", "/top-produtos"]
            if any(b in href.lower() for b in bad):
                continue
            if href.startswith("/"):
                href = BASE + href
            # heurística: só guarda se título tiver pelo menos 2 palavras
            if len(text.split()) >= 2:
                items.append({"title": text, "url": href})

    # dedup por url
    seen = set()
    out = []
    for it in items:
        if it["url"] not in seen:
            seen.add(it["url"])
            out.append(it)
    return out
# --- DETALHE DE PRODUTO (PDP) -----------------------------------------------
from bs4 import BeautifulSoup
import re
from .http_client import get_html
from .utils import parse_brl_to_float

SKU_HINTS = re.compile(r"\b(SKU|C[oó]d(?:igo|\.)|Refer[eê]ncia)\b", re.I)
CURRENCY = re.compile(r"R\$\s*[\d\.\,]+", re.I)
INSTALLMENT = re.compile(r"(\d{1,2})x\s+de\s+R\$\s*([\d\.\,]+)", re.I)
PIX_NEAR = re.compile(r"\bPIX\b", re.I)

def _clean_text(s):
    return re.sub(r"\s+", " ", s or "").strip()

def _text_of(el):
    if not el:
        return ""
    return _clean_text(el.get_text(" ", strip=True))

def _first_price_numbers(soup: BeautifulSoup):
    # captura o primeiro R$ que aparece em blocos de preço
    zones = []
    zones += soup.select('[class*="price"], [class*="preco"], [id*="price"], [id*="preco"]')
    zones += soup.select("body")  # fallback total
    for z in zones:
        m = CURRENCY.search(_text_of(z))
        if m:
            return parse_brl_to_float(m.group(0))
    return None

def _pix_price(soup: BeautifulSoup):
    # procura “PIX” próximo de algum valor
    for el in soup.find_all(text=PIX_NEAR):
        parent_text = _text_of(el.parent)
        m = CURRENCY.search(parent_text)
        if m:
            val = parse_brl_to_float(m.group(0))
            if val:
                return val
        # fallback: subir um nível
        p = el.parent
        if p and p.parent:
            m = CURRENCY.search(_text_of(p.parent))
            if m:
                val = parse_brl_to_float(m.group(0))
                if val:
                    return val
    return None

def _installments(soup: BeautifulSoup):
    # pega padrão "10x de R$ 19,90"
    text = _text_of(soup)
    m = INSTALLMENT.search(text)
    if m:
        count = int(m.group(1))
        value = parse_brl_to_float(m.group(2))
        return count, value
    return None, None

def _title_from_pdp(soup: BeautifulSoup):
    h1 = soup.find("h1")
    if h1 and _text_of(h1):
        return _text_of(h1)
    og = soup.find("meta", property="og:title")
    if og and og.get("content"):
        return _clean_text(og["content"])
    if soup.title and soup.title.string:
        return _clean_text(soup.title.string)
    return ""

def _sku_from_pdp(soup: BeautifulSoup):
    # tenta achar texto com “SKU”, “Código”, “Referência”
    for tag in soup.find_all(text=SKU_HINTS):
        line = _clean_text(str(tag))
        # tenta pegar número/código na mesma linha
        after = re.split(SKU_HINTS, line, maxsplit=1)[-1]
        code = re.findall(r"[A-Z0-9\-\._/]{3,}", after, flags=re.I)
        if code:
            return code[0]

    # sobe para contêiner e tenta extrair depois do label
    for label in soup.find_all(string=SKU_HINTS):
        parent = getattr(label, "parent", None)
        if parent:
            txt = _text_of(parent)
            m = re.search(r"(SKU|C[oó]d(?:igo|\.)|Refer[eê]ncia)\s*[:#-]?\s*([A-Z0-9\-\._/]{3,})", txt, re.I)
            if m:
                return m.group(2)

    # alguns temas usam data-attributes
    sku_el = soup.select_one('[itemprop="sku"], [data-sku], [id*="sku"], [class*="sku"]')
    if sku_el:
        # tenta no atributo ou no texto
        for attr in ("content", "data-sku", "value"):
            val = sku_el.get(attr)
            if val and len(val.strip()) >= 3:
                return val.strip()
        if _text_of(sku_el):
            return _text_of(sku_el)

    return None

def _tech_info(soup: BeautifulSoup):
    # tenta blocos típicos
    blocks = []
    blocks += soup.select("section, div, article")
    for b in blocks:
        text = _text_of(b)
        if re.search(r"(Informa[cç][oõ]es T[eé]cnicas|Especifica[cç][oõ]es|Descri[cç][aã]o)", text, re.I):
            # corta um pouco pra não ficar gigante
            return text[:1200]
    # fallback: primeira lista ou tabela com conteúdo
    ul = soup.find("ul")
    if ul:
        return _text_of(ul)[:1200]
    table = soup.find("table")
    if table:
        return _text_of(table)[:1200]
    return ""

def fetch_product(url: str) -> dict:
    html = get_html(url, timeout=20, max_retries=2)
    soup = BeautifulSoup(html, "lxml")

    title = _title_from_pdp(soup)
    price = _first_price_numbers(soup)
    price_pix = _pix_price(soup)
    installment_count, installment_value = _installments(soup)
    sku = _sku_from_pdp(soup)
    tech = _tech_info(soup)

    # fallback de SKU: usa slug do URL (último segmento)
    if not sku:
        try:
            slug = url.rstrip("/").split("/")[-1]
            if len(slug) >= 3:
                sku = slug
        except Exception:
            pass

    return {
        "sku": sku,
        "title": title,
        "price": price,
        "price_pix": price_pix,
        "installment_value": installment_value,
        "installment_count": installment_count,
        "tech_info": tech,
        "product_url": url,
    }



def search_listing(term: str, max_items: int = 12) -> List[Dict]:
    """
    Retorna uma lista com até max_items itens: [{title, url}]
    """
    tried_any = False
    for url in _try_urls(term):
        tried_any = True
        try:
            html = get_html(url, timeout=15, max_retries=1)
        except Exception:
            continue
        soup = BeautifulSoup(html, "lxml")
        items = _extract_items_shopify(soup)
        if not items:
            items = _extract_items_generic(soup)
        if items:
            return items[:max_items]
    if not tried_any:
        return []
    return []
