import pandas as pd
import plotly.express as px
import streamlit as st

from src import agente, dados, metricas

st.set_page_config(page_title="Data Pilot", page_icon="📊", layout="wide")


@st.cache_data
def carregar():
    return dados.limpar()


def reais(valor):
    return "R$ " + f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


df = carregar()
menu = st.sidebar.radio("Menu", ["Painel", "Conversa com os dados"])

if menu == "Painel":
    st.title("Data Pilot - Painel de vendas")
    escolha = st.selectbox("Categoria", ["Todas"] + sorted(df["categoria"].unique()))
    f = {} if escolha == "Todas" else {"categoria": escolha}

    c1, c2, c3 = st.columns(3)
    c1.metric("Receita total", reais(metricas.receita_total(df, **f)))
    c2.metric("Pedidos concluídos", metricas.total_pedidos(df, **f))
    c3.metric("Ticket médio", reais(metricas.ticket_medio(df, **f)))
    c4, c5, c6 = st.columns(3)
    c4.metric("Clientes únicos", metricas.clientes_unicos(df, **f))
    c5.metric("Receita média por cliente", reais(metricas.receita_media_por_cliente(df, **f)))
    c6.metric("Taxa de cancelamento", f"{metricas.taxa_cancelamento(df, **f):.1f}%".replace(".", ","))

    meses = pd.DataFrame(metricas.receita_por_mes(df, **f).items(), columns=["Mês", "Receita"])
    grafico = px.bar(meses, x="Mês", y="Receita", title="Receita por mês")
    grafico.update_xaxes(type="category")
    st.plotly_chart(grafico)

    cidades = pd.DataFrame(metricas.top_cidades(df, **f).items(), columns=["Cidade", "Receita"])
    st.plotly_chart(px.bar(cidades, x="Receita", y="Cidade", orientation="h",
                           title="Top 5 cidades").update_yaxes(autorange="reversed"))
else:
    st.title("Conversa com os dados")
    st.caption("O Python calcula, a IA só explica.")
    historico = st.session_state.setdefault("historico", [])
    for autor, texto in historico:
        st.chat_message(autor).text(texto)

    pergunta = st.chat_input("Ex.: qual foi a receita de Móveis no segundo semestre?")
    if pergunta:
        st.chat_message("user").text(pergunta)
        try:
            with st.spinner("Consultando os dados..."):
                resposta, chamadas = agente.responder(df, pergunta)
        except Exception as erro:  # modelo gratuito falha às vezes
            st.error(f"Não foi possível responder agora: {erro}")
        else:
            with st.chat_message("assistant"):
                st.text(resposta)
                with st.expander("Ferramentas usadas"):
                    st.json(chamadas)
            historico += [("user", pergunta), ("assistant", resposta)]
