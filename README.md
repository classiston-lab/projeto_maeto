# Maeto Scraper (Python + SQLite3)

Aplicação CLI que busca produtos na Loja Maeto, extrai dados-chave e persiste/atualiza um banco SQLite3 por SKU com upsert.

## Stack
- Python 3.11+
- requests, beautifulsoup4, tenacity
- sqlite3 (stdlib)

## Estrutura
```
maeto-scraper/
├─ src/
│  ├─ app.py            # CLI (entrada principal)
│  ├─ scraping.py       # HTTP + parsing de páginas
│  ├─ parsers.py        # Funções puras de extração
│  ├─ db.py             # Conexão/Upsert (SQLite)
│  ├─ models.py         # Dataclass Product
│  └─ utils.py          # helpers (moeda, parcelas, backoff)
├─ create_database.py   # cria/valida o schema SQLite
├─ requirements.txt
├─ README.md
└─ .gitignore           # ignora *.db
```

## Campos extraídos por produto
- SKU (PK)
- Título
- Preço (cartão)
- Preço no PIX
- Valor da parcela
- Número de parcelas
- Informações Técnicas (texto consolidado)
- URL do produto
- last_seen (timestamp ISO-8601 da coleta)

> Se o SKU já existir, os dados são **atualizados** (upsert por `ON CONFLICT` em `src/db.py`).

## Como rodar (passo a passo)

1) (Opcional) Crie e ative um ambiente virtual:
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate
```

2) Instale dependências:
```bash
pip install -r requirements.txt
```

3) Gere/valide o banco SQLite (o arquivo **não** deve ir para o repositório):
```bash
python create_database.py
```

4) Execute a busca (via CLI):
```bash
# Com argumentos
python -m src.app lampada

# Sem argumentos (prompt)
python -m src.app
Digite o termo de busca: lampada
```

A aplicação faz a busca paginada (até 5 páginas por padrão), entra em cada produto para capturar o **SKU** e as **Informações Técnicas** e salva/atualiza o registro.

## Notas
- Respeite limites de carga do site (o código inclui `polite_sleep`).
- Ajuste a paginação conforme a necessidade.
- O parser foi desenhado para aguentar variações de HTML; ideal rodar testes de parsing com snapshots em produção.
