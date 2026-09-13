import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

#Conectando o Python com o Postgre do projeto
conexao = psycopg.connect(
    host=os.getenv("DB_HOST"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)

print("Conexão com PostgreSQL realizada com sucesso!")

#O cursor para executar os comandos do SQL 
cursor = conexao.cursor()


#-----CONSULTA 1 - PRODUTOS E ESTOQUE-----
#Busca os produtos cadastrados e seus estoques atuais
cursor.execute("""
            SELECT id, nome, estoque_atual
            FROM produtos
            ORDER BY id;
            """)

#Recebe todos os registros encontrados pela consulta
produtos = cursor.fetchall()

print("\nProdutos cadastrados:")

#Exibe cada produto retornado pelo postgre
for produto in produtos:
    print(produto)


#-----CONSULTA 2 - HISTÓRICO DE VENDAS    
#Consulta a view que resume as vendas diárias de cada produto    
cursor.execute("""
            SELECT
                data,
                nome,
                quantidade_vendida,
                faturamento
            FROM
        vw_vendas_diarias_produto
            ORDER BY data, produto_id;
        """)

historico = cursor.fetchall()

print("\nHisstórico de vendas:")

#exibe o histórico de vendas retornado pelo banco
for venda in historico:
    print(venda)


#Fecha o cursor e encerra a conexão com o Postgre
cursor.close()
conexao.close()