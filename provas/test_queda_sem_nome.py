"""queda_sem_nome.tph: so o opcode 324 de magia sem nome vira 318; o resto do arquivo nao muda um byte"""
import os
import struct
from pathlib import Path

import pytest
import roteiro_consertado as rc

JOGO = Path(os.environ.get("JOGO_QUEDA", Path.home() / "Jogos/_prova-luth2"))
TPH = Path(__file__).with_name("queda_sem_nome.tph")
pytestmark = pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")


def linhas(b):
    return range(struct.unpack_from("<I", b, 0x6A)[0], len(b) - 47, 48)


def com_324(b):
    return [o for o in linhas(b) if struct.unpack_from("<H", b, o)[0] == 324]


def test_queda():
    antes = {p.name.lower(): p.read_bytes() for p in (JOGO / "override").iterdir() if p.suffix.lower() == ".spl" and p.stat().st_size > 0x71}
    sem = {n for n, b in antes.items() if struct.unpack_from("<i", b, 8)[0] < 0 and com_324(b)}
    com = sorted(n for n, b in antes.items() if struct.unpack_from("<i", b, 8)[0] > 0 and com_324(b))[:40]
    quieta = sorted(n for n, b in antes.items() if struct.unpack_from("<i", b, 8)[0] < 0 and not com_324(b))[:40]
    assert sem and len(com) == 40 and len(quieta) == 40
    nomes = [*sem, *com, *quieta]
    uma, duas = (rc.consertar(JOGO, TPH, (), vezes=v, outros=nomes) for v in (1, 2))
    for n in nomes:
        quer = bytearray(antes[n])
        for o in com_324(antes[n]) if n in sem else ():
            struct.pack_into("<H", quer, o, 318)
        assert uma[n][0] == bytes(quer), n
        assert duas[n][0] == uma[n][0], n
