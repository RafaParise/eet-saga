import re
from collections import Counter

import pytest

m = pytest.importorskip("provar_itens_do_norte")


def bloco(n, k):
    return f'IF\n  Global("UVNORTE{n}","GLOBAL",5)\n  !Global("{k.upper()}","GLOBAL",99)\nTHEN\nEND\n'


ONDE = {"uvk001": ("aa", 1), "uvk002": ("bb", 1), "uvk003": ("cc", 1), "uvk004": ("dd", 2), "uvk005": ("ee", 2), "uvk006": ("ff", 1), "uvk007": ("gg", 2), "uvk008": ("hh", 2)}
COMPRA = {"taerum": "bb", "bdwaizah": "cc", "ribald": "ee", "sarbar01": "gg"}
TPH = "".join(bloco(n, k) for k, (_o, n) in ONDE.items()) + "".join(f'    AddStoreItem("{s}","{k}",1,1)\n' for k, (_o, n) in ONDE.items() for s in ("taerum", "bdwaizah", "ribald", "sarbar01")[0 if n == 1 else 2:]) \
    + "".join(f"  ~{k} {o} 1550~\n" for k, (o, _n) in ONDE.items())


def saves(**muda):
    s = {"salvou1": ({"taerum": Counter(["uvk003", "uvk006", "sw1h01"])}, {"uvk002"}), "salvou2": ({"bdwaizah": Counter(["uvk006"])}, {"uvk003"}),
         "salvou3": ({"ribald": Counter(["uvk006", "uvk007", "uvk008"])}, {"uvk005"}), "salvou4": ({"sarbar01": Counter(["uvk006", "uvk008"])}, {"uvk007"})}
    return {**s, **muda}


def test_escolhe_e_compara():
    assert m.escolher(TPH, None) == ("aa", "dd", COMPRA)
    certo = lambda s, **k: m.comparar(TPH, s, ("aa", "dd"), COMPRA, {"zz"}, **k)  # noqa: E731
    assert certo(saves()) == []
    for s, diz in ((saves(salvou3=({"ribald": Counter(["uvk006", "uvk008"])}, {"uvk005"})), "faltam 1"), (saves(salvou2=({"bdwaizah": Counter(["uvk006", "uvk001"])}, {"uvk003"})), "a mais"),
                   (saves(salvou4=({"sarbar01": Counter(["uvk006", "uvk006", "uvk008"])}, {"uvk007"})), "repetidos"), (saves(salvou2=({"bdwaizah": Counter(["uvk006", "zz"])}, {"uvk003"})), "encomenda"),
                   (saves(salvou4=({"sarbar01": Counter(["uvk006", "uvk008", "uvk003"])}, {"uvk007"})), "a mais"),  # comprado no SoD e de novo a venda em Saradush
                   (saves(salvou4=({"sarbar01": Counter(["uvk006", "uvk008"]), "ribald": Counter(["uvk007"])}, {"uvk007"})), "ainda a venda em ribald"),
                   (saves(salvou1=({"taerum": Counter(["uvk003", "uvk006"])}, set())), "SEM PROVA"), (saves(salvou4=({"sarbar01": Counter(["uvk006", "uvk008"])}, set())), "SEM PROVA")):
        assert any(diz in x for x in certo(s)), diz
    assert certo({k: ({}, set()) for k in saves()}, controle=True) == [] and certo(saves(), controle=True)


def test_encomenda_que_outro_componente_vende_nao_e_defeito():
    s = saves(salvou2=({"bdwaizah": Counter(["uvk006", "zz"])}, {"uvk003"}))
    assert m.comparar(TPH, s, ("aa", "dd"), COMPRA, {"zz"}, base={"bdwaizah": {"zz"}}) == []
    assert any("encomenda" in x for x in m.comparar(TPH, s, ("aa", "dd"), COMPRA, {"zz"}, base={"ribald": {"zz"}}))


def test_ordem_da_partida():
    t = " ".join(x for _, x in m.fases("aa", "dd", {s: "Peça" for s in COMPRA}))
    assert t.index("'aa'") < t.index("UVVOLTOU1") < t.index("uvMarca") < t.index("'dd'") < t.index("UVVOLTOU2") < t.index("BD3000") < t.index("AR0702") < t.index("AR5003")
    assert len(re.findall(r"salvou\d", t)) == 4
    assert t.index("BD_PLOT") < t.index("BD3000") < t.index('"CHAPTER","GLOBAL",14') < t.index("AR0702") < t.index('"CHAPTER","GLOBAL",20') < t.index("AR5003")
    fs = m.fases("aa", "dd", {s: "Peça" for s in COMPRA})
    assert max(ms for ms, _ in fs) <= 15000 and sum(ms for ms, _ in fs) > 250000
    q = m.roteiro_da(fs)
    assert q.count("saves:") == 4 and q.index("foto:taerum") < q.index("foto:taerum-comprou") < q.index("saves:salvou1") < q.index("foto:bdwaizah") and f"log:UVREF.fase.{len(fs)}[.]" in q


def test_uma_compra_e_duas_fotos_por_loja():
    q = m.roteiro_da(m.fases("aa", "dd", {s: "Peça" for s in COMPRA})).split()
    assert not any("--" in x for _, x in m.fases("aa", "dd", {s: "Peça" for s in COMPRA}))  # cada etapa vai numa linha so: comentario engoliria o end
    for s in COMPRA:
        assert q.count(f"foto:{s}") == q.count(f"foto:{s}-comprou") == 1
    assert q.count(f"clique:{m.pc.PRONTO}") == 4 and q.count(f"clique:{m.pc.ABA}") == 1  # so a taverna pede a aba
    assert q.index("foto:ribald-comprou") < q.index(f"clique:{m.pc.ABA}") < q.index("foto:sarbar01")


def test_fecha_a_tela_de_capitulo():
    menu = "menu\n{\n\tname 'CHAPTER'\n\talign center\n\tlabel\n\t{\n\t\ttext \"x\"\n\t}\n}\nmenu\n{\n\tname 'CHAPTER_WAITING_FOR_PROVIDER'\n}\n"
    n = m.com_capitulo(menu)
    assert n.count("uvCap()") == 1 and n.index('text "x"') < n.index("uvCap()") < n.index("CHAPTER_WAITING")
    assert n.replace(n[n.index("\tlabel\n\t{\n\t\tarea 0 0 1 1"):n.index("}\nmenu")], "") == menu
