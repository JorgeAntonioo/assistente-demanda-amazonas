import random
from datetime import date, timedelta
from database import conectar
from consultas import buscar_produtos


# Faz com que os mesmos dados aleatórios sejam gerados
# sempre que o programa for executado.
random.seed(42)

produtos = buscar_produtos()

print("PRODUTOS CARREGADOS DO BANCO:")
for produto in produtos:
    print(produto)

# Período que será usado para gerar o histórico sintético.
data_inicial = date(2026, 1, 1)
data_final = date(2026, 8, 31)

data_atual = data_inicial

dados_gerados = []


# ---------------------------------------------------------
# GERAÇÃO DOS DADOS SINTÉTICOS
# ---------------------------------------------------------

while data_atual <= data_final:

    dia_semana = data_atual.weekday()
    mes = data_atual.month

    # Aumenta gradualmente as vendas ao longo dos meses.
    aumento_mensal = (mes - 1) // 2

    # Simula aumento de vendas aos finais de semana.
    if dia_semana >= 5:
        aumento_fim_semana = 3
    else:
        aumento_fim_semana = 0


    for produto in produtos:
        produto_id, nome, estoque_atual = produto
        
        quantidade_vendida = (
            random.randint(2,9)
            + aumento_fim_semana
            +aumento_mensal
        )
        
        print(
            data_atual,
            "| Produto:", nome,
            "| Quantidade:", quantidade_vendida
        )
        
        dados_gerados.append(
            (data_atual, produto_id,
             nome, quantidade_vendida)
        )

    data_atual += timedelta(days=1)


# ---------------------------------------------------------
# CONEXÃO COM O POSTGRESQL
# ---------------------------------------------------------

conexao = conectar()
cursor = conexao.cursor()

print("Conexão aberta para inserir os dados sintéticos")


try:

    # Verifica se já existem vendas no período.
    cursor.execute("""
        SELECT COUNT(*)
        FROM vendas
        WHERE data_venda >= %s
          AND data_venda < %s;
    """, (data_inicial, date(2026, 9, 1)))

    quantidade_existente = cursor.fetchone()[0]

    if quantidade_existente > 5:

        print(
            f"Atenção: foram encontradas {quantidade_existente} vendas "
            "entre janeiro e agosto de 2026. Importação cancelada."
        )

    else:

        # Desativa temporariamente o trigger responsável
        # por diminuir o estoque.
        cursor.execute("""
            ALTER TABLE itens_venda
            DISABLE TRIGGER USER;
        """)

        print("Trigger de estoque temporariamente desativado")

        ultima_data = None

        for data_venda, produto_id, nome, quantidade_vendida in dados_gerados:

            # Cria uma venda para o dia.
            if data_venda != ultima_data:
                 cursor.execute("""
                                INSERT INTO vendas (data_venda)
                                VALUES (%s)
                                RETURNING id;
                            """, (data_venda,))
                
                 venda_id = cursor.fetchone()[0]
                 
                 ultima_data = data_venda
           

            # Insere o produto pertencente à venda.
            cursor.execute("""
                INSERT INTO itens_venda
                (
                    venda_id,
                    produto_id,
                    quantidade,
                    preco_unitario
                )
                VALUES (%s, %s, %s,
                    (SELECT preco_venda FROM produtos WHERE id = %s)
                );
            """, (
                venda_id,
                produto_id,
                quantidade_vendida,
                produto_id
            ))

            print(
                data_venda,
                "| Produto:", nome,
                "| Quantidade:", quantidade_vendida
            )

        # Reativa o trigger depois da importação.
        cursor.execute("""
            ALTER TABLE itens_venda
            ENABLE TRIGGER USER;
        """)

        conexao.commit()

        print("Importação dos dados sintéticos concluídas")
        print("Trigger reativado")


except Exception as erro:

    conexao.rollback()

    print("Erro ao preparar importação:", erro)


finally:

    cursor.close()
    conexao.close()

    
