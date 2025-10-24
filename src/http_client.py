# src/http_client.py
import time
import requests

DEFAULT_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/119.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8",
    "Connection": "close",
}

def get_html(url: str, timeout: int = 15, max_retries: int = 2) -> str:
    last_exc = None
    for attempt in range(max_retries + 1):
        try:
            resp = requests.get(url, headers=DEFAULT_HEADERS, timeout=timeout)
            resp.raise_for_status()
            # alguns servidores mandam gzip/deflate — requests já trata
            return resp.text
        except Exception as exc:
            last_exc = exc
            if attempt < max_retries:
                time.sleep(1.2 * (attempt + 1))
            else:
                raise last_exc
