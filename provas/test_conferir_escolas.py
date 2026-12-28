"""conferir_escolas.py: segue a magia até a última que ela chama, por ficha e por item"""
import struct
from pathlib import Path

import conferir_escolas as c
import pytest

JOGO = Path.home() / "Jogos/_prova-p35"


def magia(escola, chama=()):
    b = bytearray(0x72)
    b[:8], b[0x25] = b"SPL V1  ", escola
    struct.pack_into("<IHIHH", b, 0x64, 0x72, 0, 0x72, 0, len(chama))
    for m in chama:
        e = bytearray(48)
        struct.pack_into("<H", e, 0, 146)
        e[0x14:0x14 + len(m)] = m.encode()
        b += e
    return bytes(b)


def ficha(magias, itens):
    b = bytearray(0x2D4)
    struct.pack_into("<6I", b, 0x2A0, 0x2D4, len(magias), 0, 0, 0, 0)
    struct.pack_into("<2I", b, 0x2BC, 0x2D4 + 12 * len(magias), len(itens))
    return bytes(b) + b"".join(m.encode().ljust(12, b"\0") for m in magias) + b"".join(i.encode().ljust(20, b"\0") for i in itens)


def test_acha_a_proibida_por_ficha_por_item_e_por_corrente():
    varinha = b"ITM" + magia(0, ["nova"])[3:]
    jogo = {("stone", "spl"): magia(8), ("dedo", "spl"): magia(7), ("cadeia", "spl"): magia(6, ["meio"]), ("meio", "spl"): magia(9, ["manto", "cadeia"]), ("manto", "spl"): magia(1),
            ("nova", "spl"): magia(1), ("varinha", "itm"): varinha}
    ler = lambda n, e: jogo.get((n, e))  # noqa: E731
    assert c.proibidas(ficha(["stone"], []), ler) == []
    assert c.proibidas(ficha(["dedo", "stone"], ["varinha"]), ler) == [("dedo", "Necromancia"), ("varinha > nova", "Abjuração")]
    assert c.proibidas(ficha(["cadeia"], []), ler) == [("cadeia > meio > manto", "Abjuração")]


@pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
def test_no_jogo_de_verdade():
    from lojas_itens import Leitor
    x = Leitor(JOGO)
    esc = {n: c.escola(x.ler(n, "spl")) for n in ("spwi408", "spwi909", "spwi616", "spwi617", "spwi611", "spwi713")}
    assert esc == {"spwi408": 8, "spwi909": 8, "spwi616": 8, "spwi617": 6, "spwi611": 1, "spwi713": 7}


def test_sem_ficha_nao_aprova(capsys):
    import conferir_escolas as c
    from pathlib import Path
    jogo = next((g for g in (Path.home() / "Jogos/_teste-limpo", Path.home() / "Jogos/EET-iwd/eet") if g.is_dir()), None)
    if jogo:
        assert c.main([str(jogo)]) == 2 and "nada foi conferido" in capsys.readouterr().out
