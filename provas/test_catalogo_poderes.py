"""P317: quem entra no catalogo, a frase do que faz e a pagina"""
import json
import re
from types import SimpleNamespace as N

import catalogo_poderes as c


def spl(nome="X", tipo=4, nivel=1, desc="Texto do poder que explica bem o que ele faz com a vitima.", h=1, efs=()):
    return dict(nome=nome, tipo=tipo, nivel=nivel, desc=desc, ic="a", esc=0, g=list(efs), h=[dict(alvo=1, alc=1, nivel=1, vel=1, proj=1, ef=[])] * h)


def jogo(S, C=(), rot=(), chama=(), clab=""):
    tab = {"kitlist": "2DA V1.0\n*\n ROWNAME LOWER MIXED HELP ABILITIES\n1 UVX 5 6 7 CLABX 1 2\n", "clabx": clab}
    l = N(ler=lambda n, t: tab.get(n, "").encode() if t == "2da" else b"", nomes=lambda t: list(tab) if t == "2da" else [], txt=lambda i: "Kit de Prova" if i == 6 else "")
    import collections
    return {"S": S, "E": {}, "C": dict(C), "rot": collections.defaultdict(set, dict(rot)), "chama": collections.defaultdict(set, dict(chama)), "l": l, "SP": {}, "PR": {}}


def test_quem_entra_e_quem_fica_fora(monkeypatch):
    monkeypatch.setattr(c.pa, "julgar", lambda J, n, b: {"BOTAO": "x"} if n == "torto" else {})
    J = jogo({"dela": spl(), "dokit": spl(), "sppr101": spl(tipo=2), "peca": spl(), "solto": spl(), "torto": spl(), "vazio": spl(h=0), "mudo": spl(nome="", desc="")},
             C={"bicho": ("Bicho", {"dela", "torto", "vazio", "mudo"})}, chama={"peca": {("feitiço", "dela")}}, clab="ABILITY1 GA_DOKIT AP_SOLTO\n")
    linhas, fora = c.montar(J)
    quem = {x[0]: x[5] for x in linhas}
    assert quem == {"dela": ["Bicho"], "dokit": ["Kit de Prova"], "sppr101": ["lista de sacerdote"], "torto": ["Bicho"], "mudo": ["Bicho"]}
    assert fora == {"peça de outro feitiço": 1, "ninguém usa": 1, "sem forma de lançar": 1}
    assert {x[0]: x[6] for x in linhas if x[6]} == {"torto": ["BOTAO"], "mudo": ["NOME", "TEXTO"]}


def test_incompleto_de_cena_sai_e_de_criatura_fica(monkeypatch):
    monkeypatch.setattr(c.pa, "julgar", lambda *_: {})
    monkeypatch.setattr(c, "roteiros_de_gente", lambda l: {"luta"})
    dano = [N(op=12, r="")]  # sem efeito de regra seria "só aplicado por roteiro"
    S = {"cena": spl(nome="", efs=dano), "luta1": spl(nome="", efs=dano), "cena2": spl(efs=dano)}
    linhas, fora = c.montar(jogo(S, rot={"cena": {("cut1", "ForceSpell")}, "luta1": {("cut1", "ForceSpell"), ("luta", "Spell")}, "cena2": {("cut1", "ForceSpell")}}))
    assert [x[0] for x in linhas] == ["cena2", "luta1"] and fora == {"cena, porta ou armadilha, sem ficha de feitiço": 1}


def test_o_que_faz_pula_titulo_e_cabecalho():
    d = "Bola de Fogo\n(Evocação)\n\nNível: 3\nAlcance: 30 metros\nJogada de Salvamento: 1/2\n\nUma explosão atinge todos na área. Depois some."
    assert c.o_que_faz("Bola de Fogo", d) == "Uma explosão atinge todos na área."
    assert c.o_que_faz("X", "Nível: 3") == ""


def test_pagina_nao_fecha_o_script_com_texto_do_jogo():
    p = c.pagina([("a", "</script>", "nato", 1, "faz", ["q"] * 8, [])], "frase")
    assert p.count("</script>") == 1
    assert json.loads(re.search(r"const D=(\[.*?\]\]),\$", p)[1].replace("<\\/", "</"))[0][5].endswith("e mais 2")


def test_pacote_que_se_recarrega_nao_se_da_a_ninguem():
    """30/12: 32 pacotes do SCS estavam como poder sem texto; dados a uma pessoa, lancariam tres feiticos de graca para sempre"""
    e = lambda op, r: N(op=op, r=r)  # noqa: E731
    pacote = [e(146, "spwi633"), e(172, "dw#cc1"), e(171, "dw#cc1")]
    assert c.engrenagem("dw#cc1", pacote) and c.engrenagem("ag#ai", [e(177, "ag#ai")])
    assert not c.engrenagem("dw#cc1", [*pacote, e(12, "")]) and not c.engrenagem("x", pacote) and not c.engrenagem("x", [])
    assert not c.engrenagem("uvpinv", [e(172, "uvpinv"), e(20, "")])
