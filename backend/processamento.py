import pandas as pd
from consultas import buscar_historico_vendas

def carregar_dados_vendas():
    historico = buscar_historico_vendas()
    
    colunas = [
        "data",
        "produto_id",
        "produto",
        "quantidade_vendida",
        "faturamento"
    ]
    
    dados = pd.DataFrame(historico, columns=colunas)
    
    #Converte a coluna de data para o formato de data do Pandas
    dados["data"] = pd.to_datetime(dados["data"])
    
    #Converte o faturamento para número decimal utilizável pelo Pandas
    dados["faturamento"] = pd.to_numeric(dados["faturamento"])
    
    #Cria informações temporais a partir da data
    dados["dia_semana"] = dados["data"].dt.dayofweek
    dados["dia_mes"] = dados["data"].dt.day
    dados["mes"] = dados["data"].dt.month
    
    dados = dados.sort_values(["produto_id", "data"])
    dados["venda_dia_anterior"] = (
        dados.groupby("produto_id")["quantidade_vendida"].shift(1)
        )
    
    dados["venda_7_dias_atras"] = (
        dados.groupby("produto_id")["quantidade_vendida"].shift(7)
    )
    
    dados["media_7_dias"] = (
        dados.groupby("produto_id")["quantidade_vendida"]
        .transform(lambda x: 
            x.shift(1).rolling(7).mean())
    )
    
    dados = dados.dropna(subset=["venda_dia_anterior",
                                 "venda_7_dias_atras",
                                 "media_7_dias"]
                         )
    
    return dados

def calcular_resumo_produtos(dados):
    resumo = dados.groupby(
        ["produto_id", "produto"]
    ).agg(
        total_vendido=("quantidade_vendida", "sum"),
        media_diaria=("quantidade_vendida", "mean"),
        faturamento_total=("faturamento", "sum")
    ).reset_index()
    
    return resumo

if __name__ == "__main__":
    dados = carregar_dados_vendas()
    resumo = calcular_resumo_produtos(dados)
    
    print("DADOS PARA ANÁLISE:")
    print(dados)
    
    print("\nINFORMAÇÕES DOS DADOS:")
    dados.info()
    
    print("\nVALORES AUSENTES:")
    print(dados.isnull().sum())
    
    print("\nRESUMO POR PRODUTO:")
    print(resumo)