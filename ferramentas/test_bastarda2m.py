import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bastarda2m as m  # noqa: E402


def item(carga=0, flags=0x6C):
    b = bytearray(0x72 + 0x38 + 0x30)
    b[:8] = b"ITM V1  "
    struct.pack_into("<I", b, 0x18, flags)
    struct.pack_into("<H", b, 0x1C, 20)
    b[0x31] = 89
    struct.pack_into("<IHIHH", b, 0x64, 0x72, 1, 0x72 + 0x38, 0, 1)
    h = 0x72
    b[h], b[h + 0x12], b[h + 0x16], b[h + 0x18] = 1, 6, 4, 2
    struct.pack_into("<H", b, h + 0x22, carga)
    struct.pack_into("<H", b, 0x72 + 0x38, 7)
    return bytes(b)


def test_serve():
    assert m.serve(item()) == ""
    assert m.serve(item(carga=1)) == "poder contado"
    assert m.serve(item(flags=0x6E)) is None  # ja e de duas maos
    assert m.serve(item(flags=0x68)) is None  # nao se larga: arma de monstro


def test_troca_fecha():
    a, d = m.com_troca(item(), "sw1h02", "uv2m001", "ISW2H01", "uv2m001"), m.com_troca(m.irma(item()), "uv2m001", "sw1h02", "ISW1H01", "uv2m001")
    for x in (a, d):
        oe, = struct.unpack_from("<I", x, 0x6A)
        assert (len(x) - oe) % 0x30 == 0 and struct.unpack_from("<H", x, oe)[0] == 7  # o efeito antigo segue no lugar
        assert struct.unpack_from("<H", x, 0x68)[0] == 2
    assert m.efeito(a, m.golpes(a)[-1]) == [(122, "uv2m001"), (123, "sw1h02"), (265, "uv2m001")]
    assert m.efeito(d, m.golpes(d)[-1]) == [(122, "sw1h02"), (123, "uv2m001"), (265, "uv2m001")]
    assert struct.unpack_from("<I", d, 0x18)[0] & 2 and d[m.golpes(d)[0] + 0x12] == 8
    assert m.serve(m.sem_ultima(a)) == ""


def test_textos():
    t = "ESTATÍSTICAS:\n\nDano: 2d4+1 (corte)\nFator de Velocidade: 5\nTipo de Proficiência: Espada Bastarda\nTipo: Uma mão"
    d = m.texto_2(t)
    assert "Fator de Velocidade: 7" in d and "\nTipo: Duas mãos" in d and "Tipo de Proficiência: Espada Bastarda" in d
    assert "\nTipo: Uma mão" in m.texto_1(t.replace("Uma mão", "Duas mãos"))


def test_nome_fixo():
    mapa = m.nomear(["b", "a"], {})
    assert mapa == {"a": "uv2m001", "b": "uv2m002"}
    assert m.nomear(["b", "aa"], dict(mapa)) == {**mapa, "aa": "uv2m003"}


def test_velocidade_com_erro_de_digitacao():
    import bastarda2m  # noqa: PLC0415
    assert "Fator de Velocidade: 8" in bastarda2m.texto_2("Dano: 2d4\nFatos de Velocidade: 6\nTipo: Uma mão")


def test_roteiro_identifica_as_duas():
    r = m.roteiro({"sw1h02": "uv2m001"})
    assert r.count("IDENTIFIED") == 12 and 'SetItemFlags("sw1h02"' in r and 'SetGlobal("UV2M001","GLOBAL",0)' in r and "Continue()" in r
