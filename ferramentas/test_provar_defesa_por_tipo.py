"""a prova do 2390 reprova o que tem de reprovar, e o alvo e imune a um tipo so"""
import pytest

import provar_defesa_por_tipo as d
from lojas_itens import Leitor
from test_gerar_arremesso import COPIA

VIDA = d.pn.VIDA
CERTO = {n: VIDA - 5 * fere for (n, *_), (_, _, fere) in zip(d.lista(), d.CASOS)}


def test_comparar():
    assert d.comparar(CERTO)[1] == []
    assert len(d.comparar(CERTO | {"uvdt00": VIDA - 4})[1]) == 1  # a bala ainda contava como projetil
    assert len(d.comparar(CERTO | {"uvdt01": VIDA})[1]) == 1
    assert d.comparar({k: x for k, x in CERTO.items() if k != "uvdt06"})[1][0].startswith("SEM PROVA")


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_alvo_e_bala():
    l = Leitor(COPIA)
    for n, _t, c, _i in d.lista():
        b = d.ficha_alvo(l, n, c)
        assert [o for o in range(0x60, 0x64) if b[o]] == sorted(d.IMUNE[c])
    b = d.bala_certa(l.ler("bull01", "itm"))
    assert d.struct.unpack_from("<H", b, 0x72 + 0x1C)[0] == 2


def test_o_leitor_do_save_enxerga_os_alvos(monkeypatch, tmp_path):
    """30/12: o leitor so conhecia uvm* e uvtd*; duas partidas boas deram SEM PROVA"""
    import struct
    (tmp_path / "BALDUR.SAV").write_bytes(b"")
    a = bytearray(0x60 + 272 + 4)
    struct.pack_into("<IH", a, 0x54, 0x60, 1)
    a[0x60 + 0x80:0x60 + 0x88] = b"UVDT00\0\0"
    struct.pack_into("<II", a, 0x60 + 0x88, 0x60 + 272, 4)
    monkeypatch.setattr(d.pn.pi, "area", lambda _s: {"AR0001.ARE": bytes(a)})
    assert [n for n, _ in d.pn.bichos(tmp_path)] == ["uvdt00"]
