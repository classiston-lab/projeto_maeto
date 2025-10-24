import re
import time
import random
from typing import Optional

BRL_RE = re.compile(r"R\$\s*([0-9\.\,]+)", re.IGNORECASE)
PARCELA_RE = re.compile(r"(\d+)\s*x\s*de\s*R\$\s*([0-9\.\,]+)", re.IGNORECASE)

def brl_to_float(text: str) -> Optional[float]:
    if not text:
        return None
    m = BRL_RE.search(text)
    if not m:
        raw = re.search(r"([0-9\.\,]+)", text or "")
        if not raw:
            return None
        val = raw.group(1)
    else:
        val = m.group(1)
    val = val.replace(".", "").replace(",", ".")
    try:
        return float(val)
    except ValueError:
        return None

def parse_installments(text: str):
    if not text:
        return (None, None)
    m = PARCELA_RE.search(text)
    if not m:
        return (None, None)
    count = int(m.group(1))
    value = brl_to_float(m.group(2))
    return (count, value)

def polite_sleep(min_s=0.6, max_s=1.2):
    time.sleep(random.uniform(min_s, max_s))

# src/utils.py
import re
from typing import Optional

BRL_NUM = re.compile(r"(\d{1,3}(\.\d{3})*|\d+)(,\d{2})?")

def parse_brl_to_float(text: str) -> Optional[float]:
    """
    Converte 'R$ 1.234,56' -> 1234.56
    Retorna None se não achar padrão.
    """
    if not text:
        return None
    m = BRL_NUM.search(text)
    if not m:
        return None
    val = m.group(0)
    val = val.replace(".", "").replace(",", ".")
    try:
        return float(val)
    except ValueError:
        return None
