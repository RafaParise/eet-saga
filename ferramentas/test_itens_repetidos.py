"""itens_repetidos.py: repetido e a mesma regra com o mesmo nome; item de historia nunca sai; efeito sem funcao e so o que da para afirmar."""
import collections
import struct
from types import SimpleNamespace

import itens_repetidos as ir

E0 = {"op": 0, "alvo": 1, "p1": 0, "p2": 0, "tempo": 2, "resist": 0, "dur": 0, "prob": (0, 100), "rec": "", "dados": (0, 0), "save": 0, "bonus": 0, "esp": 0}


def ef(**k):
    return E0 | k


def itm(cat=10, marcas=4, preco=0, icone=b"", desenho=b"  "):
    d = bytearray(0x72)
    d[:8] = b"ITM V1  "
    struct.pack_into("<IH", d, 0x18, marcas, cat)
    d[0x22:0x24] = desenho
    struct.pack_into("<I", d, 0x34, preco)
    d[0x3A:0x3A + len(icone)] = icone
    struct.pack_into("<IHIHH", d, 0x64, 0x72, 0, 0x72, 0, 0)
    return bytes(d)


def base(itens, spl=(), oque=None, **k):
    """itens = {nome: (bytes, [efeitos ao vestir])}"""
    b = SimpleNamespace(itm={n: d for n, (d, _) in itens.items()}, efs={n: [("vestir", e) for e in v] for n, (_, v) in itens.items()}, eff={}, magia={}, oque=oque or {}, lojas=set(), linhas=set(),
                        fichas=collections.defaultdict(set), racas={1}, tem={"spl": set(spl), "itm": set(itens), "eff": set(), "cre": set()}, nome_itm=lambda n: "Anel", **k)
    return b


def iguais(b, x, y, **k):
    c = ir.classes(b, {}, **({"visual": False} | k))
    return c[x] == c[y]


def test_regra_igual_apesar_de_preco_icone_e_som():
    b = base({"a": (itm(17, preco=5, icone=b"IA"), [ef(p1=1)]), "b": (itm(17, preco=9, icone=b"IB"), [ef(p1=1), ef(op=174, rec="SOM")]), "c": (itm(17), [ef(p1=2)])})
    assert iguais(b, "a", "b") and not iguais(b, "a", "c") and not iguais(b, "a", "b", visual=True)


def test_item_que_so_tem_cor_se_compara_pela_cor():
    b = base({"a": (itm(9), [ef(op=7, p1=3)]), "b": (itm(9), [ef(op=7, p1=4)])})
    assert not iguais(b, "a", "b")


def test_bolsa_e_linha_de_sorteio_tem_nome_como_regra():
    b = base({"a": (itm(36), []), "b": (itm(36), []), "c": (itm(), []), "d": (itm(), [])})
    assert iguais(b, "a", "b") and iguais(b, "c", "d")
    b.lojas, b.linhas = {"a", "b"}, {"c"}
    assert not iguais(b, "a", "b") and not iguais(b, "c", "d")


def test_cria_a_si_mesmo_e_a_mesma_regra():
    b = base({"a": (itm(), [ef(op=122, rec="A")]), "b": (itm(), [ef(op=122, rec="B")]), "c": (itm(), [ef(op=122, rec="B")])})
    assert iguais(b, "a", "b") and not iguais(b, "a", "c")


def test_sem_funcao():
    b = base({"a": (itm(), [])}, spl={"oco", "bom"}, oque={"oco": "nada", "bom": "regra"})
    b.fichas[4], b.fichas[8] = {5}, {0x13}
    f = lambda **k: (ir.sem_funcao(b, ef(**k), ao_vestir=k.pop("vestir", False)) or ("",))[0]  # noqa: E731
    assert f(op=347) == "codigo vazio" and f(op=54) == "soma zero" and f(op=54, p1=1) == "" and f(op=0, p2=16) == ""
    assert f(op=23) == ""  # moral: 0 e 0 devolvem a moral a 10
    assert f(op=135) == ""  # sem criatura, desfaz a transformacao
    assert f(op=146, rec="NAOHA") == "falta o recurso" and f(op=146, rec="oco") == "feitico vazio" and f(op=146, rec="bom") == ""
    assert f(op=206, rec="naoha") == "nome que nao existe" and f(op=206, rec="bom") == ""
    assert f(op=54, p1=1, prob=(50, 10)) == "chance impossivel" and f(op=54, p1=1, dados=(3, 9)) == "nivel impossivel"
    assert f(op=219, p1=9, p2=4) == "alvo que ninguem e" and f(op=219, p1=5, p2=4) == "" and f(op=219, p1=1, p2=4) == ""
    assert f(op=219, p1=3, p2=8) == "" and f(op=219, p1=1, p2=8) == "alvo que ninguem e"  # 3 = qualquer mau
    assert ir.sem_funcao(b, ef(op=20, tempo=0), ao_vestir=True)[0] == "acaba ao vestir" and not ir.sem_funcao(b, ef(op=20, tempo=0))


def test_dobrado_so_no_mesmo_lugar_e_no_que_e_sim_ou_nao():
    x = ef(op=101, p2=24)
    assert ir.dobrados([("vestir", x), ("vestir", dict(x)), (0, x), ("vestir", ef(op=54, p1=1)), ("vestir", ef(op=54, p1=1))]) == [("vestir", 101)]


def mundo(origem, usa, procurado=(), nomes=None):
    b = base({n: (itm(), []) for n in origem})
    return {"base": b, "origem": origem, "usa": usa, "vivo": ir.alcancados(usa), "procurado": set(procurado), "tudo": dict.fromkeys(origem, 0), "ja_decidido": lambda n: None}


def test_decisao():
    r = mundo({"ring06": "BG2", "copia": "msfm", "solto": "msfm", "norte": "iwd1_eet", "lido": "msfm"}, {n: {("loja", "x")} for n in ("ring06", "copia", "norte", "lido")}, {"lido"})
    d = ir.decidir(["copia", "lido", "norte", "ring06", "solto"], r, {})
    assert d["ring06"][0] == "fica" and d["copia"] == ("junta", "ring06") and d["solto"][0] == "sai" and d["norte"][0] == d["lido"][0] == "fica"


def test_historia_nunca_sai_nem_solta():
    r = mundo({"iw": "iwd2_eet", "ub1": "ub", "semrastro": "sem registro", "x": "stratagems"}, {})
    d = ir.decidir_todos(r | {"repetidos": []}, {})
    assert {n: q[0] for n, q in d.items()} == {"iw": "fica", "ub1": "fica", "semrastro": "fica", "x": "sai"}


def test_quem_so_e_citado_ou_apagado_nao_esta_em_uso():
    assert ir.alcancados({"a": {("cita", "x")}, "b": {("tira", "x")}, "c": {("nota", "x")}, "d": {("ficha", "x")}, "e": {("item", "d")}, "f": {("item", "a")}}) == {"d", "e"}


def test_texto_que_promete_a_mais():
    b = base({"a": (itm(), [ef(op=166, p1=15)]), "b": (itm(), [ef(op=166, p1=25)])}, l=SimpleNamespace(txt=lambda i: "ESTATÍSTICAS:\n- Resistência à Magia: +25%"))
    assert ir.texto_sem_efeito(b, "a") == ["Resistência à Magia: +25%"] and not ir.texto_sem_efeito(b, "b")


def test_o_que_falta_nao_cobra_o_que_ninguem_usa_no_arquivo_comprado():
    r = {"origem": {"a": "BG2", "b": "BG2", "c": "mod", "d": "mod", "e": "mod"}, "vivo": {"b"}, "sem": {("dobrado", "206"): ["a", "b"], ("soma zero", "0"): ["c"]}, "texto": {"a": ["x"], "b": ["x"]}}
    dec = {"a": ("sai", ""), "b": ("fica", ""), "c": ("fica", ""), "d": ("sai", ""), "e": ("junta", "b")}
    assert ir.o_que_falta(r, dec) == {"junta": ["e"], "sai": ["d"], "sem funcao": ["b", "c"], "texto": ["b"]}
    assert ir.o_que_falta(r | {"sem": {}, "texto": {"a": ["x"]}}, dec, {"d", "e"}) == {}
