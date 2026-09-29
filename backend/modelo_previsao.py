from processamento import carregar_dados_vendas
from consultas import buscar_produto_por_id

from sklearn.linear_model import LinearRegression
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)
from sklearn.ensemble import RandomForestRegressor

import pandas as pd
from datetime import timedelta
import math


# ============================================================
# CONFIGURAÇÕES DO MODELO
# ============================================================

COLUNAS_MODELO = [
    "dia_semana",
    "dia_mes",
    "mes",
    "venda_dia_anterior",
    "venda_7_dias_atras",
    "media_7_dias"
]


# ============================================================
# CARREGAMENTO DOS DADOS
# ============================================================

dados = carregar_dados_vendas()

# Organiza todo o histórico.
# NÃO filtramos um produto aqui.
dados = dados.sort_values(
    ["produto_id", "data"]
).reset_index(drop=True)


# ============================================================
# FUNÇÕES AUXILIARES
# ============================================================

def buscar_dados_produto(produto_id):
    """
    Retorna somente o histórico do produto escolhido.
    """

    dados_produto = dados[
        dados["produto_id"] == produto_id
    ].copy()

    dados_produto = dados_produto.sort_values(
        "data"
    ).reset_index(drop=True)

    if dados_produto.empty:
        raise ValueError(
            f"Não existem dados de vendas para o produto ID {produto_id}."
        )

    return dados_produto


def buscar_ultimo_registro_produto(dados_produto):
    """
    Retorna o registro mais recente do produto.
    """

    if dados_produto.empty:
        raise ValueError(
            "Não existem registros para esse produto."
        )

    return dados_produto.iloc[-1]


def calcular_metricas(y_real, previsoes):
    """
    Calcula as métricas de avaliação do modelo.
    """

    mae = mean_absolute_error(
        y_real,
        previsoes
    )

    rmse = mean_squared_error(
        y_real,
        previsoes
    ) ** 0.5

    if len(y_real) >= 2:
        r2 = r2_score(
            y_real,
            previsoes
        )
    else:
        r2 = None

    return {
        "mae": mae,
        "rmse": rmse,
        "r2": r2
    }


# ============================================================
# TREINAMENTO DOS MODELOS
# ============================================================

def treinar_modelos(produto_id, exibir=False):

    dados_produto = buscar_dados_produto(
        produto_id
    )

    # Precisamos de quantidade suficiente para dividir
    # entre treino e teste.
    if len(dados_produto) < 10:
        raise ValueError(
            "O produto ainda não possui histórico suficiente "
            "para realizar a previsão."
        )

    x = dados_produto[
        COLUNAS_MODELO
    ]

    y = dados_produto[
        "quantidade_vendida"
    ]

    # --------------------------------------------------------
    # DIVISÃO CRONOLÓGICA
    # --------------------------------------------------------

    datas_unicas = (
        dados_produto["data"]
        .sort_values()
        .unique()
    )

    ponto_corte_data = int(
        len(datas_unicas) * 0.8
    )

    # Evita corte inválido em bases pequenas.
    ponto_corte_data = max(
        1,
        min(
            ponto_corte_data,
            len(datas_unicas) - 1
        )
    )

    data_corte = datas_unicas[
        ponto_corte_data
    ]

    mascara_treino = (
        dados_produto["data"] < data_corte
    )

    mascara_teste = (
        dados_produto["data"] >= data_corte
    )

    x_treino = x[
        mascara_treino
    ]

    x_teste = x[
        mascara_teste
    ]

    y_treino = y[
        mascara_treino
    ]

    y_teste = y[
        mascara_teste
    ]

    if x_treino.empty or x_teste.empty:
        raise ValueError(
            "Não foi possível dividir os dados "
            "em treino e teste."
        )

    # --------------------------------------------------------
    # REGRESSÃO LINEAR
    # --------------------------------------------------------

    modelo_linear = LinearRegression()

    modelo_linear.fit(
        x_treino,
        y_treino
    )

    previsoes_linear = modelo_linear.predict(
        x_teste
    )

    metricas_linear = calcular_metricas(
        y_teste,
        previsoes_linear
    )

    # --------------------------------------------------------
    # RANDOM FOREST
    # --------------------------------------------------------

    modelo_rf_teste = RandomForestRegressor(
        n_estimators=100,
        random_state=42
    )

    modelo_rf_teste.fit(
        x_treino,
        y_treino
    )

    previsoes_rf = modelo_rf_teste.predict(
        x_teste
    )

    metricas_rf = calcular_metricas(
        y_teste,
        previsoes_rf
    )

    # --------------------------------------------------------
    # MODELO FINAL
    # --------------------------------------------------------
    #
    # Depois de avaliar o Random Forest usando treino/teste,
    # treinamos novamente utilizando todo o histórico daquele
    # produto.
    #
    # Assim a previsão futura aproveita todos os dados
    # disponíveis.

    modelo_rf_final = RandomForestRegressor(
        n_estimators=100,
        random_state=42
    )

    modelo_rf_final.fit(
        x,
        y
    )

    if exibir:

        print(
            "\nQuantidade de registros:",
            len(dados_produto)
        )

        print(
            "\nREGISTROS PARA TREINO:",
            len(x_treino)
        )

        print(
            "REGISTROS PARA TESTE:",
            len(x_teste)
        )

        print(
            "\nÚltima data do treino:"
        )

        print(
            dados_produto.loc[
                mascara_treino,
                "data"
            ].max()
        )

        print(
            "\nPrimeira data do teste:"
        )

        print(
            dados_produto.loc[
                mascara_teste,
                "data"
            ].min()
        )

        print(
            "\nAVALIAÇÃO DA REGRESSÃO LINEAR:"
        )

        print(
            "MAE:",
            round(
                metricas_linear["mae"],
                2
            )
        )

        print(
            "RMSE:",
            round(
                metricas_linear["rmse"],
                2
            )
        )

        if metricas_linear["r2"] is not None:

            print(
                "R2:",
                round(
                    metricas_linear["r2"],
                    2
                )
            )

        print(
            "\nAVALIAÇÃO DO RANDOM FOREST:"
        )

        print(
            "MAE:",
            round(
                metricas_rf["mae"],
                2
            )
        )

        print(
            "RMSE:",
            round(
                metricas_rf["rmse"],
                2
            )
        )

        if metricas_rf["r2"] is not None:

            print(
                "R2:",
                round(
                    metricas_rf["r2"],
                    2
                )
            )

    return {
        "dados_produto": dados_produto,
        "modelo_rf": modelo_rf_final,
        "metricas_linear": metricas_linear,
        "metricas_rf": metricas_rf,
        "data_corte": data_corte
    }


# ============================================================
# PREVISÃO
# ============================================================

def prever_demanda(
    modelo,
    dados_entrada
):

    previsao = modelo.predict(
        dados_entrada
    )

    return previsao


def criar_entrada_previsao(
    dados_produto
):
    """
    Cria os dados necessários para prever o próximo dia.
    """

    ultima_linha = (
        buscar_ultimo_registro_produto(
            dados_produto
        )
    )

    proxima_data = (
        ultima_linha["data"]
        + timedelta(days=1)
    )

    # Para prever amanhã:
    # venda do dia anterior = venda mais recente.
    venda_dia_anterior = (
        ultima_linha[
            "quantidade_vendida"
        ]
    )

    # A venda de 7 dias atrás da data futura.
    if len(dados_produto) >= 7:

        venda_7_dias_atras = (
            dados_produto.iloc[-7][
                "quantidade_vendida"
            ]
        )

    else:

        venda_7_dias_atras = (
            ultima_linha[
                "quantidade_vendida"
            ]
        )

    # Média das últimas 7 vendas conhecidas.
    media_7_dias = (
        dados_produto
        .tail(7)[
            "quantidade_vendida"
        ]
        .mean()
    )

    entrada_previsao = pd.DataFrame(
        [{
            "dia_semana":
                proxima_data.dayofweek,

            "dia_mes":
                proxima_data.day,

            "mes":
                proxima_data.month,

            "venda_dia_anterior":
                venda_dia_anterior,

            "venda_7_dias_atras":
                venda_7_dias_atras,

            "media_7_dias":
                media_7_dias
        }]
    )

    # Garante exatamente a mesma ordem
    # utilizada durante o treinamento.
    entrada_previsao = (
        entrada_previsao[
            COLUNAS_MODELO
        ]
    )

    return (
        entrada_previsao,
        ultima_linha,
        proxima_data
    )


# ============================================================
# ANÁLISE COMPLETA DO PRODUTO
# ============================================================

def analisar_produto(
    produto_id,
    exibir=True
):

    # --------------------------------------------------------
    # VERIFICA PRODUTO NO BANCO
    # --------------------------------------------------------

    produto_banco = (
        buscar_produto_por_id(
            int(produto_id)
        )
    )

    if produto_banco is None:

        raise ValueError(
            f"Produto ID {produto_id} "
            "não encontrado no banco."
        )

    # --------------------------------------------------------
    # TREINA MODELOS PARA AQUELE PRODUTO
    # --------------------------------------------------------

    treinamento = treinar_modelos(
        produto_id,
        exibir=exibir
    )

    dados_produto = treinamento[
        "dados_produto"
    ]

    modelo_rf = treinamento[
        "modelo_rf"
    ]

    # --------------------------------------------------------
    # PREPARA O PRÓXIMO DIA
    # --------------------------------------------------------

    (
        entrada_previsao,
        ultima_linha,
        proxima_data

    ) = criar_entrada_previsao(
        dados_produto
    )

    # --------------------------------------------------------
    # PREVISÃO
    # --------------------------------------------------------

    previsao = prever_demanda(
        modelo_rf,
        entrada_previsao
    )

    demanda_prevista = max(
        0,
        float(previsao[0])
    )

    # --------------------------------------------------------
    # DADOS DE ESTOQUE
    # --------------------------------------------------------

    (
        id_banco,
        nome_produto,
        estoque_atual,
        estoque_minimo

    ) = produto_banco

    estoque_apos_previsao = (
        estoque_atual
        - demanda_prevista
    )

    # Estoque mínimo funciona como margem
    # adicional ao consumo previsto.
    ponto_reposicao = (
        estoque_minimo
        + demanda_prevista
    )

    if estoque_atual <= ponto_reposicao:

        recomendacao = (
            "Considerar reposição do produto."
        )

    else:

        recomendacao = (
            "Estoque suficiente no momento."
        )

    # --------------------------------------------------------
    # SUGESTÃO DE COMPRA
    # --------------------------------------------------------

    dias_cobertura = 7

    # Quantidade necessária para sete dias
    # mais o estoque mínimo.
    estoque_desejado = (
        demanda_prevista
        * dias_cobertura
        + estoque_minimo
    )

    quantidade_comprar = max(
        0,
        math.ceil(
            estoque_desejado
            - estoque_atual
        )
    )

    # --------------------------------------------------------
    # RESULTADO ESTRUTURADO
    # --------------------------------------------------------
    #
    # Esse dicionário será muito útil no frontend.
    # A interface poderá pegar cada informação separadamente.

    resultado = {
        "produto_id": int(id_banco),

        "produto": nome_produto,

        "data_previsao":
            proxima_data,

        "demanda_prevista":
            round(
                demanda_prevista,
                2
            ),

        "estoque_atual":
            estoque_atual,

        "estoque_minimo":
            estoque_minimo,

        "estoque_apos_previsao":
            round(
                estoque_apos_previsao,
                2
            ),

        "ponto_reposicao":
            round(
                ponto_reposicao,
                2
            ),

        "recomendacao":
            recomendacao,

        "dias_cobertura":
            dias_cobertura,

        "estoque_desejado":
            round(
                estoque_desejado,
                2
            ),

        "quantidade_comprar":
            quantidade_comprar,

        "modelo_utilizado":
            "Random Forest",

        "metricas_linear":
            treinamento[
                "metricas_linear"
            ],

        "metricas_random_forest":
            treinamento[
                "metricas_rf"
            ]
    }

    # --------------------------------------------------------
    # EXIBIÇÃO NO TERMINAL
    # --------------------------------------------------------

    if exibir:

        print(
            "\nPRODUTO ESCOLHIDO:",
            nome_produto
        )

        print(
            "\nÚLTIMO REGISTRO DO PRODUTO:"
        )

        print(
            ultima_linha
        )

        print(
            "\nDATA QUE SERÁ PREVISTA:"
        )

        print(
            proxima_data
        )

        print(
            "\nDADOS USADOS PARA PREVER "
            "O PRÓXIMO DIA:"
        )

        print(
            entrada_previsao
        )

        print(
            "\nPREVISÃO DE DEMANDA:"
        )

        print(
            f"Produto: {nome_produto}"
        )

        print(
            "Data:",
            proxima_data.strftime(
                "%d/%m/%Y"
            )
        )

        print(
            "Quantidade prevista:",
            round(
                demanda_prevista,
                2
            )
        )

        print(
            "\nANÁLISE DE ESTOQUE:"
        )

        print(
            "Estoque atual:",
            estoque_atual
        )

        print(
            "Demanda prevista:",
            round(
                demanda_prevista,
                2
            )
        )

        print(
            "Estoque estimado "
            "após a demanda:",
            round(
                estoque_apos_previsao,
                2
            )
        )

        print(
            "Estoque mínimo:",
            estoque_minimo
        )

        print(
            "\nDECISÃO DO ASSISTENTE:"
        )

        print(
            "Ponto de reposição:",
            round(
                ponto_reposicao,
                2
            )
        )

        print(
            "Recomendação:",
            recomendacao
        )

        print(
            "\nSUGESTÃO DE COMPRA:"
        )

        print(
            "Cobertura:",
            dias_cobertura,
            "dias"
        )

        print(
            "Estoque desejado:",
            round(
                estoque_desejado,
                2
            )
        )

        print(
            "Quantidade sugerida "
            "para compra:",
            quantidade_comprar
        )

    return resultado


# ============================================================
# LISTAGEM DE PRODUTOS DISPONÍVEIS
# ============================================================

def listar_produtos_com_historico():

    produtos = (
        dados[
            [
                "produto_id",
                "produto"
            ]
        ]
        .drop_duplicates()
        .sort_values(
            "produto_id"
        )
    )

    return produtos


# ============================================================
# EXECUÇÃO PELO TERMINAL
# ============================================================

if __name__ == "__main__":

    print(
        "\nPRODUTOS DISPONÍVEIS "
        "PARA ANÁLISE:"
    )

    produtos = (
        listar_produtos_com_historico()
    )

    for _, produto in produtos.iterrows():

        print(
            f"ID {produto['produto_id']} "
            f"- {produto['produto']}"
        )

    try:

        produto_escolhido = int(
            input(
                "\nDigite o ID do produto "
                "que deseja analisar: "
            )
        )

        analisar_produto(
            produto_escolhido
        )

    except ValueError as erro:

        print(
            "\nNão foi possível "
            "realizar a análise:"
        )

        print(
            erro
        )

    except Exception as erro:

        print(
            "\nOcorreu um erro "
            "durante a análise:"
        )

        print(
            erro
        )