let produtosCarregados = [];
let graficoVendas = null;
let produtoEditandoId = null;
let precoProdutoVendaAtual = 0;


// -------------------------
// PRODUTOS
// -------------------------

async function carregarProdutos() {

    const resposta = await fetch("/produtos");
    const produtos = await resposta.json();

    produtosCarregados = produtos;

    preencherProdutos(produtos);
    preencherProdutosVenda(produtos);
    preencherProdutosEstoque(produtos);
}


function preencherProdutos(produtos) {

    const campoProduto =
        document.getElementById("produto");

    campoProduto.innerHTML =
        '<option value="">Escolha um produto</option>';

    for (const produto of produtos) {

        const opcao =
            document.createElement("option");

        opcao.value = produto.id;
        opcao.textContent = produto.nome;

        campoProduto.appendChild(opcao);
    }
}


function preencherProdutosVenda(produtos) {

    const campoProdutoVenda =
        document.getElementById("produto-venda");

    campoProdutoVenda.innerHTML =
        '<option value="">Selecione o produto</option>';

    for (const produto of produtos) {

        const opcao =
            document.createElement("option");

        opcao.value = produto.id;
        opcao.textContent = produto.nome;

        campoProdutoVenda.appendChild(opcao);
    }
}


function preencherProdutosEstoque(produtos) {

    const campoProdutoEstoque =
        document.getElementById("produto-estoque");

    campoProdutoEstoque.innerHTML =
        '<option value="">Selecione o produto</option>';

    for (const produto of produtos) {

        const opcao =
            document.createElement("option");

        opcao.value = produto.id;
        opcao.textContent = produto.nome;

        campoProdutoEstoque.appendChild(opcao);
    }
}

// -------------------------
// PREVISÃO
// -------------------------


// Atualiza a aparência do card
// de recomendação conforme
// a situação do produto
function atualizarVisualRecomendacao(
    tipo,
    titulo
) {

    const icone =
        document.getElementById(
            "icone-recomendacao"
        );


    const status =
        document.getElementById(
            "status-recomendacao"
        );


    // Remove qualquer status anterior
    icone.className =
        "icone-recomendacao";


    if (tipo === "normal") {

        icone.classList.add(
            "status-normal"
        );

        icone.textContent = "✓";


    } else if (tipo === "atencao") {

        icone.classList.add(
            "status-atencao"
        );

        icone.textContent = "!";


    } else if (tipo === "critico") {

        icone.classList.add(
            "status-critico"
        );

        icone.textContent = "!";


    } else {

        icone.classList.add(
            "status-neutro"
        );

        icone.textContent = "i";
    }


    status.textContent =
        titulo;
}



async function carregarPrevisao(produtoId) {

    const resposta =
        await fetch(
            `/previsao/${produtoId}`
        );


    const dados =
        await resposta.json();


    // ---------------------------------
    // PRODUTO SEM HISTÓRICO SUFICIENTE
    // ---------------------------------

    if (dados.erro) {

        const respostaProduto =
            await fetch(
                `/produtos/${produtoId}`
            );


        const produto =
            await respostaProduto.json();


        document.getElementById(
            "estoque-atual"
        ).textContent =
            produto.estoque_atual;


        document.getElementById(
            "estoque-minimo"
        ).textContent =
            produto.estoque_minimo;


        document.getElementById(
            "data-previsao"
        ).textContent = "-";


        document.getElementById(
            "demanda-prevista"
        ).textContent = "-";


        document.getElementById(
            "quantidade-compra"
        ).textContent = "-";


        // Mesmo sem previsão,
        // ainda conseguimos analisar
        // estoque atual x estoque mínimo

        if (
            Number(produto.estoque_atual) <=
            Number(produto.estoque_minimo)
        ) {

            document.getElementById(
                "recomendacao"
            ).textContent =
                "O estoque atingiu o limite mínimo. " +
                "É recomendável realizar uma reposição. " +
                "Ainda não há histórico suficiente " +
                "para previsão de demanda.";


            atualizarVisualRecomendacao(
                "critico",
                "Reposição necessária"
            );


        } else {

            document.getElementById(
                "recomendacao"
            ).textContent =
                "O estoque está acima do mínimo definido. " +
                "Ainda não há histórico suficiente " +
                "para gerar previsão de demanda.";


            atualizarVisualRecomendacao(
                "neutro",
                "Histórico insuficiente"
            );
        }


        return;
    }


    // ---------------------------------
    // PRODUTO COM PREVISÃO DISPONÍVEL
    // ---------------------------------

    document.getElementById(
        "estoque-atual"
    ).textContent =
        dados.estoque_atual;


    document.getElementById(
        "estoque-minimo"
    ).textContent =
        dados.estoque_minimo;


    document.getElementById(
        "data-previsao"
    ).textContent =
        dados.data_previsao;


    document.getElementById(
        "demanda-prevista"
    ).textContent =
        dados.demanda_prevista;


    document.getElementById(
        "recomendacao"
    ).textContent =
        dados.recomendacao;


    document.getElementById(
        "quantidade-compra"
    ).textContent =
        dados.quantidade_sugerida_compra;


    // ---------------------------------
    // STATUS VISUAL DA RECOMENDAÇÃO
    // ---------------------------------

    const estoqueAtual =
        Number(
            dados.estoque_atual
        );


    const estoqueMinimo =
        Number(
            dados.estoque_minimo
        );


    const demandaPrevista =
        Number(
            dados.demanda_prevista
        );


    const compraSugerida =
        Number(
            dados.quantidade_sugerida_compra
        );


    // Situação crítica:
    // precisa comprar ou já chegou
    // ao estoque mínimo
    if (
        compraSugerida > 0 ||
        estoqueAtual <= estoqueMinimo
    ) {

        atualizarVisualRecomendacao(
            "critico",
            "Reposição necessária"
        );


    // Situação de atenção:
    // ainda há estoque, mas está
    // próximo do mínimo considerando
    // a demanda prevista
    } else if (
        estoqueAtual <=
        estoqueMinimo + demandaPrevista
    ) {

        atualizarVisualRecomendacao(
            "atencao",
            "Atenção ao estoque"
        );


    // Situação normal
    } else {

        atualizarVisualRecomendacao(
            "normal",
            "Estoque adequado"
        );
    }
}

// -------------------------
// HISTÓRICO / GRÁFICO
// -------------------------

async function carregarHistorico(produtoId) {

    const resposta =
        await fetch(
            `/vendas/historico/${produtoId}`
        );

    const historico =
        await resposta.json();

    const ultimasVendas =
        historico.slice(-30);


    const datas =
        ultimasVendas.map(function (venda) {

            const data =
                new Date(venda.data);

            return data.toLocaleDateString(
                "pt-BR",
                {
                    day: "2-digit",
                    month: "2-digit"
                }
            );
        });


    const quantidades =
        ultimasVendas.map(function (venda) {

            return venda.quantidade_vendida;
        });


    const contexto =
        document.getElementById(
            "grafico-vendas"
        );


    if (graficoVendas !== null) {
        graficoVendas.destroy();
    }


    graficoVendas =
        new Chart(contexto, {

            type: "line",

            data: {

                labels: datas,

                datasets: [{

                    label:
                        "Quantidade vendida",

                    data:
                        quantidades,

                    borderWidth: 2,

                    tension: 0.2
                }]
            },

            options: {

                responsive: true,

                maintainAspectRatio: false,

                scales: {

                    y: {
                        beginAtZero: true
                    }
                }
            }
        });
}


// -------------------------
// ELEMENTOS PRINCIPAIS
// -------------------------

const campoProduto =
    document.getElementById("produto");


const botaoEditar =
    document.getElementById(
        "botao-editar"
    );


const botaoCancelarEdicao =
    document.getElementById(
        "botao-cancelar-edicao"
    );


const formularioProduto =
    document.getElementById(
        "form-produto"
    );


const botaoSalvar =
    document.querySelector(
        "#form-produto button[type='submit']"
    );


const mensagemCadastro =
    document.getElementById(
        "mensagem-cadastro"
    );


// -------------------------
// MODO EDIÇÃO
// -------------------------

function mostrarBotaoCancelar() {

    botaoCancelarEdicao.classList.remove(
        "oculto"
    );

    botaoCancelarEdicao.hidden = false;

    botaoCancelarEdicao.style.display =
        "inline-block";
}


function esconderBotaoCancelar() {

    botaoCancelarEdicao.classList.add(
        "oculto"
    );

    botaoCancelarEdicao.hidden = true;

    botaoCancelarEdicao.style.display =
        "none";
}


function sairModoEdicao() {

    produtoEditandoId = null;

    formularioProduto.reset();

    botaoSalvar.textContent =
        "Cadastrar produto";

    esconderBotaoCancelar();
}


esconderBotaoCancelar();


// -------------------------
// SELEÇÃO DE PRODUTO
// -------------------------

campoProduto.addEventListener(
    "change",
    function () {

        const produtoId =
            campoProduto.value;

        if (produtoId !== "") {

            carregarPrevisao(produtoId);

            carregarHistorico(produtoId);
        }
    }
);


// -------------------------
// EDITAR PRODUTO
// -------------------------

botaoEditar.addEventListener(
    "click",
    async function () {

        const produtoId =
            campoProduto.value;


        if (produtoId === "") {

            alert(
                "Selecione um produto primeiro."
            );

            return;
        }


        const resposta =
            await fetch(
                `/produtos/${produtoId}/completo`
            );


        if (!resposta.ok) {

            alert(
                "Não foi possível carregar o produto."
            );

            return;
        }


        const produto =
            await resposta.json();


        produtoEditandoId =
            produto.id;


        document.getElementById(
            "nome-produto"
        ).value =
            produto.nome;


        document.getElementById(
            "categoria-produto"
        ).value =
            produto.categoria;


        document.getElementById(
            "preco-produto"
        ).value =
            produto.preco_venda;


        document.getElementById(
            "custo-produto"
        ).value =
            produto.custo_unitario;


        document.getElementById(
            "estoque-produto"
        ).value =
            produto.estoque_atual;


        document.getElementById(
            "estoque-minimo-produto"
        ).value =
            produto.estoque_minimo;


        botaoSalvar.textContent =
            "Salvar alterações";


        mostrarBotaoCancelar();


        mensagemCadastro.textContent =
            "Editando produto: " +
            produto.nome;

        mensagemCadastro.className = "";
    }
);


// -------------------------
// CADASTRAR / EDITAR PRODUTO
// -------------------------

formularioProduto.addEventListener(
    "submit",
    async function (event) {

        event.preventDefault();


        const produto = {

            nome:
                document.getElementById(
                    "nome-produto"
                ).value.trim(),

            categoria:
                document.getElementById(
                    "categoria-produto"
                ).value.trim(),

            preco_venda:
                parseFloat(
                    document.getElementById(
                        "preco-produto"
                    ).value
                ),

            custo_unitario:
                parseFloat(
                    document.getElementById(
                        "custo-produto"
                    ).value
                ),

            estoque_atual:
                parseInt(
                    document.getElementById(
                        "estoque-produto"
                    ).value
                ),

            estoque_minimo:
                parseInt(
                    document.getElementById(
                        "estoque-minimo-produto"
                    ).value
                )
        };


        const estavaEditando =
            produtoEditandoId !== null;


        const produtoIdAtualizado =
            produtoEditandoId;


        let url =
            "/produtos";


        let metodo =
            "POST";


        if (estavaEditando) {

            url =
                `/produtos/${produtoEditandoId}`;

            metodo =
                "PUT";
        }


        const resposta =
            await fetch(url, {

                method:
                    metodo,

                headers: {

                    "Content-Type":
                        "application/json"
                },

                body:
                    JSON.stringify(produto)
            });


        const resultado =
            await resposta.json();


        if (resposta.ok) {

            if (estavaEditando) {

                mensagemCadastro.textContent =
                    "Produto atualizado com sucesso!";

            } else {

                mensagemCadastro.textContent =
                    "Produto cadastrado com sucesso!";
            }


            mensagemCadastro.className =
                "mensagem-sucesso";


            sairModoEdicao();


            await carregarProdutos();


            if (
                produtoIdAtualizado !== null
            ) {

                campoProduto.value =
                    produtoIdAtualizado;

                await carregarPrevisao(
                    produtoIdAtualizado
                );

                await carregarHistorico(
                    produtoIdAtualizado
                );
            }

        } else {

            mensagemCadastro.textContent =
                resultado.mensagem ||
                "Não foi possível salvar o produto.";

            mensagemCadastro.className =
                "mensagem-erro";
        }
    }
);


// -------------------------
// CANCELAR EDIÇÃO
// -------------------------

botaoCancelarEdicao.addEventListener(
    "click",
    function () {

        sairModoEdicao();

        mensagemCadastro.textContent = "";

        mensagemCadastro.className = "";
    }
);


// -------------------------
// PESQUISA
// -------------------------

const campoPesquisa =
    document.getElementById(
        "pesquisa-produto"
    );


function normalizarTexto(texto) {

    return texto
        .toLowerCase()
        .normalize("NFD")
        .replace(
            /[\u0300-\u036f]/g,
            ""
        );
}


campoPesquisa.addEventListener(
    "input",
    function () {

        const textoPesquisado =
            normalizarTexto(
                campoPesquisa.value
            );


        const produtosFiltrados =
            produtosCarregados.filter(
                function (produto) {

                    const nomeProduto =
                        normalizarTexto(
                            produto.nome
                        );

                    return nomeProduto.includes(
                        textoPesquisado
                    );
                }
            );


        preencherProdutos(
            produtosFiltrados
        );
    }
);


// -------------------------
// REGISTRO DE VENDA
// -------------------------

const formularioVenda =
    document.getElementById(
        "form-venda"
    );


const campoProdutoVenda =
    document.getElementById(
        "produto-venda"
    );


const campoQuantidadeVenda =
    document.getElementById(
        "quantidade-venda"
    );


campoProdutoVenda.addEventListener(
    "change",
    async function () {

        const produtoId =
            campoProdutoVenda.value;


        if (produtoId === "") {

            precoProdutoVendaAtual = 0;


            document.getElementById(
                "preco-venda"
            ).textContent = "-";


            document.getElementById(
                "estoque-venda"
            ).textContent = "-";


            document.getElementById(
                "total-venda"
            ).textContent = "-";


            return;
        }


        const resposta =
            await fetch(
                `/produtos/${produtoId}/completo`
            );


        const produto =
            await resposta.json();


        precoProdutoVendaAtual =
            Number(
                produto.preco_venda
            );


        document.getElementById(
            "preco-venda"
        ).textContent =
            precoProdutoVendaAtual.toFixed(2);


        document.getElementById(
            "estoque-venda"
        ).textContent =
            produto.estoque_atual;


        calcularTotalVenda();
    }
);


campoQuantidadeVenda.addEventListener(
    "input",
    calcularTotalVenda
);


function calcularTotalVenda() {

    const quantidade =
        parseInt(
            campoQuantidadeVenda.value
        );


    if (
        isNaN(quantidade) ||
        quantidade <= 0 ||
        precoProdutoVendaAtual === 0
    ) {

        document.getElementById(
            "total-venda"
        ).textContent = "-";

        return;
    }


    const total =
        precoProdutoVendaAtual *
        quantidade;


    document.getElementById(
        "total-venda"
    ).textContent =
        total.toFixed(2);
}


formularioVenda.addEventListener(
    "submit",
    async function (event) {

        event.preventDefault();


        const produtoId =
            parseInt(
                campoProdutoVenda.value
            );


        const quantidade =
            parseInt(
                campoQuantidadeVenda.value
            );


        const produtoDashboardSelecionado =
            campoProduto.value;


        const resposta =
            await fetch(
                "/vendas",
                {

                    method: "POST",

                    headers: {

                        "Content-Type":
                            "application/json"
                    },

                    body:
                        JSON.stringify({

                            produto_id:
                                produtoId,

                            quantidade:
                                quantidade
                        })
                }
            );


        const resultado =
            await resposta.json();


        const mensagem =
            document.getElementById(
                "mensagem-venda"
            );


        if (resposta.ok) {

            mensagem.textContent =
                `Venda registrada com sucesso! Total: R$ ${resultado.total.toFixed(2)}`;


            mensagem.className =
                "mensagem-sucesso";


            campoQuantidadeVenda.value =
                "";


            document.getElementById(
                "total-venda"
            ).textContent = "-";


            await carregarProdutos();


            campoProdutoVenda.value =
                produtoId;


            if (
                produtoDashboardSelecionado !== ""
            ) {

                campoProduto.value =
                    produtoDashboardSelecionado;
            }


            if (
                produtoDashboardSelecionado ==
                produtoId
            ) {

                await carregarPrevisao(
                    produtoId
                );

                await carregarHistorico(
                    produtoId
                );
            }


            const respostaProduto =
                await fetch(
                    `/produtos/${produtoId}/completo`
                );


            const produtoAtualizado =
                await respostaProduto.json();


            document.getElementById(
                "estoque-venda"
            ).textContent =
                produtoAtualizado.estoque_atual;


        } else {

            mensagem.textContent =
                resultado.detail ||
                "Não foi possível registrar a venda.";


            mensagem.className =
                "mensagem-erro";
        }
    }
);


// -------------------------
// ENTRADA DE ESTOQUE
// -------------------------

const formularioEstoque =
    document.getElementById(
        "form-estoque"
    );


const campoProdutoEstoque =
    document.getElementById(
        "produto-estoque"
    );


const campoQuantidadeEstoque =
    document.getElementById(
        "quantidade-estoque"
    );


campoProdutoEstoque.addEventListener(
    "change",
    async function () {

        const produtoId =
            campoProdutoEstoque.value;


        if (produtoId === "") {

            document.getElementById(
                "estoque-atual-entrada"
            ).textContent = "-";

            return;
        }


        const resposta =
            await fetch(
                `/produtos/${produtoId}/completo`
            );


        const produto =
            await resposta.json();


        document.getElementById(
            "estoque-atual-entrada"
        ).textContent =
            produto.estoque_atual;
    }
);


formularioEstoque.addEventListener(
    "submit",
    async function (event) {

        event.preventDefault();


        const produtoId =
            parseInt(
                campoProdutoEstoque.value
            );


        const quantidade =
            parseInt(
                campoQuantidadeEstoque.value
            );


        const produtoDashboardSelecionado =
            campoProduto.value;


        const resposta =
            await fetch(
                "/estoque/entrada",
                {

                    method: "POST",

                    headers: {

                        "Content-Type":
                            "application/json"
                    },

                    body:
                        JSON.stringify({

                            produto_id:
                                produtoId,

                            quantidade:
                                quantidade
                        })
                }
            );


        const resultado =
            await resposta.json();


        const mensagem =
            document.getElementById(
                "mensagem-estoque"
            );


        if (resposta.ok) {

            mensagem.textContent =
                `Estoque atualizado com sucesso! ${resultado.estoque_anterior} → ${resultado.estoque_atual}`;


            mensagem.className =
                "mensagem-sucesso";


            campoQuantidadeEstoque.value =
                "";


            await carregarProdutos();


            campoProdutoEstoque.value =
                produtoId;


            document.getElementById(
                "estoque-atual-entrada"
            ).textContent =
                resultado.estoque_atual;


            if (
                produtoDashboardSelecionado !== ""
            ) {

                campoProduto.value =
                    produtoDashboardSelecionado;
            }


            if (
                produtoDashboardSelecionado ==
                produtoId
            ) {

                await carregarPrevisao(
                    produtoId
                );
            }


            if (
                campoProdutoVenda.value ==
                produtoId
            ) {

                document.getElementById(
                    "estoque-venda"
                ).textContent =
                    resultado.estoque_atual;
            }


        } else {

            mensagem.textContent =
                resultado.detail ||
                "Não foi possível atualizar o estoque.";


            mensagem.className =
                "mensagem-erro";
        }
    }
);

// -------------------------
// ASSISTENTE
// -------------------------

const formularioAssistente =
    document.getElementById(
        "form-assistente"
    );


const campoPerguntaAssistente =
    document.getElementById(
        "pergunta-assistente"
    );


const chatAssistente =
    document.getElementById(
        "chat-assistente"
    );


function adicionarMensagemChat(
    autor,
    texto
) {

    const mensagem =
        document.createElement("div");


    mensagem.classList.add(
        "mensagem-chat"
    );


    if (autor === "usuario") {

        mensagem.classList.add(
            "usuario"
        );

    } else {

        mensagem.classList.add(
            "assistente"
        );
    }


    const titulo =
        document.createElement("strong");


    if (autor === "usuario") {

        titulo.textContent =
            "Você";

    } else {

        titulo.textContent =
            "Assistente";
    }


    const paragrafo =
        document.createElement("p");


    paragrafo.textContent =
        texto;


    mensagem.appendChild(
        titulo
    );


    mensagem.appendChild(
        paragrafo
    );


    chatAssistente.appendChild(
        mensagem
    );


    chatAssistente.scrollTop =
        chatAssistente.scrollHeight;
}


async function enviarPerguntaAssistente(
    pergunta
) {

    adicionarMensagemChat(
        "usuario",
        pergunta
    );


    campoPerguntaAssistente.value =
        "";


    try {

        const resposta =
            await fetch(
                "/assistente",
                {

                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body:
                        JSON.stringify({
                            pergunta:
                                pergunta
                        })
                }
            );


        const resultado =
            await resposta.json();


        if (resposta.ok) {

            adicionarMensagemChat(
                "assistente",
                resultado.resposta
            );

        } else {

            adicionarMensagemChat(
                "assistente",
                resultado.detail ||
                "Não foi possível responder."
            );
        }


    } catch (erro) {

        adicionarMensagemChat(
            "assistente",
            "Não foi possível conectar ao sistema."
        );
    }
}


formularioAssistente.addEventListener(
    "submit",
    async function (event) {

        event.preventDefault();


        const pergunta =
            campoPerguntaAssistente
                .value
                .trim();


        if (pergunta === "") {
            return;
        }


        await enviarPerguntaAssistente(
            pergunta
        );
    }
);


// -------------------------
// PERGUNTAS DE EXEMPLO
// -------------------------

const botoesPergunta =
    document.querySelectorAll(
        ".pergunta-exemplo"
    );


for (const botao of botoesPergunta) {

    botao.addEventListener(
        "click",
        async function () {

            const pergunta =
                botao.dataset.pergunta;


            await enviarPerguntaAssistente(
                pergunta
            );
        }
    );
}

// -------------------------
// MENU DE NAVEGAÇÃO
// -------------------------

const itensMenu =
    document.querySelectorAll(
        ".menu-item"
    );


const paginas =
    document.querySelectorAll(
        ".pagina"
    );


for (const item of itensMenu) {

    item.addEventListener(
        "click",
        function () {

            const paginaDestino =
                item.dataset.pagina;


            // Remove seleção do menu

            for (const botao of itensMenu) {

                botao.classList.remove(
                    "ativo"
                );
            }


            // Esconde todas as páginas

            for (const pagina of paginas) {

                pagina.classList.remove(
                    "ativa"
                );
            }


            // Ativa botão clicado

            item.classList.add(
                "ativo"
            );


            // Mostra página escolhida

            document.getElementById(
                paginaDestino
            ).classList.add(
                "ativa"
            );


            // Corrige tamanho do gráfico
            // caso ele já tenha sido criado

            if (
                paginaDestino ===
                "pagina-dashboard"
                &&
                graficoVendas !== null
            ) {

                setTimeout(
                    function () {

                        graficoVendas.resize();

                    },
                    50
                );
            }
        }
    );
}

// -------------------------
// INICIALIZAÇÃO
// -------------------------

carregarProdutos();