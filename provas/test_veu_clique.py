"""veu_clique.tph: so os dois veus do convidado morto mudam, e rodar de novo nao muda nada"""
from pathlib import Path

import pytest
import roteiro_consertado as r

JOGO = Path.home() / "Jogos/_prova-congelada"
AQUI = Path(__file__).parent


@pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
def test_so_os_dois_veus():
    velho = next(x for x in (JOGO / "override").iterdir() if x.name.lower() == "ui.menu").read_bytes()
    uma, duas = (r.consertar(JOGO, AQUI / "veu_clique.tph", (), vezes=n, outros=("ui.menu",))["ui.menu"][0] for n in (1, 2))
    a, b = velho.split(b"\n"), uma.split(b"\n")
    muda = [(x.strip(), y.strip()) for x, y in zip(a, b, strict=True) if x != y]
    assert uma == duas and muda in ([(b'clickable lua "false"', b"ignoreEvents")] * 2, [])
    assert uma.count(b"fill 0 0 0 150\n\t\tignoreEvents") + uma.count(b"fill 0 0 0 150\r\n\t\tignoreEvents") == 2
