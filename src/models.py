from dataclasses import dataclass
from typing import Optional

@dataclass
class Product:
    sku: str
    title: str
    price: Optional[float]
    pix_price: Optional[float]
    installment_value: Optional[float]
    installment_count: Optional[int]
    tech_info_raw: Optional[str]
    product_url: str
    last_seen: str
