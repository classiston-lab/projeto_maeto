from bs4 import BeautifulSoup
import re
from typing import List, Dict, Optional
from .utils import brl_to_float, parse_installments

SKU_RE = re.compile(r"\(C[oó]d\.\s*([0-9]+)\)")

def parse_listing(html: str) -> List[Dict]:
    soup = BeautifulSoup(html, "html.parser")
    items = []
    for link in soup.select("a[href]:not([href^='http']):not([href^='tel']):not([href^='mailto'])"):
        href = link.get("href")
        if not href or "search" in href or href in ("/", "#"):
            continue
        title = link.get_text(strip=True)
        block = link.find_parent()
        text_blob = " ".join(block.get_text(" ", strip=True).split()) if block else ""
        if "R$" in text_blob and len(title) >= 4:
            pix_text = text_blob if ("pix" in text_blob.lower()) else None
            m_price = re.search(r"R\$\s*[0-9\.\,]+", text_blob)
            price_text = m_price.group(0) if m_price else None
            m_parc = re.search(r"\d+\s*x\s*de\s*R\$\s*[0-9\.\,]+", text_blob, flags=re.IGNORECASE)
            installment_text = m_parc.group(0) if m_parc else None
            url = href if href.startswith("http") else ("/" + href.lstrip("/"))
            items.append({
                "title": title,
                "url": url,
                "price_text": price_text,
                "pix_text": pix_text,
                "installment_text": installment_text,
            })
    seen = set()
    unique = []
    for it in items:
        if it["url"] in seen:
            continue
        seen.add(it["url"])
        unique.append(it)
    return unique

def extract_sku(text: str) -> Optional[str]:
    m = SKU_RE.search(text or "")
    return m.group(1) if m else None

def parse_product_page(html: str) -> Dict:
    soup = BeautifulSoup(html, "html.parser")
    title_el = soup.find(["h1", "h2"])
    title_text = title_el.get_text(" ", strip=True) if title_el else ""
    sku = extract_sku(title_text)

    page_text = soup.get_text(" ", strip=True)
    pix_price = brl_to_float(page_text)  # may be same as price; below we try to isolate better
    price = brl_to_float(page_text)
    count, value = parse_installments(page_text)

    tech_header = None
    for h in soup.find_all(["h3","h4","h2"]):
        if "Informações Técnicas" in h.get_text():
            tech_header = h
            break
    tech_info_raw = None
    if tech_header:
        texts = []
        for sib in tech_header.next_siblings:
            if getattr(sib, "name", None) in ("h2","h3","h4"):
                break
            texts.append(getattr(sib, "get_text", lambda *a, **k: str(sib))(" ", strip=True))
        tech_info_raw = " ".join([t for t in texts if t]).strip() or None

    return {
        "sku": sku,
        "title": title_text,
        "price": price,
        "pix_price": pix_price,
        "installment_count": count,
        "installment_value": value,
        "tech_info_raw": tech_info_raw,
    }
