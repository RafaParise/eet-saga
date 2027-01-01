"""P168: cada regra do conferidor tem de reprovar o arquivo desfeito. Sem jogo."""
import conferir_componentes as c

RACAS = "HUMAN ELF HALF_ELF DWARF HALFLING GNOME HALFORC"


class J:
    """jogo de mentira: {arquivo: texto}"""
    def __init__(self, arqs, mods=None, tlk=()):
        self.a, self.m = {k: v if isinstance(v, bytes) else v.encode("latin-1") for k, v in arqs.items()}, mods or {}
        self.l = type("L", (), {"tlk": list(tlk)})()

    ler = lambda self, n: self.a.get(n, b"")  # noqa: E731
    t = lambda self, n: c.tabela(self.ler(n + ".2da"))  # noqa: E731
    mod = lambda self, n: self.m[n].encode()  # noqa: E731
    kits = lambda self, cl: {}  # noqa: E731


def d2(cols, *linhas):
    return "\n".join(["2DA V1.0", "0", cols, *linhas])


def test_raca_negada_ou_linha_que_sumiu():
    f = c.livre(("MAGE", "MONK"))
    assert f(J({"clsrcreq.2da": d2(RACAS, "MAGE 1 1 1 1 1 1 1", "MONK 1 1 1 1 1 1 1", "OUTRA 0 0 0 0 0 0 0")})) == []
    assert f(J({"clsrcreq.2da": d2(RACAS, "MAGE 1 1 1 0 1 1 1")})) == ["MONK sumiu", "MAGE nega ['DWARF']"]


def test_tabela_do_mod_compara_celula_e_nao_espaco():
    f = c.igual_2da("x", "m/x.2da")
    assert f(J({"x.2da": d2("A  B", "1   2 3")}, {"m/x.2da": d2("A B", "1 2 3")})) == []
    assert f(J({"x.2da": d2("A B", "1 2 4")}, {"m/x.2da": d2("A B", "1 2 3")}))


def test_sabedoria_vale_a_do_mod_ou_a_do_livro_inteira():
    mod = [f"{n} 3 2 1 2 0 0 0" for n in range(18, 26)]
    livro = {19: "3 2 2 1 0 0 0", 20: "3 3 2 2 0 0 0", 21: "3 3 3 2 1 0 0", 22: "3 3 3 3 2 0 0", 23: "4 3 3 3 2 1 0", 24: "4 3 3 3 3 2 0", 25: "4 3 3 3 3 3 1"}
    novo = mod[:1] + [f"{n} {v}" for n, v in livro.items()]
    f = lambda ls: c.sabedoria(J({"mxsplwis.2da": d2("1 2 3 4 5 6 7", *ls)}, {"cdtweaks/2da/mxsplwis.2da": d2("1 2 3 4 5 6 7", *mod)}))  # noqa: E731
    assert f(mod) == [] and f(novo) == [] and f(novo[:-1] + mod[-1:]) and f(["18 9 9 9 9 9 9 9", *novo[1:]])


def test_ladrao_aceita_o_laco_da_tela_nova_e_reprova_o_clique_simples():
    pts = {"thiefskl.2da": d2("START_POINTS LEVEL_POINTS", "THIEF 40 25")}
    laco = "for i = 1, 5 do createCharScreen:OnThiefSkillPlusMinusButtonClick(v.id, cellNumber == 2) end"
    um = "createCharScreen:OnThiefSkillPlusMinusButtonClick(v.id, true)"  # o que esvazia os pontos ao cancelar
    assert c.ladrao(J({"ui.menu": laco + um, **pts})) == [] and c.ladrao(J({"ui.menu": um, **pts})) == ["o botao nao anda de 5 em 5"]
    cinco = "".join(f"createCharScreen:OnThiefSkillPlusMinusButtonClick(chargen.thief_skill[currentChargenThiefSkill].id, {x})\n" * 5 for x in ("true", "false"))
    assert c.ladrao(J({"ui.menu": cinco, **pts})) == []
    assert c.ladrao(J({"ui.menu": laco, "thiefskl.2da": d2("START_POINTS LEVEL_POINTS", "THIEF 40 22")})) == ["THIEF LEVEL_POINTS: 22"]


def test_humor_neutros_e_saves():
    assert c.humor(J({"happy.2da": d2("GOOD NEUTRAL EVIL", "1 -300 0 80")})) and not c.humor(J({"happy.2da": d2("GOOD NEUTRAL EVIL", "1 -160 0 80")}))
    ls = [f"{k} 0 80 0" for k in range(1, 21)]
    assert not c.neutros(J({"happy.2da": d2("GOOD NEUTRAL EVIL", *ls)})) and c.neutros(J({"happy.2da": d2("GOOD NEUTRAL EVIL", *ls[:7], "8 0 0 0", *ls[8:])}))
    s = J({"savename.2da": d2("SLOTNAME START COUNT", "0 0 0 1", "40 1 40 1")}, tlk=["000000000-(<CHARNAME>)-Auto", "Passagem de Kuldahar"])
    assert not c.saves(s)
    s.l.tlk[0] = "000000000-Auto"
    assert c.saves(s)


def test_luz_ausente_ou_trocada():
    ns = ("fpdraw", "fpfont", "fpseam", "fpselect", "fpsprite", "fptone", "fpyuv", "fpyuvgry")
    ok = {n + ".glsl": "const lowp float a7kelvin   = 6500.0;  // x" for n in ns}
    assert not c.luz(a7kelvin=6500)(J(ok)) and len(c.luz(a7kelvin=6500)(J({**ok, "fpdraw.glsl": "a7kelvin = 0.0;", "fptone.glsl": ""}))) == 2


def test_todo_componente_tem_regra():
    assert all(callable(f) and oque for oque, f in c.EFEITOS.values())
