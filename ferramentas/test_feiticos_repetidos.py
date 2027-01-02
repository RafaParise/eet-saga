"""feiticos_repetidos.py: gemeo e quem faz a mesma coisa pela cadeia inteira; citar item ou criatura do proprio nome nao faz gemeo."""
import struct
from types import SimpleNamespace

import feiticos_repetidos as f
import habilidades_originais as h


def spl(*efs, proj=1):
    d = bytearray(0x9A)
    d[:8] = b"SPL V1  "
    struct.pack_into("<IHIHH", d, 0x64, 0x72, 1, 0x9A, 0, 0)
    struct.pack_into("<HH", d, 0x72 + 0x1E, len(efs), 0)
    struct.pack_into("<H", d, 0x98, proj)
    for op, p1, p2, rec in efs:
        e = bytearray(48)
        struct.pack_into("<HBBii", e, 0, op, 1, 0, p1, p2)
        e[18] = 100
        e[20:28] = rec.encode().ljust(8, b"\0")
        d += e
    return bytes(d)


def base(eff=(), **s):
    return SimpleNamespace(spl=s, magia={n: h.magia(d) for n, d in s.items()}, eff=dict(eff))


def grupos(b, **k):
    return f.juntos(f.classes(b, **({"visual": True} | k)), b.spl)


def test_cadeia_igual_e_gemea_e_a_diferente_nao():
    b = base(a=spl((146, 0, 1, "a2")), b=spl((146, 0, 1, "b2")), c=spl((146, 0, 1, "c2")), a2=spl((17, 5, 0, "")), b2=spl((17, 5, 0, "")), c2=spl((17, 6, 0, "")))
    assert grupos(b) == [["a", "b"], ["a2", "b2"]]
    assert ["a", "b", "c"] in grupos(b, visual=False, numeros=False)


def test_barrar_a_si_mesmo_e_a_mesma_regra():
    assert grupos(base(a=spl((206, 0, 0, "A")), b=spl((206, 0, 0, "B")))) == [["a", "b"]]


def test_item_e_criatura_do_proprio_nome_nao_fazem_gemeo():
    assert not grupos(base(ax1=spl((112, 1, 0, "AX1")), ax2=spl((112, 1, 0, "AX2"))))
    assert not grupos(base(troll=spl((151, 0, 0, "TROLL")), bicho=spl((151, 0, 0, "BICHO"))))


def test_so_a_luz_muda():
    b = base(a=spl((17, 5, 0, ""), (141, 0, 2, "")), b=spl((17, 5, 0, ""), (141, 0, 9, "")))
    assert not grupos(b) and grupos(b, visual=False) == [["a", "b"]]


def test_quem_so_e_barrado_esta_solto():
    b = base(a=spl((206, 0, 0, "b")), b=spl((17, 5, 0, "")), c=spl((146, 0, 1, "d")), d=spl((17, 1, 0, "")))
    usa = {"b": {("barra", "a")}, "c": {("ficha", "bicho")}, "d": {("feitico", "c")}}
    assert f.alcancados(b, usa) == {"c", "d"}


def test_menu_do_proprio_nome_nao_faz_gemeo():
    assert not grupos(base(m1=spl((214, 0, 0, "M1")), m2=spl((214, 0, 0, "M2"))))


def test_decisao():
    b = SimpleNamespace(nome=lambda n: "Nome" if n == "uvab02" else "")
    m = {"familias": [{"padrao": "^uv", "sem_nome": True, "barra_a_si": True, "motivo": "peca"}], "juntar": [["sppr301", "dwap301"]], "grupos": {"x,y": "z"}}
    usa = {n: {("barra", n)} for n in ("uvab01", "uvcd01", "uvab02")}
    assert f.decisao(["uvab01", "uvcd01"], m, b, usa) == "fica: peca"
    assert f.decisao(["uvab01", "uvab02"], m, b, usa) is None and f.decisao(["uvab01", "uvcd09"], m, b, usa) is None
    assert f.decisao(["dwap301", "sppr301"], m, b, usa) == "junta: sppr301" and f.decisao(["x", "y"], m, b, usa) == "fica: z"
    m["grupos"]["p,q,r,s"] = "auras"
    assert f.decisao(["p", "q", "r"], m, b, usa) == "fica: auras" and f.decisao(["p", "t"], m, b, usa) is None  # o que restou do grupo decidido; com um novo no meio, falta decidir


def test_conversa_com_parentese_no_meio():
    x = f.citados_na_conversa(b'ReallyForceSpell(LastTalkedToBy(),DECK_SUN)\r\nSpell(Player1,2112)\r\nGiveGoldForce(3000)')
    assert b"DECK_SUN" in x and b"2112" in x and b"3000" not in x


def test_o_que_a_biblioteca_nossa_lanca_conta(tmp_path):
    (tmp_path / "uvpoder.txt").write_text("preciso 4 12 12 1 UVSW05\n")
    (tmp_path / "x.c").write_text('sprintf(n, "UVSURPR%d", k); poe("SPPR"); lanca("UVRN09");')
    assert f.da_biblioteca(sorted(tmp_path.iterdir())) == [("uvpoder.txt", "preciso", False), ("uvpoder.txt", "uvsw05", False), ("x.c", "uvrn09", False), ("x.c", "uvsurpr", True)]


def test_ja_juntou():
    usa = {"a": {("roteiro", "x"), ("tela", "jogo")}, "b": {("tela", "jogo"), ("barra", "b"), ("barra", "a")}, "c": {("item", "y")}}
    assert f.ja_juntou(["a", "b"], usa) and not f.ja_juntou(["a", "b", "c"], usa)


def test_numero_solto_no_roteiro_nao_e_feitico():
    ids = f.assinaturas("31 Spell(O:Target*,I:Spell*Spell)\n83 SmallWait(I:Time*)\n")
    o = "OB\n0 0 0 0 0 0 0 1 0 0 0 0 \"\"OB\n" * 3
    d = f"AC\n31{o}3860 0 0 0 0\"\" \"\" AC\nAC\n83{o}3726 0 0 0 0\"\" \"\" AC\n".encode()
    assert f.lancados(d, ids, {}) == {3860}


def test_nome_com_sufixo_que_o_motor_monta_conta_como_uso():
    """31/12: o OHPMYS6D, que solta o sequenciador do Paladino de Mystra, ia sair"""
    b = base(seq=spl((257, 2, 2, "")), seqd=spl((258, 0, 0, "SEQ")), seqp=spl((260, 0, 0, "SEQ")), mol=spl((78, 1, 0, "")), molb=spl((12, 1, 0, "")), nao=spl((12, 1, 0, "")), naob=spl((17, 1, 0, "")))
    lig = lambda n: f.ligacoes(b, [e for *_, es in b.magia[n]["niveis"] for e in es] + b.magia[n]["globais"], n)  # noqa: E731
    assert lig("seq") == [("seqd", "lanca"), ("seqp", "lanca")] and lig("mol") == [("molb", "lanca")] and lig("nao") == []


def test_copia_que_fica_mantem_as_pecas():
    b = base(morta=spl((326, 0, 1, "p1"), (206, 0, 0, "barrada")), p1=spl((146, 0, 1, "p2")), p2=spl((17, 5, 0, "")), barrada=spl((17, 5, 0, "")))
    assert f.pecas_de(b, ["morta"]) == {"p1", "p2"}


def test_nome_proprio_fica_e_o_resto_do_grupo_junta():
    b, m = SimpleNamespace(nome=lambda n: n), {"juntar": [["a", "b", "c"]], "nome_proprio": {"c": "tem nome seu"}}
    assert f.decisao(["a", "b", "c"], m, b, {}) == "junta: a" and f.decisao(["a", "c"], m, b, {}) == "fica: tem nome seu"


def test_assinaturas_casos_de_borda():
    """escrita pelo Univo do notebook (treino 20261231-162117), lida e reduzida: so i, so s, os dois no mesmo numero, hexadecimal, zero, minusculas, linha que nao e acao"""
    a = lambda t: dict(f.assinaturas(t))  # noqa: E731
    assert a("") == {} and a("999 SemParenteses I:Spell*Spell") == {} and a("888 Outra(Param)") == {}
    assert a("777 Dupla(I:Spell*Spell)\n777 Dupla_spellRES(S:X)") == {777: {"i", "s"}}
    assert a("0xFF Hexa(I:Spell*Spell)") == {255: {"i"}} and a("0 Zero(I:Spell*Spell)") == {0: {"i"}}
    assert a("10 Baixa(i:spell*spell)\n   11 baixa_spellres(s:x)") == {10: {"i"}, 11: {"s"}}


def test_lancados_casos_de_borda():
    """prova feita pelo Univo do celular (31/12), mais o fim de linha do Windows e dois feiticos na mesma resposta"""
    o = "OB\n0 0 0 0 0 0 0 1 0 0 0 0 \"\"OB\n" * 3
    ac = lambda k, n: f"AC\n{k}{o}{n} 0 0 0 0\"\" \"\" AC\n".encode()  # noqa: E731
    tr = b'TR\n16433 3671 0 0 0 "" "" OB\n'
    i, g = {31: {"i"}, 32: {"i"}}, {16433: {"i"}}
    assert f.lancados(ac(31, 3860) + ac(32, 3861) + tr, i, g) == {3860, 3861, 3671}
    assert f.lancados((ac(31, 3860) + tr).replace(b"\n", b"\r\n"), i, g) == {3860, 3671}
    assert f.lancados(ac(31, 3860), {31: {"s"}}, {}) == f.lancados(ac(31, 3860), {31: set()}, {}) == f.lancados(ac(999, 3860), i, g) == f.lancados(b"", {}, {}) == set()
    assert [f.lancados(ac(31, n), i, {}) for n in (-1, 0, 999999)] == [{-1}, {0}, {999999}]


def test_peca_de_preparo_do_scs_se_decide_pelo_uso_e_nao_pela_lista():
    class B:
        spl = {"dw#cc10": b"", "dw#tg2": b"", "dw#tg3b": b"", "dw#de12": b"", "outro": b""}
        nome = staticmethod(lambda n: "" if n == "dw#tg3b" else "Armadura")
    m = f.por_uso({"soltos": {"dw#cc10": "sai: lista velha", "dw#de12": "sai: sem nome"}, "x": 1}, {"base": B, "vivo": {"dw#cc10"}})
    assert set(m["soltos"]) == {"dw#tg2", "dw#de12"} and m["soltos"]["dw#tg2"].startswith("sai") and m["x"] == 1


def test_sombra_se_decide_pelo_dono_e_nao_pelo_numero():
    """01/01/2027: na _prova-zero duas sombras do 1250 nao nasceram, a numeracao UVDnnn andou, e a lista mandava tirar o Redemoinho no lugar da Palavra de Poder"""
    nomes = {"uvd001": "BDSLEEP.spl#0", "uvd002": "PNULL.itm#0", "uvd003": "SPIN944.spl#0", "uvd004": "SPWI715.spl#0"}
    aqui = {"BDSLEEP.spl": ["UVD001"], "SPIN944.spl": ["UVD002"], "SPWI715.spl": ["UVD003"]}
    m = {"soltos": {"uvd003": "sai: em uso fica uvd004", "uvd003a": "sai: nível", "uvd002": "sai: vazio", "spin1": "sai"}, "juntar": [["uvd001", "uvd002"], ["spwi1", "uvd004", "uvd003"]],
         "grupos": {"uvd003,uvd004": "fica"}, "familias": [{"padrao": "^uvp", "motivo": "x"}]}
    assert f.pelo_dono(m, nomes, aqui) == {"soltos": {"uvd002": "sai: em uso fica uvd003", "uvd002a": "sai: nível", "spin1": "sai"}, "juntar": [["spwi1", "uvd003", "uvd002"]],  # a ordem diz quem fica: o primeiro
                                           "grupos": {"uvd002,uvd003": "fica"}, "familias": [{"padrao": "^uvp", "motivo": "x"}]}
    assert f.pelo_dono(m, nomes, {"BDSLEEP.spl": ["UVD001"], "PNULL.itm": ["UVD002"], "SPIN944.spl": ["UVD003"], "SPWI715.spl": ["UVD004"]})["soltos"] == m["soltos"]


def test_quem_da_poder_de_outro_nome_nao_e_copia():
    """01/01/2027: o Passo abundante e o Salto nas sombras fazem o mesmo; juntar os dois pacotes que os DAO trocou o poder do monge recrutado"""
    nomes = {"p1": "Passo abundante", "p2": "Salto nas sombras", "p3": "Passo abundante"}
    b = base(**{n: spl((17, 5, 0, "")) for n in nomes}, d1=spl((171, 0, 0, "P1")), d2=spl((171, 0, 0, "P2")), d3=spl((171, 0, 0, "P3")), u1=spl((146, 0, 1, "P1")), u2=spl((146, 0, 1, "P2")))
    b.nome = lambda n: nomes.get(n, "")
    assert sorted(grupos(b)) == [["d1", "d3"], ["p1", "p2", "p3"], ["u1", "u2"]]
