from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from pathlib import Path
from pydantic import BaseModel

import math
import re
import unicodedata

from consultas import (
    buscar_produtos,
    buscar_produto_por_id,
    buscar_historico_vendas,
    buscar_historico_por_produto,
    cadastrar_produto,
    editar_produto,
    buscar_produto_completo,
    registrar_venda,
    registrar_entrada_estoque,
    buscar_resumo_financeiro_hoje,
    buscar_resumo_financeiro_mes
)

from servico_previsao import gerar_previsao_produto


# -------------------------------------------------
# CONFIGURAÇÃO
# -------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

app = FastAPI(
    title="Assistente de Demanda Amazonas"
)

app.mount(
    "/static",
    StaticFiles(directory=str(FRONTEND_DIR)),
    name="static"
)


# -------------------------------------------------
# MODELOS DE DADOS
# -------------------------------------------------

class ProdutoCadastro(BaseModel):
    nome: str
    categoria: str
    preco_venda: float
    custo_unitario: float
    estoque_atual: int
    estoque_minimo: int


class VendaCadastro(BaseModel):
    produto_id: int
    quantidade: int


class EntradaEstoqueCadastro(BaseModel):
    produto_id: int
    quantidade: int


class PerguntaAssistente(BaseModel):
    pergunta: str


# -------------------------------------------------
# DASHBOARD / API
# -------------------------------------------------

@app.get("/dashboard")
def abrir_dashboard():

    return FileResponse(
        FRONTEND_DIR / "index.html"
    )


@app.get("/")
def inicio():

    return {
        "mensagem":
            "API do Assistente de Demanda funcionando"
    }


# -------------------------------------------------
# PRODUTOS
# -------------------------------------------------

@app.get("/produtos")
def listar_produtos():

    produtos = buscar_produtos()

    lista_produtos = []

    for produto in produtos:

        lista_produtos.append({
            "id": produto[0],
            "nome": produto[1],
            "estoque_atual": produto[2]
        })

    return lista_produtos


@app.get("/produtos/{produto_id}")
def consultar_produto(produto_id: int):

    produto = buscar_produto_por_id(
        produto_id
    )

    if produto is None:

        return {
            "mensagem":
                "Produto não encontrado"
        }

    return {
        "id": produto[0],
        "nome": produto[1],
        "estoque_atual": produto[2],
        "estoque_minimo": produto[3]
    }


@app.get("/produtos/{produto_id}/completo")
def consultar_produto_completo(
    produto_id: int
):

    produto = buscar_produto_completo(
        produto_id
    )

    if produto is None:

        return {
            "mensagem":
                "Produto não encontrado"
        }

    return {
        "id": produto[0],
        "nome": produto[1],
        "categoria": produto[2],
        "preco_venda": produto[3],
        "custo_unitario": produto[4],
        "estoque_atual": produto[5],
        "estoque_minimo": produto[6]
    }


@app.post("/produtos")
def criar_produto(
    produto: ProdutoCadastro
):

    novo_id = cadastrar_produto(
        produto.nome,
        produto.categoria,
        produto.preco_venda,
        produto.custo_unitario,
        produto.estoque_atual,
        produto.estoque_minimo
    )

    return {
        "mensagem":
            "Produto cadastrado com sucesso",
        "produto_id":
            novo_id
    }


@app.put("/produtos/{produto_id}")
def atualizar_produto(
    produto_id: int,
    produto: ProdutoCadastro
):

    linhas_alteradas = editar_produto(
        produto_id,
        produto.nome,
        produto.categoria,
        produto.preco_venda,
        produto.custo_unitario,
        produto.estoque_atual,
        produto.estoque_minimo
    )

    if linhas_alteradas == 0:

        return {
            "mensagem":
                "Produto não encontrado"
        }

    return {
        "mensagem":
            "Produto atualizado com sucesso",
        "produto_id":
            produto_id
    }


# -------------------------------------------------
# VENDAS
# -------------------------------------------------

@app.get("/vendas/historico")
def listar_historico_vendas():

    historico = buscar_historico_vendas()

    lista_vendas = []

    for venda in historico:

        lista_vendas.append({
            "data": venda[0],
            "produto_id": venda[1],
            "produto": venda[2],
            "quantidade_vendida": venda[3],
            "faturamento": venda[4]
        })

    return lista_vendas


@app.get("/vendas/historico/{produto_id}")
def listar_historico_produto(
    produto_id: int
):

    historico = buscar_historico_por_produto(
        produto_id
    )

    lista_vendas = []

    for venda in historico:

        lista_vendas.append({
            "data": venda[0],
            "produto_id": venda[1],
            "produto": venda[2],
            "quantidade_vendida": venda[3],
            "faturamento": venda[4]
        })

    return lista_vendas


@app.post("/vendas")
def criar_venda(
    venda: VendaCadastro
):

    try:

        resultado = registrar_venda(
            venda.produto_id,
            venda.quantidade
        )

        return {
            "mensagem":
                "Venda registrada com sucesso",
            **resultado
        }

    except ValueError as erro:

        raise HTTPException(
            status_code=400,
            detail=str(erro)
        )


# -------------------------------------------------
# ESTOQUE
# -------------------------------------------------

@app.get("/estoque/{produto_id}")
def analisar_estoque(
    produto_id: int
):

    produto = buscar_produto_por_id(
        produto_id
    )

    if produto is None:

        return {
            "mensagem":
                "Produto não encontrado"
        }

    (
        produto_id,
        nome,
        estoque_atual,
        estoque_minimo
    ) = produto


    if estoque_atual <= estoque_minimo:

        status = "Estoque baixo"

    else:

        status = "Estoque normal"


    return {
        "produto_id": produto_id,
        "produto": nome,
        "estoque_atual": estoque_atual,
        "estoque_minimo": estoque_minimo,
        "status": status
    }


@app.post("/estoque/entrada")
def adicionar_estoque(
    entrada: EntradaEstoqueCadastro
):

    try:

        resultado = registrar_entrada_estoque(
            entrada.produto_id,
            entrada.quantidade
        )

        return {
            "mensagem":
                "Entrada de estoque registrada com sucesso",
            **resultado
        }

    except ValueError as erro:

        raise HTTPException(
            status_code=400,
            detail=str(erro)
        )


# -------------------------------------------------
# PREVISÃO
# -------------------------------------------------

@app.get("/previsao/{produto_id}")
def consultar_previsao(
    produto_id: int
):

    resultado = gerar_previsao_produto(
        produto_id
    )


    if (
        "erro" not in resultado
        and
        "demanda_prevista" in resultado
    ):

        resultado = resultado.copy()

        resultado["demanda_prevista"] = (
            math.floor(
                float(
                    resultado[
                        "demanda_prevista"
                    ]
                ) + 0.5
            )
        )


    return resultado


# -------------------------------------------------
# FUNÇÕES AUXILIARES DO ASSISTENTE
# -------------------------------------------------

def normalizar_texto(texto):

    texto = texto.lower()

    texto = unicodedata.normalize(
        "NFD",
        texto
    )

    texto = "".join(
        caractere
        for caractere in texto
        if unicodedata.category(
            caractere
        ) != "Mn"
    )

    return texto


def formatar_moeda(valor):

    valor_formatado = (
        f"{float(valor):,.2f}"
    )

    valor_formatado = (
        valor_formatado
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )

    return f"R$ {valor_formatado}"


def encontrar_produto_na_pergunta(
    pergunta
):

    produtos = buscar_produtos()

    pergunta_normalizada = (
        normalizar_texto(pergunta)
    )

    palavras_pergunta = set(
        re.findall(
            r"\b[\w]+\b",
            pergunta_normalizada
        )
    )


    # Primeiro tenta encontrar
    # o nome completo
    for produto in produtos:

        nome_normalizado = normalizar_texto(
            produto[1]
        )

        if (
            nome_normalizado
            in pergunta_normalizada
        ):

            return produto


    # Depois procura partes do nome
    melhor_produto = None
    melhor_pontuacao = 0


    for produto in produtos:

        nome_normalizado = normalizar_texto(
            produto[1]
        )

        palavras_produto = re.findall(
            r"\b[\w]+\b",
            nome_normalizado
        )

        pontuacao = 0


        for palavra in palavras_produto:

            if (
                len(palavra) >= 4
                and
                palavra in palavras_pergunta
            ):

                pontuacao += 1


        if pontuacao > melhor_pontuacao:

            melhor_pontuacao = pontuacao
            melhor_produto = produto


    return melhor_produto


# -------------------------------------------------
# ASSISTENTE
# -------------------------------------------------

def responder_assistente(pergunta):

    pergunta_normalizada = (
        normalizar_texto(pergunta)
    )


    # -------------------------------------------------
    # FINANCEIRO - LUCRO DE HOJE
    # -------------------------------------------------

    if (
        "lucro hoje" in pergunta_normalizada
        or
        "lucro de hoje" in pergunta_normalizada
        or
        "lucro do dia" in pergunta_normalizada
        or
        "lucro total hoje" in pergunta_normalizada
        or
        "lucro total do dia" in pergunta_normalizada
    ):

        resumo = (
            buscar_resumo_financeiro_hoje()
        )


        return (
            f"Hoje foram vendidas "
            f"{resumo['quantidade_vendida']} unidades. "
            f"O faturamento foi de "
            f"{formatar_moeda(resumo['faturamento'])}, "
            f"com custo estimado de "
            f"{formatar_moeda(resumo['custo_estimado'])}. "
            f"O lucro bruto estimado de hoje é "
            f"{formatar_moeda(resumo['lucro_bruto_estimado'])}."
        )


    # -------------------------------------------------
    # FINANCEIRO - LUCRO DO MÊS
    # -------------------------------------------------

    if (
        "lucro do mes" in pergunta_normalizada
        or
        "lucro deste mes" in pergunta_normalizada
        or
        "lucro este mes" in pergunta_normalizada
        or
        "lucro mensal" in pergunta_normalizada
        or
        "lucro no mes" in pergunta_normalizada
    ):

        resumo = (
            buscar_resumo_financeiro_mes()
        )


        return (
            f"Neste mês foram vendidas "
            f"{resumo['quantidade_vendida']} unidades. "
            f"O faturamento acumulado é de "
            f"{formatar_moeda(resumo['faturamento'])}, "
            f"com custo estimado de "
            f"{formatar_moeda(resumo['custo_estimado'])}. "
            f"O lucro bruto estimado do mês é "
            f"{formatar_moeda(resumo['lucro_bruto_estimado'])}."
        )


    # -------------------------------------------------
    # FINANCEIRO - FATURAMENTO DE HOJE
    # -------------------------------------------------

    if (
        "quanto vendi hoje"
        in pergunta_normalizada
        or
        "faturamento hoje"
        in pergunta_normalizada
        or
        "faturamento de hoje"
        in pergunta_normalizada
        or
        "vendas de hoje"
        in pergunta_normalizada
        or
        "total vendido hoje"
        in pergunta_normalizada
    ):

        resumo = (
            buscar_resumo_financeiro_hoje()
        )


        return (
            f"Hoje foram vendidas "
            f"{resumo['quantidade_vendida']} unidades, "
            f"gerando um faturamento de "
            f"{formatar_moeda(resumo['faturamento'])}."
        )


    # -------------------------------------------------
    # FINANCEIRO - FATURAMENTO DO MÊS
    # -------------------------------------------------

    if (
        "quanto vendi este mes"
        in pergunta_normalizada
        or
        "quanto vendi no mes"
        in pergunta_normalizada
        or
        "faturamento do mes"
        in pergunta_normalizada
        or
        "faturamento deste mes"
        in pergunta_normalizada
        or
        "faturamento este mes"
        in pergunta_normalizada
        or
        "faturamento mensal"
        in pergunta_normalizada
        or
        "vendas do mes"
        in pergunta_normalizada
        or
        "vendas mensais"
        in pergunta_normalizada
        or
        "total vendido no mes"
        in pergunta_normalizada
    ):

        resumo = (
            buscar_resumo_financeiro_mes()
        )


        return (
            f"Neste mês foram vendidas "
            f"{resumo['quantidade_vendida']} unidades, "
            f"com faturamento acumulado de "
            f"{formatar_moeda(resumo['faturamento'])}."
        )


    # -------------------------------------------------
    # PRODUTOS COM ESTOQUE BAIXO
    # -------------------------------------------------

    if (
        "estoque baixo"
        in pergunta_normalizada
        or
        "estoque minimo"
        in pergunta_normalizada
    ):

        produtos = buscar_produtos()

        produtos_baixos = []


        for produto in produtos:

            dados = buscar_produto_por_id(
                produto[0]
            )

            if dados is None:
                continue


            if dados[2] <= dados[3]:

                produtos_baixos.append(
                    f"{dados[1]} "
                    f"({dados[2]} unidades)"
                )


        if not produtos_baixos:

            return (
                "No momento, nenhum produto "
                "está com estoque abaixo ou "
                "igual ao estoque mínimo."
            )


        return (
            "Produtos com estoque baixo: "
            +
            ", ".join(produtos_baixos)
            +
            "."
        )


    # -------------------------------------------------
    # PRODUTO MAIS VENDIDO
    # -------------------------------------------------

    if (
        "mais vendido"
        in pergunta_normalizada
        or
        "vendeu mais"
        in pergunta_normalizada
    ):

        historico = buscar_historico_vendas()


        if not historico:

            return (
                "Ainda não existem vendas "
                "registradas."
            )


        totais = {}


        for venda in historico:

            nome = venda[2]
            quantidade = venda[3]

            totais[nome] = (
                totais.get(
                    nome,
                    0
                )
                + quantidade
            )


        produto_mais_vendido = max(
            totais,
            key=totais.get
        )


        quantidade = totais[
            produto_mais_vendido
        ]


        return (
            f"O produto com maior volume "
            f"de vendas é "
            f"{produto_mais_vendido}, "
            f"com {quantidade} unidades "
            f"vendidas no histórico disponível."
        )


    # -------------------------------------------------
    # TOTAL HISTÓRICO DE VENDAS
    # -------------------------------------------------

    if (
        "total de vendas"
        in pergunta_normalizada
        or
        "faturamento total"
        in pergunta_normalizada
    ):

        historico = (
            buscar_historico_vendas()
        )


        if not historico:

            return (
                "Ainda não existem vendas "
                "registradas."
            )


        quantidade_total = 0
        faturamento_total = 0


        for venda in historico:

            quantidade_total += venda[3]

            faturamento_total += float(
                venda[4]
            )


        return (
            f"No histórico disponível foram "
            f"vendidas {quantidade_total} "
            f"unidades, com faturamento "
            f"total de "
            f"{formatar_moeda(faturamento_total)}."
        )


    # -------------------------------------------------
    # IDENTIFICA PRODUTO
    # -------------------------------------------------

    produto = encontrar_produto_na_pergunta(
        pergunta
    )


    # -------------------------------------------------
    # PREÇO DE VENDA
    # -------------------------------------------------

    if (
        "preco" in pergunta_normalizada
        or
        "quanto custa" in pergunta_normalizada
        or
        "valor de venda" in pergunta_normalizada
    ):

        if produto is None:

            return (
                "Informe o nome do produto "
                "para consultar o preço."
            )


        dados = buscar_produto_completo(
            produto[0]
        )


        return (
            f"O preço de venda de "
            f"{dados[1]} é "
            f"{formatar_moeda(dados[3])}."
        )


    # -------------------------------------------------
    # CUSTO DO PRODUTO
    # -------------------------------------------------

    if (
        "custo" in pergunta_normalizada
        or
        "quanto pago pelo" in pergunta_normalizada
        or
        "quanto pago por" in pergunta_normalizada
    ):

        if produto is None:

            return (
                "Informe o nome do produto "
                "para consultar o custo."
            )


        dados = buscar_produto_completo(
            produto[0]
        )


        return (
            f"O custo unitário cadastrado de "
            f"{dados[1]} é "
            f"{formatar_moeda(dados[4])}."
        )


    # -------------------------------------------------
    # PREVISÃO
    # -------------------------------------------------

    if (
        "previsao"
        in pergunta_normalizada
        or
        "demanda"
        in pergunta_normalizada
    ):

        if produto is None:

            return (
                "Informe o nome do produto "
                "para consultar a previsão."
            )


        resultado = gerar_previsao_produto(
            produto[0]
        )


        if "erro" in resultado:

            return (
                f"Não foi possível gerar a "
                f"previsão de {produto[1]}. "
                f"{resultado['erro']}"
            )


        demanda_exibicao = math.floor(
            float(
                resultado[
                    "demanda_prevista"
                ]
            ) + 0.5
        )


        return (
            f"A demanda prevista para "
            f"{produto[1]} é de aproximadamente "
            f"{demanda_exibicao} unidades para "
            f"{resultado['data_previsao']}."
        )


    # -------------------------------------------------
    # REPOSIÇÃO / COMPRA
    # -------------------------------------------------

    if (
        "repor"
        in pergunta_normalizada
        or
        "reposicao"
        in pergunta_normalizada
        or
        "comprar"
        in pergunta_normalizada
    ):

        if produto is None:

            return (
                "Informe o produto para "
                "analisar a necessidade "
                "de reposição."
            )


        resultado = gerar_previsao_produto(
            produto[0]
        )


        if "erro" in resultado:

            dados = buscar_produto_por_id(
                produto[0]
            )

            estoque_atual = dados[2]
            estoque_minimo = dados[3]


            if (
                estoque_atual
                <= estoque_minimo
            ):

                return (
                    f"{dados[1]} possui "
                    f"{estoque_atual} unidades em estoque "
                    f"e o estoque mínimo definido é de "
                    f"{estoque_minimo} unidades. "
                    f"É recomendável realizar uma reposição. "
                    f"Ainda não há histórico suficiente "
                    f"para utilizar a previsão de demanda."
                )


            return (
                f"{dados[1]} possui "
                f"{estoque_atual} unidades em estoque "
                f"e o estoque mínimo definido é de "
                f"{estoque_minimo} unidades. "
                f"Portanto, não há necessidade imediata "
                f"de reposição. "
                f"Ainda não há histórico suficiente "
                f"para utilizar a previsão de demanda."
            )


        quantidade = resultado[
            "quantidade_sugerida_compra"
        ]


        if quantidade > 0:

            return (
                f"Para {produto[1]}, o sistema "
                f"sugere a compra de "
                f"{quantidade} unidades."
            )


        return (
            f"Não é necessário repor "
            f"{produto[1]} neste momento. "
            f"O estoque atual é de "
            f"{resultado['estoque_atual']} "
            f"unidades."
        )


    # -------------------------------------------------
    # ESTOQUE DO PRODUTO
    # -------------------------------------------------

    if (
        "estoque"
        in pergunta_normalizada
    ):

        if produto is None:

            return (
                "Informe o nome do produto "
                "para consultar o estoque."
            )


        dados = buscar_produto_por_id(
            produto[0]
        )


        return (
            f"{dados[1]} possui "
            f"{dados[2]} unidades em estoque. "
            f"O estoque mínimo definido é "
            f"{dados[3]} unidades."
        )


    # -------------------------------------------------
    # QUANTO VENDEU UM PRODUTO
    # -------------------------------------------------

    if (
        "quanto vendeu"
        in pergunta_normalizada
        or
        "quantas vendas"
        in pergunta_normalizada
    ):

        if produto is None:

            return (
                "Informe o produto que deseja "
                "consultar."
            )


        historico = (
            buscar_historico_por_produto(
                produto[0]
            )
        )


        quantidade_total = 0


        for venda in historico:

            quantidade_total += venda[3]


        return (
            f"{produto[1]} possui "
            f"{quantidade_total} unidades "
            f"vendidas no histórico disponível."
        )


    # -------------------------------------------------
    # LUCRO SEM PERÍODO INFORMADO
    # -------------------------------------------------

    if "lucro" in pergunta_normalizada:

        return (
            "Você deseja consultar o lucro bruto "
            "estimado de hoje ou deste mês?"
        )


    # -------------------------------------------------
    # VENDAS SEM PERÍODO INFORMADO
    # -------------------------------------------------

    if (
        "quanto vendi"
        in pergunta_normalizada
        or
        "faturamento"
        in pergunta_normalizada
    ):

        return (
            "Você deseja consultar o faturamento "
            "de hoje ou deste mês?"
        )


    # -------------------------------------------------
    # NÃO ENTENDEU
    # -------------------------------------------------

    return (
        "Não consegui interpretar essa pergunta. "
        "Você pode perguntar, por exemplo: "
        "'Qual produto vendeu mais?', "
        "'Qual o preço da Bolacha?', "
        "'Qual o estoque da Água?', "
        "'Quanto vendi hoje?', "
        "'Qual foi meu lucro hoje?', "
        "'Qual o lucro deste mês?', "
        "'Qual a previsão da Bolacha?' ou "
        "'Preciso repor Papel Higiênico?'."
    )


# -------------------------------------------------
# ROTA DO ASSISTENTE
# -------------------------------------------------

@app.post("/assistente")
def consultar_assistente(
    consulta: PerguntaAssistente
):

    pergunta = consulta.pergunta.strip()


    if pergunta == "":

        raise HTTPException(
            status_code=400,
            detail="Digite uma pergunta."
        )


    resposta = responder_assistente(
        pergunta
    )


    return {
        "pergunta": pergunta,
        "resposta": resposta
    }