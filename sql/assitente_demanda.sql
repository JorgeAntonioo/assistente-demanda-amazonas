--
-- PostgreSQL database dump
--

\restrict BAjSqObUkAab0Z7zQhAkvjYqZ8gQm93U4JfvePEOX6Hz3IS8SNJFZgTwn7EG3OG

-- Dumped from database version 18.6
-- Dumped by pg_dump version 18.6

-- Started on 2026-09-13 18:58:24

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- TOC entry 231 (class 1255 OID 16541)
-- Name: adicionar_estoque(); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.adicionar_estoque() RETURNS trigger
    LANGUAGE plpgsql
    AS $$
BEGIN
	UPDATE produtos
	SET estoque_atual = 
estoque_atual + NEW.quantidade
	WHERE id = NEW.produto_id;

	RETURN NEW;
END;
$$;


--
-- TOC entry 230 (class 1255 OID 16501)
-- Name: baixar_estoque(); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.baixar_estoque() RETURNS trigger
    LANGUAGE plpgsql
    AS $$
DECLARE
	estoque_disponivel INTEGER;
BEGIN
	SELECT estoque_atual
	INTO estoque_disponivel
	FROM produtos
	WHERE id = NEW.produto_id
	FOR UPDATE;

	IF estoque_disponivel < NEW.quantidade THEN
		RAISE EXCEPTION
		'Estoque insuficiente. Disponível: %, Solicitado: %.',
		estoque_disponivel,
		NEW.quantidade;
		END IF;

		UPDATE produtos
		SET estoque_atual = estoque_atual - NEW.quantidade
		WHERE id = NEW.produto_id;

		RETURN NEW;
	END;
	$$;


SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- TOC entry 229 (class 1259 OID 16524)
-- Name: entradas_estoque; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.entradas_estoque (
    id integer NOT NULL,
    produto_id integer NOT NULL,
    quantidade integer NOT NULL,
    data_entrada timestamp without time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    CONSTRAINT chk_entrada_quantidade CHECK ((quantidade > 0))
);


--
-- TOC entry 228 (class 1259 OID 16523)
-- Name: entradas_estoque_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.entradas_estoque_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- TOC entry 5076 (class 0 OID 0)
-- Dependencies: 228
-- Name: entradas_estoque_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.entradas_estoque_id_seq OWNED BY public.entradas_estoque.id;


--
-- TOC entry 224 (class 1259 OID 16474)
-- Name: itens_venda; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.itens_venda (
    id integer NOT NULL,
    venda_id integer NOT NULL,
    produto_id integer NOT NULL,
    quantidade integer NOT NULL,
    preco_unitario numeric(10,2) NOT NULL,
    CONSTRAINT chk_itens_venda_preco_unitario CHECK ((preco_unitario >= (0)::numeric)),
    CONSTRAINT chk_itens_venda_quantidade CHECK ((quantidade > 0))
);


--
-- TOC entry 223 (class 1259 OID 16473)
-- Name: itens_venda_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.itens_venda_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- TOC entry 5077 (class 0 OID 0)
-- Dependencies: 223
-- Name: itens_venda_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.itens_venda_id_seq OWNED BY public.itens_venda.id;


--
-- TOC entry 220 (class 1259 OID 16449)
-- Name: produtos; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.produtos (
    id integer NOT NULL,
    nome character varying(150) NOT NULL,
    categoria character varying(100),
    preco_venda numeric(10,2) NOT NULL,
    custo_unitario numeric(10,2) NOT NULL,
    estoque_atual integer DEFAULT 0 NOT NULL,
    estoque_minimo integer DEFAULT 0 NOT NULL,
    CONSTRAINT chk_produtos_custo_unitario CHECK ((custo_unitario >= (0)::numeric)),
    CONSTRAINT chk_produtos_estoque_atual CHECK ((estoque_atual >= 0)),
    CONSTRAINT chk_produtos_estoque_minimo CHECK ((estoque_minimo >= 0)),
    CONSTRAINT chk_produtos_preco_venda CHECK ((preco_venda >= (0)::numeric))
);


--
-- TOC entry 219 (class 1259 OID 16448)
-- Name: produtos_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.produtos_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- TOC entry 5078 (class 0 OID 0)
-- Dependencies: 219
-- Name: produtos_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.produtos_id_seq OWNED BY public.produtos.id;


--
-- TOC entry 222 (class 1259 OID 16464)
-- Name: vendas; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.vendas (
    id integer NOT NULL,
    data_venda timestamp without time zone DEFAULT CURRENT_TIMESTAMP NOT NULL
);


--
-- TOC entry 221 (class 1259 OID 16463)
-- Name: vendas_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.vendas_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- TOC entry 5079 (class 0 OID 0)
-- Dependencies: 221
-- Name: vendas_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.vendas_id_seq OWNED BY public.vendas.id;


--
-- TOC entry 226 (class 1259 OID 16507)
-- Name: vw_resumo_vendas; Type: VIEW; Schema: public; Owner: -
--

CREATE VIEW public.vw_resumo_vendas AS
 SELECT produtos.id,
    produtos.nome,
    sum(itens_venda.quantidade) AS quantidade_vendida,
    sum(((itens_venda.quantidade)::numeric * itens_venda.preco_unitario)) AS faturamento
   FROM (public.itens_venda
     JOIN public.produtos ON ((itens_venda.produto_id = produtos.id)))
  GROUP BY produtos.id, produtos.nome;


--
-- TOC entry 225 (class 1259 OID 16503)
-- Name: vw_status_estoque; Type: VIEW; Schema: public; Owner: -
--

CREATE VIEW public.vw_status_estoque AS
 SELECT id,
    nome,
    estoque_atual,
    estoque_minimo,
        CASE
            WHEN (estoque_atual <= estoque_minimo) THEN 'Crítico'::text
            WHEN (estoque_atual <= (estoque_minimo * 2)) THEN 'Baixo'::text
            ELSE 'Normal'::text
        END AS status_estoque
   FROM public.produtos;


--
-- TOC entry 227 (class 1259 OID 16512)
-- Name: vw_vendas_diarias_produto; Type: VIEW; Schema: public; Owner: -
--

CREATE VIEW public.vw_vendas_diarias_produto AS
 SELECT date(vendas.data_venda) AS data,
    produtos.id AS produto_id,
    produtos.nome,
    sum(itens_venda.quantidade) AS quantidade_vendida,
    sum(((itens_venda.quantidade)::numeric * itens_venda.preco_unitario)) AS faturamento
   FROM ((public.vendas
     JOIN public.itens_venda ON ((vendas.id = itens_venda.venda_id)))
     JOIN public.produtos ON ((itens_venda.produto_id = produtos.id)))
  GROUP BY (date(vendas.data_venda)), produtos.id, produtos.nome;


--
-- TOC entry 4891 (class 2604 OID 16527)
-- Name: entradas_estoque id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.entradas_estoque ALTER COLUMN id SET DEFAULT nextval('public.entradas_estoque_id_seq'::regclass);


--
-- TOC entry 4890 (class 2604 OID 16477)
-- Name: itens_venda id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.itens_venda ALTER COLUMN id SET DEFAULT nextval('public.itens_venda_id_seq'::regclass);


--
-- TOC entry 4885 (class 2604 OID 16452)
-- Name: produtos id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.produtos ALTER COLUMN id SET DEFAULT nextval('public.produtos_id_seq'::regclass);


--
-- TOC entry 4888 (class 2604 OID 16467)
-- Name: vendas id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.vendas ALTER COLUMN id SET DEFAULT nextval('public.vendas_id_seq'::regclass);


--
-- TOC entry 5070 (class 0 OID 16524)
-- Dependencies: 229
-- Data for Name: entradas_estoque; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.entradas_estoque (id, produto_id, quantidade, data_entrada) FROM stdin;
2	1	200	2026-09-13 11:17:40.824301
3	2	150	2026-09-13 11:17:40.824301
\.


--
-- TOC entry 5068 (class 0 OID 16474)
-- Dependencies: 224
-- Data for Name: itens_venda; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.itens_venda (id, venda_id, produto_id, quantidade, preco_unitario) FROM stdin;
1	1	1	3	2.50
2	1	2	2	6.50
13	2	1	4	2.50
14	2	2	3	6.50
15	3	1	5	2.50
16	4	1	4	2.50
17	5	1	6	2.50
18	6	1	5	2.50
19	7	1	7	2.50
20	8	1	6	2.50
21	9	1	8	2.50
22	10	1	7	2.50
23	3	2	3	6.50
24	4	2	4	6.50
25	5	2	2	6.50
26	6	2	5	6.50
27	7	2	4	6.50
28	8	2	3	6.50
29	9	2	6	6.50
30	10	2	5	6.50
\.


--
-- TOC entry 5064 (class 0 OID 16449)
-- Dependencies: 220
-- Data for Name: produtos; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.produtos (id, nome, categoria, preco_venda, custo_unitario, estoque_atual, estoque_minimo) FROM stdin;
1	Água Mineral 500ml	Bebidas	2.50	1.20	198	15
2	Bolacha	Comidas	6.50	5.50	145	5
\.


--
-- TOC entry 5066 (class 0 OID 16464)
-- Dependencies: 222
-- Data for Name: vendas; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.vendas (id, data_venda) FROM stdin;
1	2026-09-03 12:03:41.30053
2	2026-09-04 10:30:00
3	2026-09-05 10:00:00
4	2026-09-06 10:00:00
5	2026-09-07 10:00:00
6	2026-09-08 10:00:00
7	2026-09-09 10:00:00
8	2026-09-10 10:00:00
9	2026-09-11 10:00:00
10	2026-09-12 10:00:00
\.


--
-- TOC entry 5080 (class 0 OID 0)
-- Dependencies: 228
-- Name: entradas_estoque_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.entradas_estoque_id_seq', 3, true);


--
-- TOC entry 5081 (class 0 OID 0)
-- Dependencies: 223
-- Name: itens_venda_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.itens_venda_id_seq', 30, true);


--
-- TOC entry 5082 (class 0 OID 0)
-- Dependencies: 219
-- Name: produtos_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.produtos_id_seq', 2, true);


--
-- TOC entry 5083 (class 0 OID 0)
-- Dependencies: 221
-- Name: vendas_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.vendas_id_seq', 10, true);


--
-- TOC entry 4907 (class 2606 OID 16535)
-- Name: entradas_estoque entradas_estoque_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.entradas_estoque
    ADD CONSTRAINT entradas_estoque_pkey PRIMARY KEY (id);


--
-- TOC entry 4905 (class 2606 OID 16484)
-- Name: itens_venda itens_venda_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.itens_venda
    ADD CONSTRAINT itens_venda_pkey PRIMARY KEY (id);


--
-- TOC entry 4901 (class 2606 OID 16462)
-- Name: produtos produtos_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.produtos
    ADD CONSTRAINT produtos_pkey PRIMARY KEY (id);


--
-- TOC entry 4903 (class 2606 OID 16472)
-- Name: vendas vendas_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.vendas
    ADD CONSTRAINT vendas_pkey PRIMARY KEY (id);


--
-- TOC entry 4912 (class 2620 OID 16542)
-- Name: entradas_estoque trg_adicionar_estoque; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_adicionar_estoque AFTER INSERT ON public.entradas_estoque FOR EACH ROW EXECUTE FUNCTION public.adicionar_estoque();


--
-- TOC entry 4911 (class 2620 OID 16502)
-- Name: itens_venda trigger_baixar_estoque; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trigger_baixar_estoque AFTER INSERT ON public.itens_venda FOR EACH ROW EXECUTE FUNCTION public.baixar_estoque();


--
-- TOC entry 4910 (class 2606 OID 16536)
-- Name: entradas_estoque fk_entrada_produto; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.entradas_estoque
    ADD CONSTRAINT fk_entrada_produto FOREIGN KEY (produto_id) REFERENCES public.produtos(id);


--
-- TOC entry 4908 (class 2606 OID 16490)
-- Name: itens_venda fk_item_produto; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.itens_venda
    ADD CONSTRAINT fk_item_produto FOREIGN KEY (produto_id) REFERENCES public.produtos(id);


--
-- TOC entry 4909 (class 2606 OID 16485)
-- Name: itens_venda fk_item_venda; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.itens_venda
    ADD CONSTRAINT fk_item_venda FOREIGN KEY (venda_id) REFERENCES public.vendas(id);


-- Completed on 2026-09-13 18:58:25

--
-- PostgreSQL database dump complete
--

\unrestrict BAjSqObUkAab0Z7zQhAkvjYqZ8gQm93U4JfvePEOX6Hz3IS8SNJFZgTwn7EG3OG

