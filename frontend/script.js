async function carregarProdutos() {
    const resposta = await fetch("/produtos");
    const produtos = await resposta.json();

    const campoProduto = document.getElementById("produto");

    for (const produto of produtos) {
        const opcao = document.createElement("option");

        opcao.value = produto.id;
        opcao.textContent = produto.nome;

        campoProduto.appendChild(opcao);
    }
}


async function carregarPrevisao(produtoId) {
    const resposta = await fetch(`/previsao/${produtoId}`);
    const dados = await resposta.json();

    document.getElementById("estoque-atual").textContent =
        dados.estoque_atual;

    document.getElementById("estoque-minimo").textContent =
        dados.estoque_minimo;

    document.getElementById("data-previsao").textContent =
        dados.data_previsao;

    document.getElementById("demanda-prevista").textContent =
        dados.demanda_prevista;

    document.getElementById("recomendacao").textContent =
        dados.recomendacao;

    document.getElementById("quantidade-compra").textContent =
        dados.quantidade_sugerida_compra;
}


const campoProduto = document.getElementById("produto");

campoProduto.addEventListener("change", function () {
    const produtoId = campoProduto.value;

    if (produtoId !== "") {
        carregarPrevisao(produtoId);
    }
});


carregarProdutos();