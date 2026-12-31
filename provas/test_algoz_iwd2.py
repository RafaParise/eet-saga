"""algoz_iwd2.tph: o +2 das armas Algoz vai para o dono e so contra o tipo certo, o dano leva o +2, a Faca da Chama volta a 5; as armas sagradas e a magia comum ficam"""
import struct
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
import roteiro_consertado as rc
from gerar_itens_iwd2 import efeitos

JOGO = next((p for p in (Path.home() / "Jogos/_prova-luth7",) if (p / "override/zzl6ma.itm").exists() or (p / "override/ZZL6MA.itm").exists()), None)
TPH = Path(__file__).with_name("algoz_iwd2.tph")
ALGOZ = {"zzl6ma": (161, 4), "zzg6ct": (129, 4), "zzz6bs": (4, 3), "zzj6bs": (4, 3), "zzj6us": (4, 3), "uvj745": (4, 3), "uvj741": (129, 4), "uv2m048": (4, 3)}
GIGANTE, FACA, FICAM = ("zzh6dh", "uvj742"), ("z0dagg93", "uvj428"), ("z0mace94", "z0dagg94", "zzr6wb", "uvj429")
pytestmark = pytest.mark.skipif(JOGO is None, reason="precisa da copia da leva 16")


@pytest.fixture(scope="module")
def tres():
    ov = {x.name.lower(): x for x in (JOGO / "override").iterdir()}
    nomes = [f"{n}.itm" for n in (*ALGOZ, *GIGANTE, *FACA, *FICAM)] + ["effuhc1.spl"]
    assert not [n for n in nomes if n not in ov]
    with ThreadPoolExecutor(2) as fila:
        novo = [{n: b[0] for n, b in x.items()} for x in fila.map(lambda v: rc.consertar(JOGO, TPH, (), vezes=v, outros=[*nomes, "uvalg1.spl", "uvalg2.spl"]), (1, 2))]
    return [{n: ov[n].read_bytes() for n in nomes}, *novo]


def especial(b, op):
    """[(alvo, valor, tipo, quando, bonus)] do opcode nos efeitos do proprio item"""
    eo, k, n = struct.unpack_from("<IHH", b, 0x6a)
    return [(b[o + 2], *struct.unpack_from("<ii", b, o + 4), b[o + 12], struct.unpack_from("<i", b, o + 0x2c)[0]) for o in range(eo + 48 * k, eo + 48 * (k + n), 48) if struct.unpack_from("<H", b, o)[0] == op]


def test_o_ataque_vai_para_o_dono_contra_o_tipo_certo(tres):
    for n, (valor, tipo) in {**ALGOZ, **{g: (142, 4) for g in GIGANTE}}.items():
        a, z = (efeitos(t[f"{n}.itm"], 0x38) for t in tres[:2])
        assert any(x[0] == 177 and x[3] == "zzl6ma" for x in a) and not any(x[3] == "zzl6ma" for x in z), n
        assert especial(tres[1][f"{n}.itm"], 178) == [(1, valor, tipo, 2, 2)], n


def test_o_dano_chama_a_magia_propria_e_nada_mais_muda(tres):
    for n in ALGOZ:
        a, z = (efeitos(t[f"{n}.itm"], 0x38) for t in tres[:2])
        assert [x[3] for x in z if x[0] == 326] == ["uvalg1"], n
        fora = lambda e: sorted(x for x in e if x[0] not in (177, 178, 326))  # noqa: E731
        assert fora(a) == fora(z), n


def test_faca_volta_a_5_e_os_vizinhos_ficam(tres):
    for n in FACA:
        a, z = (efeitos(t[f"{n}.itm"], 0x38) for t in tres[:2])
        assert z == [(x[0], 5 if x[0] == 166 else x[1], *x[2:]) for x in a] and (166, 10) in [x[:2] for x in a]
    assert all(tres[0][f"{n}.itm"] == tres[1][f"{n}.itm"] for n in FICAM) and tres[0]["effuhc1.spl"] == tres[1]["effuhc1.spl"]


def test_duas_vezes_da_no_mesmo(tres):
    assert tres[1] == tres[2]


def test_a_magia_propria_da_2d6_mais_2(tres):
    assert [x[:2] for x in efeitos(tres[1]["effuhc1.spl"], 0x28)] == [(12, 0)]
    z = tres[1]["uvalg1.spl"]
    o = struct.unpack_from("<I", z, 0x6a)[0]
    assert struct.unpack_from("<Hxxi", z, o) == (12, 2) and struct.unpack_from("<II", z, o + 0x1c) == (2, 6)


def test_o_mata_gigantes_so_fere_mais_a_gigante(tres):
    for n in GIGANTE:
        a, z = (t[f"{n}.itm"] for t in tres[:2])
        assert [x[0] for x in efeitos(a, 0x38)].count(12) == 1 and not [x for x in efeitos(z, 0x38) if x[0] in (12, 318)], n  # 318: o filtro de corpo grande
        o = next(o for o in range(struct.unpack_from("<I", z, 0x6a)[0], len(z), 48) if struct.unpack_from("<H", z, o)[0] == 326)
        assert (z[o + 2], *struct.unpack_from("<ii", z, o + 4), z[o + 0x14:o + 0x1a], z[o + 0x12]) == (2, 142, 104, b"UVALG2", 100), n
    s = tres[1]["uvalg2.spl"]
    o = struct.unpack_from("<I", s, 0x6a)[0]
    assert struct.unpack_from("<Hxxi", s, o) == (12, 2) and struct.unpack_from("<II", s, o + 0x1c) == (1, 6)
