"""Passos 4 e 5 — Conversar com o LLM (OpenRouter) usando function calling.

O modelo recebe a lista de ferramentas, escolhe qual chamar,
o Python executa a função e o modelo explica o resultado.
"""
import json
import os

import requests
from dotenv import load_dotenv

from src.metricas import FERRAMENTAS

load_dotenv()

API_URL = "https://openrouter.ai/api/v1/chat/completions"

# Descrição das ferramentas para o modelo (nome, descrição, parâmetros)
ESQUEMA_FERRAMENTAS = [
    {
        "type": "function",
        "function": {
            "name": nome,
            "description": descricao,
            "parameters": {"type": "object", "properties": {}},
        },
    }
    for nome, descricao in [
        ("receita_total", "Receita total dos pedidos concluídos, em reais"),
        ("total_pedidos", "Quantidade de pedidos concluídos"),
        ("ticket_medio", "Valor médio por pedido concluído, em reais"),
        ("clientes_unicos", "Quantidade de clientes únicos que compraram"),
        ("taxa_cancelamento", "Percentual de pedidos cancelados"),
        ("receita_por_categoria", "Receita agrupada por categoria de produto"),
        ("receita_por_mes", "Receita agrupada por mês"),
        ("top_cidades", "As 5 cidades com maior receita de pedidos concluídos"),
    ]
]


def _chamar_modelo(mensagens: list) -> dict:
    chave = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not chave or chave == "sua_chave_aqui":
        raise RuntimeError(
            "Falta a chave do OpenRouter: copie .env.example para .env "
            "e preencha OPENROUTER_API_KEY."
        )
    resposta = requests.post(
        API_URL,
        headers={
            "Authorization": f"Bearer {chave}",
            "Content-Type": "application/json",
        },
        json={
            "model": os.getenv("OPENROUTER_MODEL", "openrouter/free"),
            "messages": mensagens,
            "tools": ESQUEMA_FERRAMENTAS,
        },
        timeout=60,
    )
    resposta.raise_for_status()
    return resposta.json()["choices"][0]["message"]


def perguntar(df, pergunta: str) -> str:
    mensagens = [
        {
            "role": "system",
            "content": (
                "Você é o Data Pilot, assistente de análise de vendas. "
                "Use as ferramentas para obter os números e responda em português. "
                "Nunca invente valores: só use o que as ferramentas retornarem."
            ),
        },
        {"role": "user", "content": pergunta},
    ]

    # O modelo pode pedir uma ou mais ferramentas; o Python executa todas
    # e só então chama o modelo de novo para explicar os resultados.
    for _ in range(3):
        mensagem = _chamar_modelo(mensagens)
        chamadas = mensagem.get("tool_calls") or []
        if not chamadas:
            return mensagem.get("content") or (
                "Não consegui responder agora. Tente de novo."
            )
        mensagens.append(mensagem)
        for chamada in chamadas:
            nome = chamada["function"]["name"]
            funcao = FERRAMENTAS.get(nome)
            resultado = (
                funcao(df) if funcao else f"Ferramenta desconhecida: {nome}"
            )
            mensagens.append(
                {
                    "role": "tool",
                    "tool_call_id": chamada["id"],
                    "content": json.dumps(resultado, ensure_ascii=False),
                }
            )

    return "Não consegui responder agora. Tente de novo."
