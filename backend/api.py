from fastapi import FastAPI
from consultas import(
    buscar_produtos, 
    buscar_produto_por_id,
    buscar_historico_vendas,
    buscar_historico_por_produto
)
from servico_previsao import gerar_previsao_produto
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI(
    title = "Assistente de Demanda Amazonas"
)

app.mount(
    "/static", StaticFiles(directory="../frontend"),
    name="static"
)

@app.get("/dashboard")
def abrir_dashboard():
    return FileResponse("../frontend/index.html")

@app.get("/")
def inicio():
    return{
        "mensagem": "API do Assistente de Demanda funcionando"
    }
    
@app.get("/produtos")
def listar_produtos():
    produtos = buscar_produtos()
    
    print("PRODUTOS RECEBIDOS PELA API:")
    print(produtos)
    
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
    produto = buscar_produto_por_id(produto_id)
    
    if produto is None:
        return{
            "mensagem": "Produto não encontrado"
        }
        
    return{
        "id": produto[0],
        "nome": produto[1],
        "estoque_atual": produto[2],
        "estoque_minimo": produto[3]
    }
    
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
def listar_historico_produto(produto_id: int):
    historico = buscar_historico_por_produto(produto_id)
    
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

@app.get("/estoque/{produto_id}")
def analisar_estoque(produto_id: int):
    produto = buscar_produto_por_id(produto_id)
    
    if produto is None:
        return{
            "mensagem": "Produto não encontrado"
        }
        
    produto_id, nome, estoque_atual, estoque_minimo = produto
    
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
    
@app.get("/previsao/{produto_id}")
def consultar_previsao(produto_id: int):
    resultado = gerar_previsao_produto(produto_id)
    
    return resultado