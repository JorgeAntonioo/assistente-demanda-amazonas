from database import conectar


# -------------------------------------------------
# PRODUTOS
# -------------------------------------------------

def buscar_produtos():

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT
            id,
            nome,
            estoque_atual
        FROM produtos
        ORDER BY id;
    """)

    produtos = cursor.fetchall()

    cursor.close()
    conexao.close()

    return produtos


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
        WHERE id = %s;
    """, (produto_id,))

    produto = cursor.fetchone()

    cursor.close()
    conexao.close()

    return produto


def buscar_produto_completo(produto_id):

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT
            id,
            nome,
            categoria,
            preco_venda,
            custo_unitario,
            estoque_atual,
            estoque_minimo
        FROM produtos
        WHERE id = %s;
    """, (produto_id,))

    produto = cursor.fetchone()

    cursor.close()
    conexao.close()

    return produto


# -------------------------------------------------
# HISTÓRICO DE VENDAS
# -------------------------------------------------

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
        FROM vw_vendas_diarias_produto
        ORDER BY data, produto_id;
    """)

    historico = cursor.fetchall()

    cursor.close()
    conexao.close()

    return historico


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


# -------------------------------------------------
# CADASTRO / EDIÇÃO DE PRODUTO
# -------------------------------------------------

def cadastrar_produto(
    nome,
    categoria,
    preco_venda,
    custo_unitario,
    estoque_atual,
    estoque_minimo
):

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        INSERT INTO produtos (
            nome,
            categoria,
            preco_venda,
            custo_unitario,
            estoque_atual,
            estoque_minimo
        )
        VALUES (%s, %s, %s, %s, %s, %s)
        RETURNING id;
    """, (
        nome,
        categoria,
        preco_venda,
        custo_unitario,
        estoque_atual,
        estoque_minimo
    ))

    novo_id = cursor.fetchone()[0]

    conexao.commit()

    cursor.close()
    conexao.close()

    return novo_id


def editar_produto(
    produto_id,
    nome,
    categoria,
    preco_venda,
    custo_unitario,
    estoque_atual,
    estoque_minimo
):

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        UPDATE produtos
        SET
            nome = %s,
            categoria = %s,
            preco_venda = %s,
            custo_unitario = %s,
            estoque_atual = %s,
            estoque_minimo = %s
        WHERE id = %s;
    """, (
        nome,
        categoria,
        preco_venda,
        custo_unitario,
        estoque_atual,
        estoque_minimo,
        produto_id
    ))

    linhas_alteradas = cursor.rowcount

    conexao.commit()

    cursor.close()
    conexao.close()

    return linhas_alteradas


# -------------------------------------------------
# REGISTRO DE VENDA
# -------------------------------------------------

def registrar_venda(
    produto_id,
    quantidade
):

    conexao = conectar()
    cursor = conexao.cursor()

    try:

        cursor.execute("""
            SELECT
                preco_venda,
                estoque_atual
            FROM produtos
            WHERE id = %s;
        """, (produto_id,))

        produto = cursor.fetchone()


        if produto is None:

            raise ValueError(
                "Produto não encontrado."
            )


        preco_venda = produto[0]
        estoque_atual = produto[1]


        if quantidade <= 0:

            raise ValueError(
                "A quantidade deve ser maior que zero."
            )


        if quantidade > estoque_atual:

            raise ValueError(
                "Estoque insuficiente para realizar a venda."
            )


        cursor.execute("""
            INSERT INTO vendas
            DEFAULT VALUES
            RETURNING id;
        """)

        venda_id = cursor.fetchone()[0]


        cursor.execute("""
            INSERT INTO itens_venda (
                venda_id,
                produto_id,
                quantidade,
                preco_unitario
            )
            VALUES (%s, %s, %s, %s);
        """, (
            venda_id,
            produto_id,
            quantidade,
            preco_venda
        ))


        conexao.commit()


        total = (
            float(preco_venda)
            * quantidade
        )


        return {
            "venda_id":
                venda_id,

            "produto_id":
                produto_id,

            "quantidade":
                quantidade,

            "preco_unitario":
                float(preco_venda),

            "total":
                round(total, 2),

            "estoque_restante":
                estoque_atual - quantidade
        }


    except Exception:

        conexao.rollback()
        raise


    finally:

        cursor.close()
        conexao.close()


# -------------------------------------------------
# ENTRADA DE ESTOQUE
# -------------------------------------------------

def registrar_entrada_estoque(
    produto_id,
    quantidade
):

    conexao = conectar()
    cursor = conexao.cursor()

    try:

        if quantidade <= 0:

            raise ValueError(
                "A quantidade deve ser maior que zero."
            )


        cursor.execute("""
            SELECT
                id,
                nome,
                estoque_atual
            FROM produtos
            WHERE id = %s;
        """, (produto_id,))

        produto = cursor.fetchone()


        if produto is None:

            raise ValueError(
                "Produto não encontrado."
            )


        cursor.execute("""
            INSERT INTO entradas_estoque (
                produto_id,
                quantidade
            )
            VALUES (%s, %s)
            RETURNING id;
        """, (
            produto_id,
            quantidade
        ))


        entrada_id = cursor.fetchone()[0]

        conexao.commit()


        cursor.execute("""
            SELECT estoque_atual
            FROM produtos
            WHERE id = %s;
        """, (produto_id,))


        estoque_atualizado = (
            cursor.fetchone()[0]
        )


        return {
            "entrada_id":
                entrada_id,

            "produto_id":
                produto_id,

            "produto":
                produto[1],

            "quantidade_adicionada":
                quantidade,

            "estoque_anterior":
                produto[2],

            "estoque_atual":
                estoque_atualizado
        }


    except Exception:

        conexao.rollback()
        raise


    finally:

        cursor.close()
        conexao.close()


# -------------------------------------------------
# RESUMO FINANCEIRO DO DIA
# -------------------------------------------------

def buscar_resumo_financeiro_hoje():

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT
            COALESCE(
                SUM(iv.quantidade),
                0
            ),

            COALESCE(
                SUM(
                    iv.quantidade
                    * iv.preco_unitario
                ),
                0
            ),

            COALESCE(
                SUM(
                    iv.quantidade
                    * p.custo_unitario
                ),
                0
            )

        FROM vendas v

        JOIN itens_venda iv
            ON iv.venda_id = v.id

        JOIN produtos p
            ON p.id = iv.produto_id

        WHERE
            v.data_venda::date =
            CURRENT_DATE;
    """)


    resumo = cursor.fetchone()

    cursor.close()
    conexao.close()


    quantidade = int(
        resumo[0] or 0
    )

    faturamento = float(
        resumo[1] or 0
    )

    custo_estimado = float(
        resumo[2] or 0
    )

    lucro_bruto_estimado = (
        faturamento
        - custo_estimado
    )


    return {
        "quantidade_vendida":
            quantidade,

        "faturamento":
            round(faturamento, 2),

        "custo_estimado":
            round(custo_estimado, 2),

        "lucro_bruto_estimado":
            round(
                lucro_bruto_estimado,
                2
            )
    }


# -------------------------------------------------
# RESUMO FINANCEIRO DO MÊS
# -------------------------------------------------

def buscar_resumo_financeiro_mes():

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT
            COALESCE(
                SUM(iv.quantidade),
                0
            ),

            COALESCE(
                SUM(
                    iv.quantidade
                    * iv.preco_unitario
                ),
                0
            ),

            COALESCE(
                SUM(
                    iv.quantidade
                    * p.custo_unitario
                ),
                0
            )

        FROM vendas v

        JOIN itens_venda iv
            ON iv.venda_id = v.id

        JOIN produtos p
            ON p.id = iv.produto_id

        WHERE
            v.data_venda >=
            DATE_TRUNC(
                'month',
                CURRENT_DATE
            )

        AND

            v.data_venda <
            DATE_TRUNC(
                'month',
                CURRENT_DATE
            )
            + INTERVAL '1 month';
    """)


    resumo = cursor.fetchone()

    cursor.close()
    conexao.close()


    quantidade = int(
        resumo[0] or 0
    )

    faturamento = float(
        resumo[1] or 0
    )

    custo_estimado = float(
        resumo[2] or 0
    )

    lucro_bruto_estimado = (
        faturamento
        - custo_estimado
    )


    return {
        "quantidade_vendida":
            quantidade,

        "faturamento":
            round(faturamento, 2),

        "custo_estimado":
            round(custo_estimado, 2),

        "lucro_bruto_estimado":
            round(
                lucro_bruto_estimado,
                2
            )
    }


# -------------------------------------------------
# TESTES LOCAIS
# -------------------------------------------------

if __name__ == "__main__":

    print("PRODUTOS:")

    produtos = buscar_produtos()

    for produto in produtos:
        print(produto)


    print("\nRESUMO DE HOJE:")

    print(
        buscar_resumo_financeiro_hoje()
    )


    print("\nRESUMO DO MÊS:")

    print(
        buscar_resumo_financeiro_mes()
    )