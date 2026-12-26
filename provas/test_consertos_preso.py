"""consertos_preso.tph instalado uma e duas vezes num jogo de rascunho: cada roteiro da lista so ganha copias no topo, e cada magia so ganha um efeito"""
import re
import shutil
import struct
from pathlib import Path

import pytest
import contas_pelo_roteiro as c
import provar_resistencias
import roteiro_consertado as r

JOGO = Path.home() / "Jogos/_prova-helm"
TPH = Path(__file__).with_name("consertos_preso.tph")
MAGIAS = ("spwi910.spl", "spin580.spl", "spin626.spl", "spin788.spl", "dw#adban.spl")
precisa = pytest.mark.skipif(not (JOGO / "chitin.key").exists() or not shutil.which("weidu"), reason="precisa do jogo e do WeiDU")


def na_lista():
    t = TPH.read_text()
    return re.findall(r"[^\s~]+", t[t.index("ACTION_FOR_EACH preso_bcs IN") + 29:t.index("\nBEGIN\n")])


@pytest.fixture(scope="module")
def feito(tmp_path_factory):
    nomes = na_lista()
    nada = tmp_path_factory.mktemp("n") / "nada.tph"
    nada.write_text("".join(f"COPY_EXISTING ~{n}~ ~override~\n" for n in (*(f"{x}.bcs" for x in nomes), "iw6001.bcs", *MAGIAS)))
    return [r.consertar(JOGO, t, [*nomes, "iw6001"], v, outros=MAGIAS) for t, v in ((nada, 1), (TPH, 1), (TPH, 2))]


@precisa
def test_so_copias_no_topo(feito):
    velho, uma, duas = feito
    assert uma == duas
    for n in na_lista():
        a, b = velho[n][1], uma[n][1]
        com_die = [x for x in re.findall(r"(?ms)^IF$.*?^END$", a) if re.search(r"\bDie\(\)", x)]
        todos = re.findall(r"(?ms)^IF$.*?^END$", b)
        copias, resto = todos[:len(com_die)], b
        assert com_die and not any("Die()" in x for x in copias), n
        for i, (x, y) in enumerate(zip(com_die, copias)):
            resto = resto.replace(y, "", 1)
            topo, poe = f'IF\n  !Global("UVPRESO{i}","LOCALS",1)\n  Global("UVPRESO","LOCALS",1)\n  !StateCheck(Myself,STATE_REALLY_DEAD)\n', f'    SetGlobal("UVPRESO{i}","LOCALS",1)\n'
            assert y.startswith(topo) and y.count(poe) == x.count("RESPONSE"), n  # presa, viva, e uma vez so
            y = y.replace(topo, "IF\n", 1).replace(poe, "")
            assert x == y.replace('Global("UVPRESO","LOCALS",1)', "Die()"), n
            pula = f'IF\n  !Global("UVPRESO{i}","LOCALS",1)\n'
            assert resto.count(pula) == 1, n  # o original pula quem ja foi contado preso: ninguem conta duas vezes
            resto = resto.replace(pula, "IF\n")
        assert resto.lstrip() == a.lstrip(), n


@precisa
def test_kuldahar_so_ganha_dois_blocos(feito):
    a, b = (f["iw6001"][1] for f in feito[:2])
    assert b.endswith(a) and b[:-len(a)].count("RESPONSE") == 2 and b[:-len(a)].count("_HalfDead") == 4


@precisa
def test_as_magias_so_ganham_a_marca(feito):
    velho, uma, _ = feito
    for n in MAGIAS:
        def efeitos(d):
            o, = struct.unpack_from("<I", d, 0x6A)
            return [d[i:i + 48] for i in range(o, len(d), 48)]
        a, b = efeitos(velho[n][0]), efeitos(uma[n][0])
        novos = [e for e in b if e[:2] == struct.pack("<H", 309)]
        assert [e for e in b if e not in novos] == a and len(novos) == sum(e[:2] == struct.pack("<H", 211) for e in a) > 0
        assert all(e[2] == 2 and struct.unpack_from("<ii", e, 4) == (1, 0) and e[0xC] == 1 and e[0x14:0x1C] == b"UVPRESO\0" for e in novos)


@precisa
def test_a_lista_e_a_do_levantamento():
    le = provar_resistencias.mm.gm.Leitor(JOGO)
    assert sorted(na_lista()) == c.lista(c.levantar(*({n: le.ler(n, e).decode("latin-1") for n in le.nomes(e)} for e in ("bcs", "dlg"))))


def test_levantar():
    def bloco(cond, resp):
        return f"SC\nCR\nCO\n{cond}CO\nRS\nRE\n100{resp}RE\nRS\nCR\nSC\n"
    morre, le = "TR\n37 0 0 0 0 \"\" \"\" OB\nOB\nTR\n", 'TR\n16399 7 0 0 0 "GLOBALConta" "" OB\nOB\nTR\n'
    soma = 'AC\n109OB\nOB\nOB\nOB\nOB\nOB\n1 0 0 0 0"GLOBALConta" "" AC\n'
    assert c.levantar({"bicho": bloco(morre, soma), "area": bloco(le, "")}, {}) == {"GLOBALConta": (["bicho"], ["area.bcs"])}
    assert c.levantar({"bicho": bloco(morre, soma), "area": bloco("", "")}, {}) == {}
    assert c.lista({"x": (["neera_", "nodd6001"], [])}) == ["nodd6001"]
