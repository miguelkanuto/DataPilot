# Data Pilot

Painel de vendas em Python que também conversa: você pergunta em português e um agente de IA responde com métricas calculadas pelo código. **O Python calcula, a IA só explica.**

![Painel](prints/painel.png)

## Dados
`data/sales.csv` é uma amostra de 30 pedidos de uma loja (2025), transcrita da tela das aulas do desafio da DIO e compartilhada por um colega, porque o arquivo original não foi disponibilizado. Os resultados valem só para essa amostra.

A limpeza (`src/dados.py`) remove espaços, padroniza o status, trata a data inválida, remove duplicados por `pedido_id`, cria a coluna `receita` e salva `data/sales_limpo.csv` com `;` como separador e vírgula decimal.

## Como rodar
```bash
python -m venv .venv
.venv\Scripts\activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env        # Linux/macOS: cp .env.example .env
streamlit run app.py
```
No `.env`, coloque sua chave do [OpenRouter](https://openrouter.ai) em `OPENROUTER_API_KEY`. O painel funciona sem a chave; o chat precisa dela.

## Ferramentas do chat
Todas aceitam, opcionalmente, categoria e período (`data_inicio`, `data_fim`).

| Ferramenta | Responde |
|---|---|
| `receita_total` | Faturamento |
| `total_pedidos` | Número de pedidos concluídos |
| `ticket_medio` | Receita por pedido |
| `clientes_unicos` | Clientes diferentes |
| `receita_media_por_cliente` | Receita por cliente |
| `taxa_cancelamento` | Percentual de pedidos cancelados |
| `receita_por_mes` | Evolução mensal |
| `top_cidades` | Cidades que mais vendem |

As métricas consideram pedidos concluídos, exceto a taxa de cancelamento, que usa todos.

## Melhorias
- Métrica nova: receita média por cliente.
- Gráfico novo: cinco cidades que mais vendem.
- Intenções novas no chat, com filtro por período e categoria.
- README com print do painel.
