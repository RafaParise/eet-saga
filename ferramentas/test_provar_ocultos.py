"""o alvo da Vaca nao pode apanhar de arma, e o resto da ficha fica igual. Sem jogo."""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import equipe_padrao as ep  # noqa: E402
import provar_ocultos as po  # noqa: E402


def test_alvo_sem_pancada():
    cre = bytearray(0x2D4 + 80)
    cre[:8], cre[0x33] = b"CRE V1.0", 1
    struct.pack_into("<HH", cre, 0x24, 400, 400)
    for o in (0x2A0, 0x2A8, 0x2B0, 0x2B8, 0x2BC, 0x2C4):
        struct.pack_into("<I", cre, o, 0x2D4)
    f = ep.Ficha(po.sem_pancada(bytes(cre)))
    assert [struct.unpack_from("<I2xxII", e, 8)[0] for e in f.efeitos] == [120] * 7
    assert [struct.unpack_from("<II", e, 0x14) for e in f.efeitos] == [(0, 2)] + [(n, 0) for n in range(1, 7)]
    assert struct.unpack_from("<HH", f.cab, 0x24) == (400, 400) and not f.itens
