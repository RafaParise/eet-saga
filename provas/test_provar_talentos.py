import struct

import pytest

import provar_talentos as t

VAZIO = bytearray(0x2D4 + 80)
struct.pack_into("<I", VAZIO, 0x2B8, 0x2D4)


@pytest.fixture
def molde():
    return bytes(VAZIO)


def test_efeito_e_arquivo_tem_o_tamanho_do_jogo():
    assert len(t.efeito(30)) == 264 and len(t.eff(30)) == 272
    e = t.eff(232, 1, 14, 0, 120, rec="UVTGOLP")
    assert struct.unpack_from("<IIIiIII", e, 0x10) == (232, 2, 0, 1, 14, 0, 120) and e[0x30:0x38] == b"UVTGOLP\0"


def test_bicho_leva_efeitos_itens_e_a_primeira_arma_na_mao(molde):
    b = t.bicho(molde, "uvx", [(340, 0, 0, "UVTPUNH"), (303, 0, 1)], itens=[(t.ARMA1, "SW1H01"), (t.ARMA2, "DAGG01")], vida=(12, 12))
    o, n = struct.unpack_from("<II", b, 0x2C4)
    assert n == 2 and struct.unpack_from("<I", b, o + 8)[0] == 340 and b[o + 0x28:o + 0x30] == b"UVTPUNH\0" and struct.unpack_from("<I", b, o + 264 + 8)[0] == 303
    slots, i, q = struct.unpack_from("<III", b, 0x2B8)
    assert q == 2 and [struct.unpack_from("<H", b, slots + 2 * x)[0] for x in (9, 10, 11)] == [0, 1, 0xFFFF] and struct.unpack_from("<HH", b, slots + 76) == (0, 0)
    assert b[i:i + 6] == b"SW1H01" and struct.unpack_from("<HH", b, 0x24) == (12, 12)


@pytest.mark.parametrize("caso", ["golpes", "quieto", "perto"])
def test_todo_mecanismo_tem_controle(caso, molde):
    visto = {}
    for mec, rotulo, espera, *_ in t.lista()[caso]:
        visto.setdefault(mec, set()).add(espera)
    assert all(len(x) > 1 for x in visto.values()), visto
    arq, gente, cria = t.montar(caso, molde)
    assert len(cria) == sum(1 + (b is not None) for _, b, _ in gente) and all(f"{a}.cre" in arq for a, *_ in gente)
    assert all(len(n.split(".")[0]) <= 8 for n in arq)
    usados = {e[3].lower() for z in t.lista()[caso] for q in z[5:7] if q for e in q.get("efs", ()) if len(e) > 3}
    assert usados <= {n.split(".")[0] for n in arq}


def ficha(vida=400, fonte=None, morto=False):
    f = bytearray(0x2D4 + 264)
    struct.pack_into("<I", f, 0x20, 0x800 * morto)
    struct.pack_into("<h", f, 0x24, vida)
    struct.pack_into("<II", f, 0x2C4, 0x2D4, int(bool(fonte)))
    if fonte:
        f[0x2D4 + 0x8C:0x2D4 + 0x94] = fonte.encode().ljust(8, b"\0")
    return bytes(f)


def test_julgar():
    prova = {(z[0], z[2]): z for c in t.lista().values() for z in c}
    crit, nao = ("a", "b", prova["critico", True]), ("a", "b", prova["critico", False])
    assert t.julgar(crit, {"a": ficha(), "b": ficha(300, "UVTCRIT")})[0] is True
    assert t.julgar(crit, {"a": ficha(), "b": ficha(300)})[0] is False
    assert t.julgar(nao, {"a": ficha(), "b": ficha(300)})[0] is True
    assert t.julgar(nao, {"a": ficha(), "b": ficha(400)})[0] is None  # nenhum golpe acertou: o controle nao prova nada
    assert t.julgar(crit, {"a": ficha()})[0] is None
    mata = ("a", "b", prova["matou", True])
    assert t.julgar(mata, {"a": ficha(fonte="UVTGOLP")})[0] is True
    assert t.julgar(mata, {"a": ficha(), "b": ficha(5)})[0] is None  # ainda vivo
    adaga = ("a", None, prova["arma", 50])
    assert t.julgar(adaga, {"a": ficha(350)})[0] is True and t.julgar(adaga, {"a": ficha(300)})[0] is False


def test_pericia(molde):
    arq, gente, cria = t.montar("pericia", molde)
    assert len(cria) == 3 and arq["uvtp02a.cre"][0x248:0x250] == b"UVTLER\0\0" and arq["uvtp00a.cre"][0x248:0x250] == bytes(8)
    assert t.ROTEIRO.count("NextTriggerObject") == 4 and t.ROTEIRO.count("LOCALS") == 4
    com = {"uvtp00a": b"..UVTDIP..", "uvtp01a": b"..UVTDIP.."}
    assert [x for x, _ in t.julgar_pericia(["pericia 0 1", "pericia 1 2"], com)] == [True] * 4
    assert [x for x, _ in t.julgar_pericia(["pericia 0 2", "pericia 1 2"], com)][0] is False
    assert [x for x, _ in t.julgar_pericia(["pericia 0 0"], {})] == [None] * 4
