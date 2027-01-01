import re
import struct

import pericia_de_mask as m
import provar_mask as p
import pytest
from mini_weidu import COPIA, MOD, instalar

TAB = "2DA V1.0\n****\n 1 2 3 4 5 6 7 8\nABILITY1 **** **** **** **** **** **** **** ****\nUVPMAS " + "AP_UVPMAS15 " * 6 + "AP_UVPMAS5 ****\n"


def test_a_soma_segue_o_livro_e_para_no_teto():
    v = {"uvpmas15": 15, "uvpmas5": 5}
    assert [m.soma(TAB, v, n) for n in (1, 3, 6, 7, 8)] == [15, 45, 90, 95, 95]


def test_deus_com_pericia_se_reconhece_pelo_nome_ou_pelo_kit():
    assert all(m.DEUSES.search(x) for x in ("OHMASK Sacerdote de Mask", "XX Demarca", "K1 Hurndar de Vergadain"))
    assert not m.DEUSES.search("TALOS Sacerdote de Talos")


def test_a_ficha_conta_os_pontos():
    kit = [(275, 5, 0, ""), (59, 5, 0, ""), (92, 5, 0, "")]
    assert p.pericia([*kit, *[(91, 15, 0, "")] * 6, (91, 5, 0, "")]) == 95 and p.pericia(kit) == 0


def test_coluna_zero_apaga_a_pericia():
    """29/12: 95 na ficha e 0 no jogo; o motor multiplica pela coluna do kit"""
    spl = bytearray(0x72) + struct.pack("<HBBiiBB", 91, 1, 0, 15, 0, 9, 0).ljust(48, b"\0")
    struct.pack_into("<I", spl, 0x6A, 0x72)
    ler = lambda n, x: b"2DA V1.0\n****\n 1 2\nA AP_X GA_NADA\n" if x == "2da" else bytes(spl) if n == "x" else None  # noqa: E731
    tab = m.colunas("2DA V1.0\n0\n THIEF OHMASK\nFIND_TRAPS 100 0\n")
    assert m.mudas(tab, [("THIEF", "t"), ("OHMASK", "t"), ("FORA", "t")], ler) == [("OHMASK", "x", "FIND_TRAPS"), ("FORA", "x", "FIND_TRAPS")]


def test_ajuste_de_raca_e_destreza():
    f = bytearray(0x2D4)
    f[0x272], f[0x23C] = 1, 18
    ler = lambda n, _: {"skillrac": b"2DA V1.0\n0\n OPEN_LOCKS FIND_TRAPS\nHUMAN 10 5\n", "skilldex": b"2DA V1.0\n0\n OPEN_LOCKS FIND_TRAPS\n17 10 0\n18 15 5\n"}[n]  # noqa: E731
    assert p.ajuste(f, ler) == 10


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_componente(tmp_path):
    """o 2130 com o WeiDU de verdade (28/12: a linha 1000 reprovou so na instalacao inteira, 6 minutos depois)"""
    t = tmp_path
    fala = re.search(r"^@1591 = ~.*?~", "\n".join(f.read_text(encoding="utf-8") for f in MOD.rglob("*.tra")), re.M | re.S)[0]
    l = instalar(t, "pericia_de_mask.tph", (("uvkpemas", "spl"), ("ohmask", "2da"), ("kitlist", "2da"), ("thiefscl", "2da")), falas=fala)
    antes = l.ler("ohmask", "2da").decode("latin-1").split("\n")
    v = {f"uvpmas{n}": m.pontos((t / f"override/uvpmas{n}.spl").read_bytes()) for n in (15, 5)}
    assert v == {"uvpmas15": 15, "uvpmas5": 5}
    antes_scl, scl = (m.colunas(x.decode("latin-1")) for x in (l.ler("thiefscl", "2da"), (t / "override/thiefscl.2da").read_bytes()))
    ligadas = {(pe, k): v for pe, x in scl.items() for k, v in x.items() if v != antes_scl[pe][k]}
    assert {pe for pe in scl if scl[pe]["OHMASK"]} == {"PICK_POCKETS", "FIND_TRAPS", "MOVE_SILENTLY", "HIDE_IN_SHADOWS"}
    assert {scl[pe]["OHMASK"] for pe in scl} == {0, 100} and all(k == "OHMASK" for _, k in ligadas)
    depois = (t / "override/ohmask.2da").read_text(encoding="latin-1")
    assert [m.soma(depois, v, n) for n in (1, 6, 7, 40)] == [15, 90, 95, 95]
    assert [x.split() for x in antes if x.strip()] == [x.split() for x in depois.split("\n") if x.strip() and "UVPMAS" not in x]
