"""encanto_das_fadas.tph: a copia do encanto poupa o druida de 7o ou mais, so as criaturas do bosque a lancam, e quem protegia do original protege da copia"""
import re
import struct
from pathlib import Path

import pytest
import roteiro_consertado as rc

JOGO = Path.home() / "Jogos/_prova-pccand"
TPH = Path(__file__).with_name("encanto_das_fadas.tph")
pytestmark = pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
PAR = {"spwi316": "uvfada1", "sppr405": "uvfada2", "spin553": "uvfada3"}
FADAS = "dryadha hamasu nymphsu ohdnymph ohdwntrb ohdyarr hgnymph vaelasa".split()
ROT = ("hama", "nymph", "hgnymph", "vaelasa")
GUARDAS = [f"{n}.{e}" for e, ns in {"spl": "dwsp734 dwsw801 iwwi804 ohbane3 sppr350 sppr734 spwi801", "itm": "chainbm gvalor1 pellon redemt spellh01 z0ciber1 z0cirng1"}.items() for n in ns.split()]


def nome(b):
    return b.split(b"\0")[0].decode("latin1").lower()


def efeitos(d):
    """[(op, p1, p2, recurso)] de magia ou item"""
    fo, = struct.unpack_from("<I", d, 0x6A)
    return [(*struct.unpack_from("<H2xii", d, fo + i), nome(d[fo + i + 20:fo + i + 28])) for i in range(0, len(d) - fo, 48)]


def tabela(d):
    t = d.decode("latin1")
    return [x.split() for x in t.splitlines()[3:] if x.strip()]


def afetado(linhas, n, classe, n1, n2):
    """o que o motor responde para a linha n da splprot.2da (0x103 = um ou outro, 0x104 = nem um nem outro)"""
    _, s, v, r = linhas[n]
    s, v, r = int(s, 0), int(v, 0), int(r, 0)
    if s in (0x103, 0x104):
        x = afetado(linhas, v, classe, n1, n2) or afetado(linhas, r, classe, n1, n2)
        return x if s == 0x103 else not x
    a = {0x10D: classe, 34: n1, 68: n2}[s]
    return {1: a == v, 2: a < v, 5: a != v}[r]


@pytest.fixture(scope="module")
def jogo():
    def roda(v):
        o = [f"{c}.spl" for c in PAR.values()] + ["splprot.2da"] + [f"{f}.cre" for f in FADAS] + GUARDAS
        return rc.consertar(JOGO, TPH, ROT, vezes=v, outros=o, juntos=[f"{d}.spl" for d in PAR])
    return roda


def test_encanto(jogo):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as p:
        uma, duas = p.map(jogo, (1, 2))
    assert {k for k in uma if uma[k][0] != duas[k][0]} == set()  # instalar de novo nao muda nada

    linhas = tabela(uma["splprot.2da"][0])
    alvo = next(i for i, x in enumerate(linhas) if x[0].endswith("_UV_DRUIDA7"))
    assert [int(x[0].split("_")[0]) for x in linhas[alvo - 6:alvo + 1]] == list(range(alvo - 6, alvo + 1)) and alvo < 256
    casos = {(11, 6, 0): False, (11, 7, 0): True, (11, 20, 0): True, (16, 9, 6): False, (16, 3, 7): True, (1, 20, 0): False, (3, 20, 0): False, (7, 9, 9): False}
    assert {c: afetado(linhas, alvo, *c) for c in casos} == casos

    for de, para in PAR.items():
        e = efeitos(uma[f"{para}.spl"][0])
        i = [x[0] for x in e].index(324)
        assert e[i] == (324, 0, alvo, para) and i < [x[0] for x in e].index(5)
        d = uma[f"{para}.spl"][0]
        k = struct.unpack_from("<I", d, 0x6A)[0] + 48 * i
        assert (d[k + 18], d[k + 19]) == (100, 0) and struct.unpack_from("<I", d, k + 0x24)[0] == 0  # vale sempre, sem jogada
        assert de not in {x[3] for x in e} and e.count(e[i]) == 1

    for g in GUARDAS:
        e = efeitos(uma[g][0])
        for de, para in PAR.items():
            for op in (206, 318, 321, 324):
                assert sum(x[0] == op and x[3] == para for x in e) == sum(x[0] == op and x[3] == de for x in e), (g, op, de)
    assert any(x[3] in PAR.values() for g in GUARDAS for x in efeitos(uma[g][0]))

    for f in FADAS:
        d = uma[f"{f}.cre"][0].lower()
        assert not any(a.encode() in d for a in PAR) and b"uvfada" in d or f == "hgnymph", f
    for r in ROT:
        t = re.sub(r"//.*", "", uma[r][1])
        assert not re.search(r"WIZARD_DIRE_CHARM|CLERIC_MENTAL_DOMINATION|NALMISSRA_CHARM", t) and re.search(r'(?i)Spell\w*RES\("uvfada\d",', t), r
