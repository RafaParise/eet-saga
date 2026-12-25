"""provar_resistencias.py (P163) e provar_acumulo.py (P164): a regra, a magia de prova e o julgamento, sem abrir o jogo"""
import struct

import provar_acumulo as ac
import provar_resistencias as s


def ficha(vida, efeitos=(), estado=0):
    b = bytearray(0x2D4)
    struct.pack_into("<I", b, 0x20, estado)
    struct.pack_into("<HH", b, 0x24, vida, 400)
    struct.pack_into("<II", b, 0x2C4, len(b), len(efeitos))
    for op, p1, p2, fonte, rec in efeitos:
        e = bytearray(264)
        struct.pack_into("<IIIiII", e, 8, op, 1, 0, p1, p2, 0)
        e[0x28:0x30], e[0x8C:0x94] = rec.encode().ljust(8, b"\0"), fonte.encode().ljust(8, b"\0")
        b += e
    return bytes(b)


def test_regra_soma_fixa_e_porcentagem():
    assert s.regra(30, 20, [(30, 40, 0), (28, 99, 0)], [(30, 50, 0)]) == 110
    assert s.regra(30, 20, [(30, 40, 0)], [(30, 100, 1)]) == 100
    assert s.regra(30, 50, [(30, 50, 2)]) == 25


def test_magia_de_prova_se_le_de_volta():
    b = s.magia([(12, 100, 0x8 << 16, 1, 0, 0), (39, 0, 0, 0, 300, 1)])
    assert [e[:5] for e in s.r.efeitos(b, 1)] == [(12, 100, 0x80000, 1, 0), (39, 0, 0, 0, 300)]
    assert len(b) == 0x72 + 40 + 96


def test_dano_certo_errado_e_sem_prova():
    g = ("uvd000", "fogo", "N", None, "uvrdan00", 20)
    assert s.julgar("dano", g, {"uvd000": ficha(300)}, {"uvd000": ficha(220)})[0] is True
    assert s.julgar("dano", g, {"uvd000": ficha(300)}, {"uvd000": ficha(200)})[0] is False
    assert s.julgar("dano", g, {}, {})[0] is None
    assert s.julgar("dano", g, {"uvd000": ficha(300)}, {})[0] is False


def test_estado_pela_ficha_pelo_corpo_e_pela_morte():
    controle, imune = ("uve000", "sono", "nada", None, "uvrest04", True), ("uve000", "sono", "N", None, "uvrest04", False)
    dormiu, nada = {"uve000": ficha(300, [(39, 0, 0, "UVREST04", "")])}, {"uve000": ficha(300)}
    assert s.julgar("estado", controle, nada, dormiu)[0] and not s.julgar("estado", controle, nada, nada)[0]
    assert s.julgar("estado", imune, nada, nada)[0] and not s.julgar("estado", imune, nada, dormiu)[0]
    assert not s.julgar("estado", imune, nada, {"uve000": ficha(300, estado=0x800)})[0] and not s.julgar("estado", imune, nada, {})[0]


def test_acumulo_fixa_primeiro_soma_depois_e_limita():
    assert ac.soma(ficha(1, [(44, 2, 0, "A", ""), (44, 18, 1, "B", ""), (44, 3, 0, "C", "")]), 44, 10) == 23
    assert ac.soma(ficha(1, [(44, 30, 0, "A", "")]), 44, 10) == 25
    assert ac.soma(ficha(1, [(44, 5, 1, "RAIO", ""), (78, 5, 4, "SPPR320", "")]), 44, 17) == 1
    assert ac.soma(ficha(1, [(76, 0, 0, "SPPR650", "")]), 19, 17) == 3
    poder = ficha(1, [(132, 6, 0, "SPPR214", "")])
    assert [ac.soma(poder, op, 10) for op in (44, 15, 10, 19, 49, 6)] == [16, 16, 16, 10, 10, 10]
    antes, depois = [(132, 6, 0, "SPPR214", ""), (44, 18, 1, "F", "")], [(44, 18, 1, "F", ""), (132, 6, 0, "SPPR214", "")]
    assert [ac.soma(ficha(1, z), 44, 10) for z in (antes, depois)] == [18, 24]


def test_morto_nao_passa_por_volta_ao_normal():
    assert ac.morto(ficha(400, estado=0x800)) and ac.morto(ficha(65500)) and not ac.morto(ficha(400))


def test_doenca_longe_do_raio_e_maldicoes_antes_do_desvio():
    g = ac.repartir({"protecao": ["DESVIO"], "melhora": ["TOURO"], "maldicao": ["RAIO", "SPPR320"]})
    assert g == {"protecao": ["DESVIO"], "melhora": ["TOURO", "SPPR320"], "maldicao": ["RAIO"], "todas": ["RAIO", "DESVIO", "TOURO"]}
    jeito = {"RAIO": "m", "SPPR320": "m", "DESVIO": "p", "TOURO": "p"}
    assert [ms for k, ms in ac.lotes(g, jeito).values() if k == "todas"] == [["RAIO"], ["DESVIO", "TOURO"]]
    assert [n[:4] for n, (k, ms) in ac.lotes(g, jeito).items() if ms == ["SPPR320"]] == ["uvam"]


def test_magia_de_prova_usa_o_nivel_escrito():
    assert list(s.r.efeitos(ac.de_prova(["SPWI102"]), 1)) == [(146, 20, 2, 1, 0, "SPWI102")]


def test_so_inimigo_e_proibida_em_si_vem_do_controle():
    assert "UVT4" in ac.lanca("uvai000", "maldicao") and "UVT4" in ac.lanca("uvao000", "protecao")


def test_tela_lida_do_registro():
    t = ac.telas("INFO: LUA: UVREF ficha com 2 .attr.str.current = 19\nINFO: LUA: UVREF ficha antes 2 .name = Uma Pessoa\n")
    assert t == {("com", 2): {"attr.str.current": "19"}, ("antes", 2): {"name": "Uma Pessoa"}}


def test_protecao_que_venceu_no_meio_nao_vale_como_prova():
    g = ("uvd000", "fogo", "M", "SPPR223", "uvrdan00", 20)
    com, sem = ficha(300, [(30, 20, 0, "SPPR223", "")]), ficha(200)
    assert s.julgar("dano", g, {"uvd000": com}, {"uvd000": sem})[0] is None
    assert s.julgar("dano", g, {"uvd000": com}, {"uvd000": ficha(220, [(30, 20, 0, "SPPR223", "")])})[0] is True


def test_soma_acima_de_cem_cura_so_em_elemento():
    g = ("uvd000", "corte", "NIM", None, "uvrdan00", 120)
    assert s.julgar("dano", g, {"uvd000": ficha(300)}, {"uvd000": ficha(300)})[0] is True
    g = ("uvd000", "fogo", "NIM", None, "uvrdan00", 120)
    assert s.julgar("dano", g, {"uvd000": ficha(300)}, {"uvd000": ficha(320)})[0] is True
    assert s.julgar("dano", g, {"uvd000": ficha(300)}, {"uvd000": ficha(300)})[0] is False
    g = ("uvd000", "frio", "natural 100 + I", None, "uvrdan01", 150)
    assert s.julgar("dano", g, {"uvd000": ficha(300)}, {"uvd000": ficha(327)})[0] is True


def test_lotes_levam_todas_as_magias_na_ordem():
    g = {"protecao": [f"A{i}" for i in range(10)], "melhora": ["B"], "maldicao": [], "todas": []}
    z = ac.lotes(g, {n: "p" for ns in g.values() for n in ns})
    assert [(k, len(ms)) for k, ms in z.values()] == [("protecao", 8), ("protecao", 2), ("melhora", 1)]
    assert [m for k, ms in z.values() for m in ms if k == "protecao"] == g["protecao"]
    b = s.magia([(146, 20, 1, 1, 0, 0, "SPWI102")])
    assert list(s.r.efeitos(b, 1)) == [(146, 20, 1, 1, 0, "SPWI102")]


def test_total_da_resistencia_a_magia_acusa_desvio_pequeno_e_constante():
    gente = [(f"uvr{i:03}", "rm", "M", None, "uvrrm", 15) for i in range(5)]
    antes = {g[0]: ficha(150) for g in gente}
    assert s.totais(gente, antes, {g[0]: ficha(150 - 85) for g in gente})[0][0] is True
    assert s.totais(gente, antes, {g[0]: ficha(150 - 91) for g in gente})[0][0] is False


def test_protecao_e_lancada_pela_propria_pessoa_e_maldicao_pelo_controle():
    z = ac.lotes({"protecao": ["A"], "melhora": [], "maldicao": ["M"], "todas": ["A", "M"]}, {"A": "p", "M": "m"})
    assert sorted((n[:4], g, ms) for n, (g, ms) in z.items()) == [("uvam", "maldicao", ["M"]), ("uvam", "todas", ["M"]), ("uvap", "protecao", ["A"]), ("uvap", "todas", ["A"])]
    assert "UVT0" in ac.lanca("uvap000", "protecao") and "Myself" in ac.lanca("uvap000", "protecao")
    assert "UVT4" in ac.lanca("uvam000", "todas") and "UVT3" in ac.lanca("uvam000", "todas")


def test_sem_mira_so_troca_o_projetil():
    b = bytearray(ac.de_prova(["SPWI102"]))
    b[0x72 + 0x26] = 171
    z = ac.sem_mira(b)
    assert z[0x72 + 0x26] == 1 and [i for i in range(len(b)) if b[i] != z[i]] == [0x72 + 0x26]


def test_codigo_binario_aponta_uma_magia_so():
    import achar_magia as am
    ns = [f"M{i}" for i in range(1, 32)]
    quem = am.pessoas(ns)
    for n in ns:
        assert am.culpadas(ns, [i for i in quem if n in quem[i]]) == [n]
    assert am.culpadas(ns, []) == []
