"""Passo 3 — Painel Streamlit do Data Pilot (2 menus).

Rodar com:  streamlit run app.py
"""
import plotly.express as px
import streamlit as st

from src.agente import perguntar
from src.dados import carregar_dados
from src.metricas import (
    receita_por_mes,
    receita_total,
    ticket_medio,
    top_cidades,
    total_pedidos,
)


def formatar_moeda(valor: float) -> str:
    """Formata 1234.5 como R$ 1.234,50."""
    texto = f"{valor:,.2f}"
    texto = texto.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


st.set_page_config(page_title="Data Pilot", layout="wide")
st.title("🚀 Data Pilot — Análise Inteligente de Vendas")

try:
    df = carregar_dados()
except Exception as erro:
    st.error(f"Não consegui carregar data/sales.csv: {erro}")
    st.stop()

menu = st.sidebar.radio("Menu", ["Painel", "Conversar com os dados"])

if menu == "Painel":
    categorias = ["Todas"] + sorted(df["categoria"].dropna().unique().tolist())
    categoria = st.selectbox("Categoria", categorias)
    filtrado = df if categoria == "Todas" else df[df["categoria"] == categoria]

    col1, col2, col3 = st.columns(3)
    col1.metric("Receita total", formatar_moeda(receita_total(filtrado)))
    col2.metric("Pedidos concluídos", total_pedidos(filtrado))
    col3.metric("Ticket médio", formatar_moeda(ticket_medio(filtrado)))

    por_mes = receita_por_mes(filtrado)
    fig_mes = px.bar(
        x=list(por_mes.keys()),
        y=list(por_mes.values()),
        labels={"x": "Mês", "y": "Receita (R$)"},
        title="Receita por mês",
    )
    st.plotly_chart(fig_mes, use_container_width=True)

    # Melhoria escolhida: gráfico das 5 cidades que mais vendem.
    cidades = top_cidades(filtrado)
    if cidades:
        fig_cidades = px.bar(
            x=list(cidades.values()),
            y=list(cidades.keys()),
            orientation="h",
            labels={"x": "Receita (R$)", "y": "Cidade"},
            title="Top 5 cidades por receita",
        )
        fig_cidades.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig_cidades, use_container_width=True)

else:
    st.subheader("Pergunte em português")
    st.caption(
        "Ex.: Qual foi a receita total? Qual categoria vende mais? "
        "Quais são as cidades que mais vendem?"
    )
    pergunta = st.text_input("Sua pergunta")
    if st.button("Perguntar") and pergunta:
        with st.spinner("Consultando os dados..."):
            try:
                st.write(perguntar(df, pergunta))
            except Exception as erro:
                st.error(f"Não consegui responder: {erro}")
