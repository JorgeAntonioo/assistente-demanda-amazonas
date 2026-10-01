from processamento import carregar_dados_vendas
from consultas import buscar_produto_por_id
from sklearn.ensemble import RandomForestRegressor
import pandas as pd
from datetime import timedelta 
import math

COLUNAS_MODELO = [
    "dia_semana",
    "dia_mes",
    "mes",
    "venda_dia_anterior",
    "venda_7_dias_atras",
    "media_7_dias"
]

def gerar_previsao_produto(produto_id):
    dados = carregar_dados_vendas()
    
    #separa somente o hitorico do produto escolhido
    dados_produto = dados[
        dados["produto_id"] == produto_id
    ].copy()
    
    if dados_produto.empty:
        return{
            "erro": "Não existem dados históricos para este produto"
        }
        
    dados_produto = dados_produto.sort_values("data")
    
    if len(dados_produto) < 8:
        return{
            "erro": "Histórico insuficiente para gerar previsão."
        }
    
    #Entradas utilizadas pelo modelo
    x = dados_produto[COLUNAS_MODELO]
    
    #Valor que queremos prever
    y = dados_produto["quantidade_vendida"]
    
    modelo = RandomForestRegressor(
        n_estimators=100,
        random_state=42
    )
    
    modelo.fit(x,y)
    
    #Último registro disponivel
    ultima_linha = dados_produto.iloc[-1]
    
    proxima_data = ultima_linha["data"] + timedelta(days=1)
    
    #Para prever o próximo dia:
    #dia anterior = última venda conhecida
    venda_dia_anterior = ultima_linha["quantidade_vendida"]
    
    #Venda correspondente a 7 dias antes da data que será prevista
    venda_7_dias_atras = dados_produto.iloc[-7] ["quantidade_vendida"]
    
    #Média das últimas 7 vendas conhecidas
    media_7_dias = (
        dados_produto["quantidade_vendida"]
        .tail(7)
        .mean()
    )
    
    entrada_previsao = pd.DataFrame([{
        "dia_semana": proxima_data.dayofweek,
        "dia_mes": proxima_data.day,
        "mes": proxima_data.month,
        "venda_dia_anterior": venda_dia_anterior,
        "venda_7_dias_atras": venda_7_dias_atras,
        "media_7_dias": media_7_dias
    }])
    
    previsao = modelo.predict(entrada_previsao)[0]
    
    #Evita uma previsão negativa
    previsao = max(0, float(previsao))
    
    produto = buscar_produto_por_id(produto_id)
    
    if produto is None:
        return{
            "erro": "Produto não encontrado no banco de dados"
        }
        
    produto_id, nome, estoque_atual, estoque_minimo = produto
    
    estoque_apos_previsao = estoque_atual - previsao
    
    ponto_reposicao = estoque_minimo + previsao
    
    if estoque_atual <= ponto_reposicao:
        recomendacao = "Considerar reposição do produto"
    else:
        recomendacao = "Estoque suficiente no momento"
        
    #Sugestão para manter estoque para 7 dias
    dias_cobertura = 7
    
    estoque_desejado = previsao * dias_cobertura
    
    quantidade_comprar = max(0,
                             math.ceil(estoque_desejado - estoque_atual)
                             )
    
    return{
        "produto_id": produto_id,
        "produto": nome,
        "data_previsao": proxima_data.strftime("%d/%m/%Y"),
        "demanda_prevista": round(previsao, 2),
        "estoque_atual": estoque_atual,
        "estoque_minimo": estoque_minimo,
        "estoque_estimando_apos_demanda": round(
            estoque_apos_previsao, 2
        ),
        "ponto_reposicao": round(ponto_reposicao, 2),
        "recomendacao": recomendacao,
        "dias_cobertura": dias_cobertura,
        "estoque_desejado": round(estoque_desejado, 2), 
        "quantidade_sugerida_compra": quantidade_comprar
    }