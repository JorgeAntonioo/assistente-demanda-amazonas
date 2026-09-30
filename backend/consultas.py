from database import conectar

def buscar_produtos():
    conexao = conectar()
    cursor = conexao.cursor()
    
    cursor.execute("""
                   SELECT id, nome, estoque_atual
                   FROM produtos
                   ORDER BY id;
                   """)
    
    produtos = cursor.fetchall()
    
    cursor.close()
    conexao.close()
    
    return produtos

def buscar_historico_vendas():
    conexao = conectar()
    cursor = conexao.cursor()
    
    cursor.execute("""
                   SELECT
                        data,
                        produto_id,
                        nome,
                        quantidade_vendida,
                        faturamento
                    FROM
                vw_vendas_diarias_produto
                    ORDER BY data,
                    produto_id;
                    """)
    
    historico = cursor.fetchall()
    
    cursor.close()
    conexao.close()
    
    return historico

def buscar_produto_por_id(produto_id):
    conexao = conectar()
    cursor = conexao.cursor()
    
    cursor.execute("""
                   SELECT
                        id,
                        nome,
                        estoque_atual,
                        estoque_minimo
                    FROM produtos
                    WHERE id = %s
                   """, (produto_id,))
    
    produto = cursor.fetchone()
    
    cursor.close()
    conexao.close()
    
    return produto


if __name__ == "__main__":
    print("PRODUTOS:")
    produtos = buscar_produtos()
    
    for produto in produtos:
        print(produto)
        
    print("\nHISTÓRICO DE VENDAS:")
    
    historico = buscar_historico_vendas()
    
    for venda in historico:
        print(venda)
        
        
produto = buscar_produto_por_id(1)

print("\nPRODUTO CONSULTADO:")
print(produto)

def buscar_historico_por_produto(produto_id):
    conexao = conectar()
    cursor = conexao.cursor()
    
    cursor.execute("""
                   SELECT
                        data,
                        produto_id,
                        nome,
                        quantidade_vendida,
                        faturamento
                    FROM vw_vendas_diarias_produto
                    WHERE produto_id = %s
                    ORDER BY data;
                   """, (produto_id,))
    
    historico = cursor.fetchall()
    
    cursor.close()
    conexao.close()
    
    return historico