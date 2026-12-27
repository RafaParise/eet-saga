import re
from collections import Counter

import pytest

m = pytest.importorskip("provar_itens_do_norte")


def bloco(n, k):
    return f'IF\n  Global("UVNORTE{n}","GLOBAL",5)\n  !Global("{k.upper()}","GLOBAL",99)\nTHEN\nEND\n'


ONDE = {"uvk001": ("aa", 1), "uvk002": ("bb", 1), "uvk003": ("cc", 1), "uvk004": ("dd", 2), "uvk005": ("ee", 2)}
TPH = "".join(bloco(n, k) for k, (_o, n) in ONDE.items()) + "".join(f'    AddStoreItem("{s}","{k}",1,1)\n' for k, (_o, n) in ONDE.items() for s in ("taerum", "bdwaizah", "ribald", "sarbar01")[0 if n == 1 else 2:]) \
    + "".join(f"  ~{k} {o} 1550~\n" for k, (o, _n) in ONDE.items())


def saves(**muda):
    s = {"salvou1": ({"taerum": Counter(["uvk003", "sw1h01"])}, {"uvk002"}), "salvou2": ({"bdwaizah": Counter(["uvk003"])}, set()),
         "salvou3": ({"ribald": Counter(["uvk003", "uvk005"])}, set()), "salvou4": ({"sarbar01": Counter(["uvk003", "uvk005"])}, set())}
    return {**s, **muda}


def test_escolhe_e_compara():
    assert m.escolher(TPH, None) == ("aa", "dd", "bb")
    certo = lambda s, **k: m.comparar(TPH, s, ("aa", "dd"), "bb", {"zz"}, **k)  # noqa: E731
    assert certo(saves()) == []
    for s, diz in ((saves(salvou3=({"ribald": Counter(["uvk003"])}, set())), "faltam 1"), (saves(salvou2=({"bdwaizah": Counter(["uvk003", "uvk001"])}, set())), "a mais"),
                   (saves(salvou4=({"sarbar01": Counter(["uvk003", "uvk003", "uvk005"])}, set())), "repetidos"), (saves(salvou2=({"bdwaizah": Counter(["uvk003", "zz"])}, set())), "encomenda"),
                   (saves(salvou1=({"taerum": Counter(["uvk003"])}, set())), "SEM PROVA")):
        assert any(diz in x for x in certo(s)), diz
    assert certo({k: ({}, set()) for k in saves()}, controle=True) == [] and certo(saves(), controle=True)


def test_ordem_da_partida():
    t = " ".join(x for _, x in m.fases("aa", "dd", "Peça"))
    assert t.index("'aa'") < t.index("UVVOLTOU1") < t.index("uvMarca") < t.index("'dd'") < t.index("UVVOLTOU2") < t.index("BD3000") < t.index("AR0702") < t.index("AR5003")
    assert len(re.findall(r"salvou\d", t)) == 4
    assert t.index("BD_PLOT") < t.index("BD3000") < t.index('"CHAPTER","GLOBAL",14') < t.index("AR0702") < t.index('"CHAPTER","GLOBAL",20') < t.index("AR5003")
    fs = m.fases("aa", "dd", "Peça")
    assert max(ms for ms, _ in fs) <= 15000 and sum(ms for ms, _ in fs) > 250000
    q = m.roteiro_da(fs)
    assert q.count("saves:") == 4 and q.index("foto:taerum") < q.index("foto:comprou") < q.index("saves:salvou1") and f"log:UVREF.fase.{len(fs)}[.]" in q


def test_fecha_a_tela_de_capitulo():
    menu = "menu\n{\n\tname 'CHAPTER'\n\talign center\n\tlabel\n\t{\n\t\ttext \"x\"\n\t}\n}\nmenu\n{\n\tname 'CHAPTER_WAITING_FOR_PROVIDER'\n}\n"
    n = m.com_capitulo(menu)
    assert n.count("uvCap()") == 1 and n.index('text "x"') < n.index("uvCap()") < n.index("CHAPTER_WAITING")
    assert n.replace(n[n.index("\tlabel\n\t{\n\t\tarea 0 0 1 1"):n.index("}\nmenu")], "") == menu
