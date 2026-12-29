"""ca_do_norte.tph nos itens de verdade: so o tipo da CA muda, so nos itens do Icewind Dale 2 que estavam errados, e as copias uvj* vao junto"""
import shutil
import struct
from pathlib import Path

import pytest
import roteiro_consertado as rc
from armas_de_longe import Leitor
from armas_de_mao import ler_efeitos

JOGO = Path.home() / "Jogos/_prova-virtude"  # so le
TPH = Path(__file__).with_name("ca_do_norte.tph")
pytestmark = pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
DEFLEXAO = "z0amulgc z0bowc93 z0bracla z0bractb z0bwhx96 z0bwlx91 z0clckfc z0dagg95 z0flal88 z0mstr97 z0ringar z0slng93 z0staf83 z0staf84 z0staf87 z0swdc88 z0swdt99 z1robepr".split()
FICAM = "z0shld17 z0shld91 z0shld95 z0shldbu z0cishla z6platag z5daggsh cdwuff clck03 boot04 clck14 brac18 virgin belt04".split()


def ca(d):
    o, i, n = struct.unpack_from("<IHH", d, 0x6A)
    return [(e["p1"], e["p2"]) for e in ler_efeitos(d, o + 0x30 * i, n) if e["op"] == 0]


def rascunho(t, l, nomes, lingua="pt_BR"):
    (t / "override").mkdir()
    (t / "lang/en_US").mkdir(parents=True)
    shutil.copy(JOGO / "chitin.key", t)
    shutil.copy(JOGO / f"lang/{lingua}/dialog.tlk", t / "lang/en_US")  # o rascunho instala em en_US; o texto do jogo e o pt_BR
    (t / "data").symlink_to((JOGO / "data").resolve())
    for n in nomes:
        (t / "override" / f"{n}.itm").write_bytes(l.ler(n, "itm"))
    return t


@pytest.fixture(scope="module")
def tres(tmp_path_factory):
    l = Leitor(JOGO)
    nome = lambda d: struct.unpack_from("<i", d, 12)[0]  # noqa: E731
    certos = {nome(l.ler(n, "itm")) for n in (*DEFLEXAO, "z5shldfo", "z6platdc")}
    copias = [n for n in l.nomes("itm") if n.startswith("uvj") and len(d := l.ler(n, "itm")) > 0x71 and nome(d) in certos]
    nomes = [*DEFLEXAO, "z5shldfo", "z6platdc", *FICAM, *copias]
    t = rascunho(tmp_path_factory.mktemp("jogo"), l, nomes)
    v = [{n: x[0] for n, x in rc.consertar(t, TPH, (), vezes=k, outros=[f"{n}.itm" for n in nomes]).items()} for k in (1, 2)]
    return {f"{n}.itm": l.ler(n, "itm") for n in nomes}, *v, copias


def test_deflexao_vale_contra_tudo_com_o_mesmo_numero(tres):
    a, z, *_ = tres
    for n in DEFLEXAO:
        assert ca(z[f"{n}.itm"]) == [(ca(a[f"{n}.itm"])[0][0], 0)], n


def test_escudo_e_placa(tres):
    _, z, *_ = tres
    assert ca(z["z5shldfo.itm"]) == [(2, 0)]
    assert ca(z["z6platdc.itm"]) == [(1, 16), (4, 8), (3, 4), (3, 2)]


def test_as_copias_do_mundo_tambem(tres):
    _, z, _, copias = tres
    assert len(copias) >= 15
    for n in copias:
        assert {b for _, b in ca(z[f"{n}.itm"])} & {0, 16}, n


def test_quem_estava_certo_fica_igual(tres):
    a, z, *_ = tres
    assert all(a[f"{n}.itm"] == z[f"{n}.itm"] for n in FICAM)


def test_so_o_tipo_muda_e_duas_vezes_da_no_mesmo(tres):
    a, z, y, _ = tres
    assert z == y
    for n in a:
        assert len(a[n]) == len(z[n]) and sum(p != q for p, q in zip(a[n], z[n])) <= 1, n


def test_lingua_errada_reclama_em_vez_de_calar(tmp_path):
    t = rascunho(tmp_path, Leitor(JOGO), ["z0flal88"], "en_US")
    with pytest.raises(RuntimeError, match="ca_do_norte"):
        rc.consertar(t, TPH, (), outros=["z0flal88.itm"])
