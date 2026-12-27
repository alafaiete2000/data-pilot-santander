# Data Pilot — Análise Inteligente de Dados com Agentes de IA

> Projeto final do bootcamp Santander Dados com Python e IA (DIO).  
> Autor: André Lafaiete das Neves

## O que o Data Pilot faz

Painel de vendas em Python (Streamlit) com dois menus:

1. **Painel** — receita total, número de pedidos concluídos, ticket médio,
   receita por mês e filtro por categoria, com gráficos Plotly.
2. **Conversar com os dados** — você pergunta em português e um agente de IA
   (LLM via OpenRouter) escolhe sozinho qual função Python chamar para responder
   (*function calling*). Regra central: **o Python calcula, a IA só explica** —
   por isso os números não são inventados pelo modelo.

Os dados ficam em `data/sales.csv`, uma base de pedidos de e-commerce com
data, cliente, categoria, cidade, canal, status e valor. Na leitura, o pandas
padroniza os nomes das colunas e os status, converte as datas, remove
duplicados e cria a coluna de receita. Todas as métricas consideram apenas
pedidos concluídos.

## Como rodar

Pré-requisito: Python 3.10 ou superior.

No Windows (PowerShell), dentro da pasta do projeto:

```powershell
py -m pip install -r requirements.txt
Copy-Item .env.example .env
# Abra o arquivo .env e preencha OPENROUTER_API_KEY com sua chave do OpenRouter
py -m streamlit run app.py
```

No Linux ou macOS:

```bash
python3 -m pip install -r requirements.txt
cp .env.example .env
# Abra o arquivo .env e preencha OPENROUTER_API_KEY com sua chave do OpenRouter
python3 -m streamlit run app.py
```

A chave do OpenRouter fica somente no arquivo local `.env`, que está no
`.gitignore` e não deve ser enviado ao GitHub. O repositório contém apenas o
modelo `.env.example`, sem nenhuma chave real.

## Ferramentas que o modelo pode chamar

| Ferramenta | O que responde |
|---|---|
| `receita_total` | Receita dos pedidos concluídos |
| `total_pedidos` | Quantidade de pedidos concluídos |
| `ticket_medio` | Valor médio por pedido concluído |
| `clientes_unicos` | Quantos clientes compraram |
| `taxa_cancelamento` | Percentual de pedidos cancelados |
| `receita_por_categoria` | Receita agrupada por categoria |
| `receita_por_mes` | Receita agrupada por mês |
| `top_cidades` | As 5 cidades com maior receita |

## Melhoria escolhida

Foi adicionado um **gráfico das 5 cidades que mais vendem**, calculado a
partir da receita dos pedidos concluídos e respeitando o filtro de categoria
selecionado no painel. A mesma informação também virou a ferramenta
`top_cidades`, então o chat consegue responder perguntas como
“Quais são as cidades que mais vendem?” usando o cálculo feito pelo Python.

## Prints do projeto

![Painel do Data Pilot](assets/painel.png)

![Chat Conversar com os dados](assets/chat.png)

## Estrutura do projeto

```text
.
├── app.py              # Interface Streamlit (Painel e chat)
├── assets/
│   ├── painel.png      # Print do painel
│   └── chat.png        # Print do chat
├── data/
│   └── sales.csv       # Base de pedidos de e-commerce
├── src/
│   ├── dados.py        # Leitura, padronização e limpeza com pandas
│   ├── metricas.py     # Funções de cálculo chamadas pelo agente
│   └── agente.py       # OpenRouter e function calling
├── .env.example        # Modelo das variáveis de ambiente (sem chave)
├── requirements.txt
└── README.md
```

## Tecnologias

Python · pandas · Streamlit · Plotly · OpenRouter (modelo gratuito com
*function calling*)
