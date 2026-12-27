"""Passo 1 — Preparação dos dados com pandas.

Lê data/sales.csv, padroniza os nomes das colunas, limpa os registros e
devolve um DataFrame pronto para as métricas.
"""
import unicodedata

import pandas as pd

CAMINHO_CSV = "data/sales.csv"

# Nomes aceitos para cada coluna. Assim o projeto continua funcionando se a
# base das aulas usar, por exemplo, "order_date" em vez de "data".
ALIASES = {
    "data": ["data", "data_pedido", "order_date", "date", "data_venda"],
    "cliente": ["cliente", "customer", "customer_name", "nome_cliente"],
    "categoria": ["categoria", "category", "product_category"],
    "cidade": ["cidade", "city", "customer_city"],
    "canal": ["canal", "channel", "sales_channel"],
    "status": ["status", "order_status", "situacao"],
    "valor": [
        "valor",
        "amount",
        "total",
        "order_total",
        "preco",
        "price",
        "preco_unitario",
        "valor_unitario",
        "unit_price",
    ],
    "quantidade": ["quantidade", "quantity", "qty"],
    "receita": ["receita", "revenue", "sales", "valor_total"],
}


def _sem_acento(texto: object) -> str:
    return (
        unicodedata.normalize("NFKD", str(texto).strip().lower())
        .encode("ascii", "ignore")
        .decode("ascii")
    )


def _padronizar_colunas(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [_sem_acento(coluna).replace(" ", "_") for coluna in df.columns]

    renomear = {}
    for nome_padrao, opcoes in ALIASES.items():
        if nome_padrao in df.columns:
            continue
        for opcao in opcoes:
            if opcao in df.columns:
                renomear[opcao] = nome_padrao
                break
    return df.rename(columns=renomear)


def carregar_dados(caminho: str = CAMINHO_CSV) -> pd.DataFrame:
    # Detecta se o CSV usa ";" com vírgula decimal (padrão brasileiro)
    # ou "," com ponto decimal.
    with open(caminho, encoding="utf-8-sig") as arquivo:
        primeira_linha = arquivo.readline()

    if ";" in primeira_linha:
        df = pd.read_csv(caminho, sep=";", decimal=",", encoding="utf-8-sig")
    else:
        df = pd.read_csv(caminho, sep=",", decimal=".", encoding="utf-8-sig")

    df = _padronizar_colunas(df)

    obrigatorias = {"data", "categoria", "status"}
    faltando = obrigatorias.difference(df.columns)
    if faltando:
        raise ValueError(
            "Colunas obrigatórias não encontradas no sales.csv: "
            + ", ".join(sorted(faltando))
        )
    if "valor" not in df.columns and "receita" not in df.columns:
        raise ValueError("O sales.csv precisa ter uma coluna de valor ou receita.")

    # Datas de verdade (não texto). "mixed" aceita tanto 2026-01-05
    # quanto 05/01/2026 sem trocar dia e mês nas datas ISO.
    try:
        df["data"] = pd.to_datetime(
            df["data"], errors="coerce", format="mixed", dayfirst=True
        )
    except (TypeError, ValueError):
        df["data"] = pd.to_datetime(df["data"], errors="coerce")

    # Status padronizado: minúsculo, sem espaços e sem acento.
    # Assim "Concluído", "concluido" e " CONCLUÍDO " viram a mesma coisa.
    df["status"] = df["status"].map(_sem_acento)
    df["status"] = df["status"].replace(
        {
            "completed": "concluido",
            "complete": "concluido",
            "delivered": "concluido",
            "cancelled": "cancelado",
            "canceled": "cancelado",
        }
    )

    # Valores numéricos, mesmo se vierem como texto.
    for coluna in ["valor", "receita", "quantidade"]:
        if coluna in df.columns:
            df[coluna] = pd.to_numeric(df[coluna], errors="coerce")

    if "receita" not in df.columns:
        df["receita"] = df["valor"]
        if "quantidade" in df.columns:
            df["receita"] = df["receita"] * df["quantidade"].fillna(1)

    # Sem duplicados e sem linhas sem data/receita.
    df = df.drop_duplicates().dropna(subset=["data", "receita"])
    return df


def pedidos_concluidos(df: pd.DataFrame) -> pd.DataFrame:
    """Todas as métricas do desafio são sobre pedidos concluídos."""
    return df[df["status"] == "concluido"]
