"""Chat com chamada de ferramentas pelo OpenRouter, sem framework de agentes."""
import json
import os

from dotenv import load_dotenv
from openai import OpenAI

from src import metricas

PERIODO = {
    "categoria": {"type": "string", "description": "Categoria do produto, se a pergunta citar uma."},
    "data_inicio": {"type": "string", "description": "Início do período, AAAA-MM-DD."},
    "data_fim": {"type": "string", "description": "Fim do período, AAAA-MM-DD."},
}

FUNCOES = {
    "receita_total": "Receita total (faturamento) dos pedidos concluídos.",
    "total_pedidos": "Quantidade de pedidos concluídos (número de vendas).",
    "ticket_medio": "Ticket médio: receita dividida pelo número de pedidos concluídos.",
    "clientes_unicos": "Quantidade de clientes diferentes com pedidos concluídos.",
    "receita_media_por_cliente": "Receita média por cliente (quanto cada cliente gastou em média).",
    "taxa_cancelamento": "Percentual de pedidos cancelados.",
    "receita_por_mes": "Receita de cada mês. Use para evolução ou melhor/pior mês.",
    "top_cidades": "Cidades que mais vendem, por receita.",
}


def ferramentas():
    lista = []
    for nome, descricao in FUNCOES.items():
        parametros = dict(PERIODO)
        if nome == "top_cidades":
            parametros["limite"] = {"type": "integer", "description": "Quantas cidades (padrão 5)."}
        lista.append({"type": "function", "function": {
            "name": nome, "description": descricao,
            "parameters": {"type": "object", "properties": parametros, "required": []}}})
    return lista


def executar(df, nome, argumentos):
    if nome not in FUNCOES:
        return {"erro": f"ferramenta desconhecida: {nome}"}
    try:
        args = json.loads(argumentos or "{}")
        args = {k: v for k, v in args.items() if v not in (None, "")}
        return {"resultado": getattr(metricas, nome)(df, **args)}
    except (ValueError, TypeError, AttributeError) as erro:
        return {"erro": f"argumentos inválidos: {erro}"}


def criar_cliente():
    load_dotenv()
    chave = os.getenv("OPENROUTER_API_KEY")
    if not chave:
        raise RuntimeError("Defina OPENROUTER_API_KEY no arquivo .env")
    return OpenAI(api_key=chave, base_url="https://openrouter.ai/api/v1")


def responder(df, pergunta, cliente=None, modelo=None):
    """Devolve (resposta, chamadas de ferramenta feitas)."""
    cliente = cliente or criar_cliente()
    modelo = modelo or os.getenv("OPENROUTER_MODEL", "openrouter/free")
    categorias = ", ".join(sorted(df["categoria"].unique()))
    mensagens = [
        {"role": "system", "content": (
            "Você é o Data Pilot, assistente de vendas de uma loja. Responda em português. "
            "Nunca calcule nem invente números: use somente o que as ferramentas retornarem. "
            "Se nenhuma ferramenta responder a pergunta, diga isso. "
            f"Valores em reais. Categorias: {categorias}. Os dados são de 2025.")},
        {"role": "user", "content": pergunta},
    ]
    chamadas = []
    for _ in range(4):
        msg = cliente.chat.completions.create(model=modelo, messages=mensagens, tools=ferramentas()).choices[0].message
        if not msg.tool_calls:
            if not chamadas:
                return "Não consegui consultar os dados para essa pergunta. Tente reformular.", chamadas
            return msg.content or "O modelo não respondeu. Tente de novo.", chamadas
        mensagens.append(msg.model_dump(exclude_none=True))
        for tc in msg.tool_calls:
            saida = executar(df, tc.function.name, tc.function.arguments)
            chamadas.append({"ferramenta": tc.function.name, "argumentos": tc.function.arguments, **saida})
            mensagens.append({"role": "tool", "tool_call_id": tc.id,
                              "content": json.dumps(saida, ensure_ascii=False)})
    return "Não consegui concluir a resposta. Tente reformular.", chamadas
