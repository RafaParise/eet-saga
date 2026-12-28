"""conferir_gemeas.py: as copias de hoje batem com o original, e um conserto so no original e acusado"""
from pathlib import Path

import conferir_gemeas as c
import pytest

PRECO = {"UVJ465", "UVJ466"}  # martelos +3 e +4: preco velho na copia ate a EET consertar o componente 2000 (avisada em 28/12)
JOGO = Path.home() / "Jogos/_prova-1980"
pytestmark = pytest.mark.skipif(not (JOGO / "override/uvj001.itm").exists(), reason="precisa da copia com o componente 1970")


def test_todas_iguais_e_conserto_esquecido_aparece(monkeypatch):
    quem, j = c.pares(c.TPH.read_text(encoding="utf-8")), c.f.cb.Jogo(JOGO, c.f.EET)
    assert len(quem) >= 754 
    antes = {x.split(":")[0] for x in c.falhas(j, quem)}
    assert antes <= PRECO
    pega = j.pega

    def mexida(n, t):
        b = bytearray(pega(n, t))
        if n == "Z0DAGG81":
            b[0x82 + 0x1A] ^= 1  # um byte da habilidade, so no original
        return bytes(b)
    monkeypatch.setattr(j, "pega", mexida)
    assert {x.split(":")[0] for x in c.falhas(j, quem)} - antes == {"UVJ421"}
