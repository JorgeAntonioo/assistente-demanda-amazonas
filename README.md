# Assistente Inteligente para Gestão e Previsão de Demanda

Projeto desenvolvido como Trabalho de Conclusão de Curso (TCC) com o objetivo de criar um assistente inteligente para auxiliar pequenos negócios na gestão de estoque e na previsão de demanda.

## Objetivo

O sistema pretende utilizar dados históricos de vendas e estoque para:

- acompanhar produtos e estoque;
- registrar vendas e entradas de estoque;
- identificar situações de estoque baixo;
- analisar o histórico de vendas;
- realizar previsões de demanda;
- auxiliar na tomada de decisão sobre reposição de produtos.

## Tecnologias

Até o momento, o projeto utiliza:

- Python
- PostgreSQL
- Psycopg
- python-dotenv
- Visual Studio Code

Outras tecnologias poderão ser adicionadas durante o desenvolvimento.

## Estrutura atual

```text
assistente-demanda-amazonas/
├── sql/
│   └── assistente_demanda.sql
├── .env.example
├── .gitignore
├── README.md
└── teste_conexao.py

## Banco de dados

A primeira versão funcional do banco possui estruturas para:

- produtos;
- vendas;
- itens de venda;
- entradas de estoque;
- controle automático de estoque;
- validação de estoque disponível;
- consultas e views para análise das vendas.

O arquivo `sql/assistente_demanda.sql` contém a estrutura e os dados de teste utilizados atualmente no projeto.

## Configuração

Crie um arquivo `.env` na pasta principal do projeto seguindo o modelo disponível em `.env.example`:

```env
DB_HOST=localhost
DB_NAME=assistente_demanda
DB_USER=postgres
DB_PASSWORD=sua_senha
```

Cada integrante deve utilizar as próprias credenciais do PostgreSQL.

## Dependências atuais

Instale as bibliotecas necessárias com:

```bash
python -m pip install "psycopg[binary]" python-dotenv
```

## Teste de conexão

Com o PostgreSQL configurado e o banco criado, execute:

```bash
python teste_conexao.py
```

O programa realiza a conexão com o PostgreSQL e consulta dados cadastrados no banco.

## Status do projeto

### Concluído

- Estrutura inicial do banco de dados
- Relacionamentos e validações
- Controle automático de movimentação de estoque
- Views para análise
- Dados históricos para testes de integração
- Integração inicial entre Python e PostgreSQL

### Em desenvolvimento

- Organização do backend
- Processamento e preparação dos dados
- Previsão de demanda
- Recomendações de reposição
- Interface do sistema
- Assistente inteligente
- Testes e documentação final

## Observação

Os dados presentes atualmente no banco são utilizados para desenvolvimento e testes de integração. Uma base histórica maior será preparada posteriormente para o desenvolvimento e avaliação dos modelos de previsão de demanda.