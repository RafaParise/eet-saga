"""o ensaio do conserto do terreno predileto (P334), sem jogo"""
import struct

import pytest

import provar_terreno_volta as v


def spl(n=2):
    b = bytearray(0x72 + 40)
    struct.pack_into("<IH", b, 0x64, 0x72, 1)
    struct.pack_into("<IHH", b, 0x6A, 0x72 + 40, 0, 0)
    struct.pack_into("<H", b, 0x72 + 0x1E, n)
    return bytes(b) + v.f.efeito(275, 50, 2) * n


def test_conserto_poe_os_321_antes_e_nao_mexe_no_resto():
    novo = v.conserto(lambda n, x: spl(), "UVRN11")
    b, d = novo["uvrn11b.spl"], novo["uvrn11d.spl"]
    ef = lambda z: [(struct.unpack_from("<H", z, i)[0], z[i + 20:i + 28].rstrip(b"\0").decode()) for i in range(0x72 + 40, len(z), 48)]  # noqa: E731
    assert ef(b) == [(321, "UVRN11D"), (321, "UVRN11C"), (275, ""), (275, "")]
    assert ef(d) == [(321, "UVRN11B"), (275, ""), (275, "")]
    assert struct.unpack_from("<H", b, 0x72 + 0x1E)[0] == 4
    with pytest.raises(ValueError):
        v.com_tira(spl() + b"x", ["A"])


def leituras(kit, escolhido, masmorra=0):
    cheio = (85 + 2 * v.MENOS[kit], 90 + 2 * v.MENOS[kit])
    out = {(0, 0): (*cheio, 0, 0)}
    for k, (_, lugar) in enumerate(v.CAMINHO, 1):
        x = [y + (masmorra if lugar == "subterraneo" else 0) for y in v.quanto(cheio, lugar, escolhido, kit)]
        out |= {(k, n): (*x, 0, 0) for n in (0, 1)}
    return out


def test_julga_o_mais_dez_que_sobra_na_masmorra():
    assert v.quanto((85, 90), "subterraneo", "cidade", "RANGER") == (45, 50)
    assert v.quanto((105, 110), "cidade", "subterraneo", "STALKER") == (55, 60)
    for kit in v.MENOS:
        for e in v.ESCOLHA:
            assert v.julgar(leituras(kit, e), kit, e) == ([], [])
    erros, falta = v.julgar(leituras("RANGER", "cidade", 10), "RANGER", "cidade")
    assert len(erros) == 4 and not falta
    assert v.julgar({(0, 0): (85, 90, 0, 0)}, "RANGER", "cidade")[1]


def test_le_o_log():
    assert v.ler_log(["ve 2 1 45 50 0 0 .", "outra"]) == {(2, 1): (45, 50, 0, 0)}


def test_sabe_se_a_copia_ja_traz_o_conserto():
    novo = v.conserto(lambda n, x: spl(), "UVRN11")
    assert not v.tem_conserto(lambda n, x: spl(), "UVRN11")
    assert v.tem_conserto(lambda n, x: novo[f"{n}.{x}"], "UVRN11")
    so_b = {**novo, "uvrn11d.spl": spl()}
    assert not v.tem_conserto(lambda n, x: so_b[f"{n}.{x}"], "UVRN11")
