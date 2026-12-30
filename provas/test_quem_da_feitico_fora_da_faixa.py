"""P317: a faixa das listas do motor e cada caminho que da feitico"""
import struct
from types import SimpleNamespace as N

import quem_da_feitico_fora_da_faixa as q


def spl(tipo, nivel, op=0, r=""):
    d = bytearray(0x72)
    struct.pack_into("<H", d, 0x1C, tipo)
    struct.pack_into("<I", d, 0x34, nivel)
    struct.pack_into("<I", d, 0x6A, 0x72)
    e = bytearray(48)
    struct.pack_into("<H", e, 0, op)
    e[20:28] = r.encode().ljust(8, b"\0")
    return bytes(d + e)


def test_faixa():
    assert [q.fora_da_faixa(*x) for x in ((1, 0), (1, 1), (1, 9), (1, 10), (2, 0), (2, 7), (2, 8), (4, 0), (4, 12))] == [True, False, False, True, True, False, True, False, False]


def test_acha_cada_caminho():
    J = {"spl": {"ruim": spl(2, 8), "mago0": spl(1, 0), "bom": spl(2, 7), "ensina": spl(4, 1, 147, "RUIM"), "nato": spl(4, 1, 171, "MAGO0")},
         "2da": {"clabx": b"ABILITY1 GA_MAGO0 GA_BOM AP_RUIM"}, "itm": {}, "dlg": {"fala": b'x AddSpecialAbility("Mago0") y'},
         "bcs": {"rot": b'AC\n279OB\n0 0 0 0 0"" "" OB\n"ruim" ""AC\nAC\n83OB\n"mago0"AC\n'}}
    fora, dados = q.procurar(N(nomes=lambda t: list(J[t]), ler=lambda n, t: J[t][n]))
    assert set(fora) == {"ruim", "mago0"}
    assert dados == {"ruim": {"ensina.spl", "rot.bcs"}, "mago0": {"clabx.2da", "fala.dlg"}}
