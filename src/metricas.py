"""Passo 2 — Uma função por pergunta de negócio.

Estas são as funções que o agente de IA vai chamar (function calling).
Regra central do desafio: o Python calcula, a IA só explica.
"""
import pandas as pd

from src.dados import pedidos_concluidos


def receita_total(df: pd.DataFrame) -> float:
    return float(pedidos_concluidos(df)["receita"].sum())


def total_pedidos(df: pd.DataFrame) -> int:
    return int(len(pedidos_concluidos(df)))


def ticket_medio(df: pd.DataFrame) -> float:
    concluidos = pedidos_concluidos(df)
    if concluidos.empty:
        return 0.0
    return float(concluidos["receita"].mean())


def clientes_unicos(df: pd.DataFrame) -> int:
    if "cliente" not in df.columns:
        return 0
    return int(pedidos_concluidos(df)["cliente"].nunique())


def taxa_cancelamento(df: pd.DataFrame) -> float:
    if df.empty:
        return 0.0
    cancelados = (df["status"] == "cancelado").sum()
    return float(cancelados / len(df) * 100)


def receita_por_categoria(df: pd.DataFrame) -> dict:
    serie = (
        pedidos_concluidos(df)
        .groupby("categoria")["receita"]
        .sum()
        .sort_values(ascending=False)
    )
    return {str(k): float(v) for k, v in serie.items()}


def top_cidades(df: pd.DataFrame) -> dict:
    """Melhoria do projeto: as 5 cidades com maior receita concluída."""
    if "cidade" not in df.columns:
        return {}
    serie = (
        pedidos_concluidos(df)
        .groupby("cidade")["receita"]
        .sum()
        .nlargest(5)
        .sort_values(ascending=False)
    )
    return {str(k): float(v) for k, v in serie.items()}


def receita_por_mes(df: pd.DataFrame) -> dict:
    concluidos = pedidos_concluidos(df).copy()
    concluidos["mes"] = concluidos["data"].dt.to_period("M").astype(str)
    serie = concluidos.groupby("mes")["receita"].sum().sort_index()
    return {str(k): float(v) for k, v in serie.items()}


# Registro das ferramentas: nome -> função (usado pelo agente)
FERRAMENTAS = {
    "receita_total": receita_total,
    "total_pedidos": total_pedidos,
    "ticket_medio": ticket_medio,
    "clientes_unicos": clientes_unicos,
    "taxa_cancelamento": taxa_cancelamento,
    "receita_por_categoria": receita_por_categoria,
    "receita_por_mes": receita_por_mes,
    "top_cidades": top_cidades,
}
