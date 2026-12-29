"""Limpeza do sales.csv e leitura do arquivo limpo."""
from pathlib import Path

import pandas as pd

PASTA = Path(__file__).resolve().parent.parent / "data"
BRUTO = PASTA / "sales.csv"
LIMPO = PASTA / "sales_limpo.csv"


def limpar(origem=BRUTO, destino=LIMPO) -> pd.DataFrame:
    df = pd.read_csv(origem, skipinitialspace=True, dtype=str)
    df.columns = df.columns.str.strip()
    for coluna in df.columns:
        df[coluna] = df[coluna].str.strip()
    df["status"] = df["status"].str.lower()
    # datas inválidas viram vazio (o pedido continua contando nos totais)
    df["data"] = pd.to_datetime(df["data"], format="%Y-%m-%d", errors="coerce")
    df["quantidade"] = df["quantidade"].astype(int)
    df["preco_unitario"] = df["preco_unitario"].astype(float)
    df = df.drop_duplicates(subset="pedido_id")
    df["receita"] = (df["quantidade"] * df["preco_unitario"]).round(2)
    df.to_csv(destino, sep=";", decimal=",", index=False, date_format="%Y-%m-%d")
    return carregar(destino)


def carregar(caminho=LIMPO) -> pd.DataFrame:
    if not Path(caminho).exists():
        return limpar(destino=caminho)
    return pd.read_csv(caminho, sep=";", decimal=",", parse_dates=["data"])


if __name__ == "__main__":
    print(limpar().info())
