"""Uma função por pergunta de negócio. O Python calcula, a IA só explica."""
import pandas as pd


def filtrar(df, categoria=None, data_inicio=None, data_fim=None):
    if categoria:
        df = df[df["categoria"].str.casefold() == categoria.strip().casefold()]
    if data_inicio:
        df = df[df["data"] >= pd.to_datetime(data_inicio)]
    if data_fim:
        df = df[df["data"] <= pd.to_datetime(data_fim)]
    return df


def concluidos(df, **filtros):
    df = filtrar(df, **filtros)
    return df[df["status"] == "concluido"]


def receita_total(df, **filtros):
    return round(float(concluidos(df, **filtros)["receita"].sum()), 2)


def total_pedidos(df, **filtros):
    return int(concluidos(df, **filtros)["pedido_id"].nunique())


def ticket_medio(df, **filtros):
    pedidos = total_pedidos(df, **filtros)
    return round(receita_total(df, **filtros) / pedidos, 2) if pedidos else 0.0


def clientes_unicos(df, **filtros):
    return int(concluidos(df, **filtros)["cliente_id"].nunique())


def receita_media_por_cliente(df, **filtros):
    clientes = clientes_unicos(df, **filtros)
    return round(receita_total(df, **filtros) / clientes, 2) if clientes else 0.0


def taxa_cancelamento(df, **filtros):
    """Percentual de pedidos cancelados sobre todos os pedidos."""
    df = filtrar(df, **filtros)
    return round(float((df["status"] == "cancelado").mean() * 100), 2) if len(df) else 0.0


def receita_por_mes(df, **filtros):
    base = concluidos(df, **filtros).dropna(subset=["data"])
    serie = base.groupby(base["data"].dt.strftime("%Y-%m"))["receita"].sum().round(2)
    return {mes: float(v) for mes, v in serie.items()}


def top_cidades(df, limite=5, **filtros):
    serie = concluidos(df, **filtros).groupby("cidade")["receita"].sum()
    return {c: float(v) for c, v in serie.sort_values(ascending=False).head(int(limite)).round(2).items()}
