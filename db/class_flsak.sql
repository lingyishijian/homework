--
-- PostgreSQL database dump
--

\restrict a2U2uFGlUAofoOiisphu44aIosInGliNVQbQZK6bJLEQgNvJzSBgzfE6W8bq25f

-- Dumped from database version 19.0
-- Dumped by pg_dump version 19.0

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

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: alembic_version; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.alembic_version (
    version_num character varying(32) NOT NULL
);


--
-- Name: app_user; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.app_user (
    id integer NOT NULL,
    username character varying(50) NOT NULL,
    password_hash character varying(255) NOT NULL,
    role character varying(20) NOT NULL,
    created_at timestamp without time zone
);


--
-- Name: app_user_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.app_user_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: app_user_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.app_user_id_seq OWNED BY public.app_user.id;


--
-- Name: donor; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.donor (
    id integer NOT NULL,
    code character varying(20) NOT NULL,
    name character varying(50) NOT NULL,
    gender character varying(4) NOT NULL,
    age integer,
    disease_type character varying(50) NOT NULL,
    created_at timestamp without time zone
);


--
-- Name: COLUMN donor.code; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.donor.code IS '供体编号';


--
-- Name: COLUMN donor.name; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.donor.name IS '姓名';


--
-- Name: donor_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.donor_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: donor_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.donor_id_seq OWNED BY public.donor.id;


--
-- Name: sample; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.sample (
    id integer NOT NULL,
    donor_id integer NOT NULL,
    sample_type character varying(30) NOT NULL,
    volume_ml numeric(8,2),
    collected_on date,
    storage_location character varying(50)
);


--
-- Name: COLUMN sample.sample_type; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.sample.sample_type IS '样本类型，如血清/血浆/组织';


--
-- Name: sample_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.sample_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: sample_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.sample_id_seq OWNED BY public.sample.id;


--
-- Name: app_user id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.app_user ALTER COLUMN id SET DEFAULT nextval('public.app_user_id_seq'::regclass);


--
-- Name: donor id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.donor ALTER COLUMN id SET DEFAULT nextval('public.donor_id_seq'::regclass);


--
-- Name: sample id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.sample ALTER COLUMN id SET DEFAULT nextval('public.sample_id_seq'::regclass);


--
-- Data for Name: alembic_version; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.alembic_version (version_num) FROM stdin;
adcd7823bb13
\.


--
-- Data for Name: app_user; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.app_user (id, username, password_hash, role, created_at) FROM stdin;
1	admin	scrypt:32768:8:1$HGphlYJWezEYyhDt$fac3f9e9e798043230299e76e1964d34a00d5b5ec4a8b175ffc603f376d00d1c8f5f18307d3b436f333d57d4dbff135ef67021a75d7b30ccb1c12be7f696939a	admin	2026-11-27 11:09:37.473177
2	technician	scrypt:32768:8:1$8Pe00DiR3ojfmtk9$cb33786274e9b177257af8aae6edafeba0ed015895cfa0faf21395c455e566eadeb47319848be51dbe81484db0da34284e18e58342c9d414b578cd34ed7c54db	technician	2026-11-27 11:09:37.761203
3	viewer	scrypt:32768:8:1$puxI7HZ2WY0EJYzS$1e918bc159039e26d3edb614ba429f3a1804c6e258ebb30c0c4e7dd6b75cc3e8eb0e6c6f047727da8d50189ff91507a96c1fcd617ff871d21e15a9fc11bcea4d	viewer	2026-11-27 11:09:38.047218
\.


--
-- Data for Name: donor; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.donor (id, code, name, gender, age, disease_type, created_at) FROM stdin;
1	D001	张伟	男	45	2型糖尿病	2026-11-27 11:09:39.356113
2	D002	李娜	女	38	乳腺癌	2026-11-27 11:09:39.356113
3	D003	王强	男	52	高血压	2026-11-27 11:09:39.356113
4	D004	刘敏	女	29	甲状腺结节	2026-11-27 11:09:39.356113
5	D005	陈杰	男	61	2型糖尿病	2026-11-27 11:09:39.356113
6	D006	杨帆	女	34	乳腺癌	2026-11-27 11:09:39.356113
7	D007	赵磊	男	47	冠心病	2026-11-27 11:09:39.356113
8	D008	周静	女	41	高血压	2026-11-27 11:09:39.356113
9	D009	吴涛	男	56	慢性肾病	2026-11-27 11:09:39.356113
10	D010	郑雪	女	33	甲状腺结节	2026-11-27 11:09:39.356113
11	D011	孙鹏	男	44	2型糖尿病	2026-11-27 11:09:39.356113
12	D012	马丽	女	50	冠心病	2026-11-27 11:09:39.356113
\.


--
-- Data for Name: sample; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.sample (id, donor_id, sample_type, volume_ml, collected_on, storage_location) FROM stdin;
1	1	血浆	2.76	2026-01-01	液氮罐-3-C2
2	2	组织	4.03	2026-01-08	液氮罐-3-C8
3	2	组织	1.58	2026-01-08	液氮罐-3-A2
4	3	全血	2.52	2026-01-15	液氮罐-3-B6
5	3	血清	2.29	2026-01-15	液氮罐-2-B7
6	3	全血	3.75	2026-01-15	液氮罐-1-C9
7	4	血浆	2.56	2026-01-22	液氮罐-3-C5
8	4	全血	4.32	2026-01-22	液氮罐-2-B8
9	4	组织	0.91	2026-01-22	液氮罐-3-C8
10	5	组织	2.78	2026-01-29	液氮罐-3-B7
11	6	组织	3.04	2026-02-05	液氮罐-2-C9
12	6	全血	3.09	2026-02-05	液氮罐-1-A9
13	6	全血	3.73	2026-02-05	液氮罐-2-B3
14	7	血清	4.32	2026-02-12	液氮罐-1-C8
15	7	组织	3.72	2026-02-12	液氮罐-3-B9
16	7	组织	3.51	2026-02-12	液氮罐-2-C9
17	7	组织	4.12	2026-02-12	液氮罐-2-B4
18	8	血浆	0.54	2026-02-19	液氮罐-1-C8
19	8	组织	2.12	2026-02-19	液氮罐-1-B8
20	8	组织	2.80	2026-02-19	液氮罐-2-B9
21	9	血浆	1.92	2026-02-26	液氮罐-1-B9
22	10	组织	4.65	2026-03-05	液氮罐-1-B8
23	10	全血	3.42	2026-03-05	液氮罐-2-B2
24	10	血清	3.86	2026-03-05	液氮罐-2-A8
25	11	全血	0.50	2026-03-12	液氮罐-3-C2
26	12	血清	1.04	2026-03-19	液氮罐-1-C5
27	12	血浆	1.20	2026-03-19	液氮罐-2-C8
\.


--
-- Name: app_user_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.app_user_id_seq', 3, true);


--
-- Name: donor_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.donor_id_seq', 14, true);


--
-- Name: sample_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.sample_id_seq', 27, true);


--
-- Name: alembic_version alembic_version_pkc; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.alembic_version
    ADD CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num);


--
-- Name: app_user app_user_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.app_user
    ADD CONSTRAINT app_user_pkey PRIMARY KEY (id);


--
-- Name: app_user app_user_username_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.app_user
    ADD CONSTRAINT app_user_username_key UNIQUE (username);


--
-- Name: donor donor_code_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.donor
    ADD CONSTRAINT donor_code_key UNIQUE (code);


--
-- Name: donor donor_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.donor
    ADD CONSTRAINT donor_pkey PRIMARY KEY (id);


--
-- Name: sample sample_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.sample
    ADD CONSTRAINT sample_pkey PRIMARY KEY (id);


--
-- Name: ix_donor_disease_type; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_donor_disease_type ON public.donor USING btree (disease_type);


--
-- Name: ix_sample_donor_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_sample_donor_id ON public.sample USING btree (donor_id);


--
-- Name: sample sample_donor_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.sample
    ADD CONSTRAINT sample_donor_id_fkey FOREIGN KEY (donor_id) REFERENCES public.donor(id) ON DELETE CASCADE;


--
-- PostgreSQL database dump complete
--

\unrestrict a2U2uFGlUAofoOiisphu44aIosInGliNVQbQZK6bJLEQgNvJzSBgzfE6W8bq25f

