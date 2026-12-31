"""test_modelos_unidos.py - componente 2760 com o WeiDU de verdade: so o numero do corpo repetido muda, os .ini velhos ficam, a lista perde os nomes certos e rodar de novo nao muda nada"""
import struct
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import modelos_unidos as mu  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
from mini_weidu import instalar  # noqa: E402
from test_gerar_arremesso import COPIA  # noqa: E402

PRECISA = pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
corpo = lambda b: struct.unpack_from("<I", b, 0x28)[0]


def com_corpo(b, n):
    return b[:0x28] + struct.pack("<I", n) + b[0x2C:]


@PRECISA
@pytest.mark.parametrize("ha_mdk2", (True, False))
def test_componente(tmp_path, ha_mdk2):
    l = Leitor(COPIA)
    alar = l.ler("alar", "cre")
    numeros = [*mu.JUNTOS, 0x4FFF, 0x5400, 0x5413, 0x5600, 0x5622, 0x5650, 0x6000, 0x6313, 0x6401, 0x6404, 0x15100, 0x5104, 0x5120, 0x7F3C, 0xE259]
    fichas = {f"uvt{i:04}": com_corpo(alar, n) for i, n in enumerate(numeros)}
    if ha_mdk2:
        fichas["mdk2doc"] = com_corpo(alar, 0x7F34)
    lista = b"IDS V1.0\r\n0x5000 CLERIC_MALE_HUMAN_LOW\r\n0x5313 THIEF_FEMALE_HALFLING_LOW\r\n0x6000 CLERIC_MALE_HUMAN\r\n0x6401 ELMINSTER\r\n0x6407 ELMINSTER_BLUE\r\n0x7F2B MDK2_MAX\r\n" \
            b"0x7F3B SOLAR\r\n0x7F48 SOLAR_FALLEN\r\n0x7F4A DEVA_ASTRAL\r\n0x7F4B DEVA_ASTRAL_FALLEN\r\n0x7F4E DEVA_MOVANIC\r\n0x7F4F DEVA_MOVANIC_FALLEN\r\n0xE286 INVISIBLE_LARGE\r\n0xE287 INVISIBLE_GIANT\r\n0xEF91 DONOT_USE2\r\n"
    prontos = {**{f"{n}.cre": b for n, b in fichas.items()}, "animate.ids": lista}
    for vez in ("a", "b"):  # a segunda, por cima do que a primeira deixou
        t = tmp_path / vez
        t.mkdir()
        instalar(t, "modelos_unidos.tph", [], prontos=prontos if vez == "a" else {f.name: f.read_bytes() for f in (tmp_path / "a/override").iterdir()})
        for (n, b), num in zip(fichas.items(), numeros):
            assert (t / f"override/{n}.cre").read_bytes() == com_corpo(b, mu.JUNTOS.get(num, num)), hex(num)
        ids = (t / "override/animate.ids").read_bytes()
        assert ids == mu.sem_nomes(lista, ha_mdk2)
        assert (b"MDK2_MAX" in ids) == ha_mdk2 and all(x in ids for x in (b"SOLAR\r", b"INVISIBLE_GIANT", b"CLERIC_MALE_HUMAN\r")) and ids.count(b"\n") == 5 + ha_mdk2


def test_julgar():
    ini = {n: "[general]\r\nresref=X\r\n" for par in mu.JUNTOS.items() for n in par}
    orig = {"msv3a1.bam": b"x"}
    certo = dict(nomes={0x6000: "CLERIC_MALE_HUMAN", 0x7F2B: "MDK2_MAX"}, usa={0x6000: {("ficha", "a")}}, ini=ini.get, bam=orig.get, originais=orig, ha_mdk2=True)
    assert mu.julgar(**certo) == []
    for muda, diz in (({"usa": {0x5000: {("ficha", "a")}}}, "em uso"), ({"nomes": {0x5000: "CLERIC_MALE_HUMAN_LOW"}}, "na lista"), ({"ha_mdk2": False}, "MDK2_MAX"), ({"ini": (ini | {0x5100: None}).get}, "5100.ini"),
                      ({"bam": {}.get}, "msv3a1"), ({"originais": {}}, "nao deu")):
        f = mu.julgar(**{**certo, **muda})
        assert len(f) == 1 and diz in f[0], muda


@pytest.mark.skipif(not mu.IWD.exists(), reason="precisa do Icewind Dale original")
def test_montar(tmp_path):
    assert mu.main(["montar", "x", str(tmp_path)]) == 0
    assert len(list(tmp_path.glob("msv[34]*.bam"))) == 52
