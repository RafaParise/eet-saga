"""a prova do 2390 reprova o que tem de reprovar, e o alvo e imune a um tipo so"""
import pytest

import provar_defesa_por_tipo as d
from lojas_itens import Leitor
from test_gerar_arremesso import COPIA

VIDA = d.pn.VIDA
CERTO = {"uvdt00": VIDA, "uvdt01": VIDA - 9, "uvdt02": VIDA, "uvdt03": VIDA - 5, "uvdt04": VIDA, "uvdt05": VIDA - 3}


def test_comparar():
    assert d.comparar(CERTO)[1] == []
    assert len(d.comparar(CERTO | {"uvdt00": VIDA - 4})[1]) == 1  # a bala ainda contava como projetil
    assert len(d.comparar(CERTO | {"uvdt03": VIDA})[1]) == 1
    assert d.comparar({k: x for k, x in CERTO.items() if k != "uvdt05"})[1][0].startswith("SEM PROVA")


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_alvo_e_bala():
    l = Leitor(COPIA)
    for n, _t, c, _i in d.lista():
        b = d.ficha_alvo(l, n, c)
        assert [o for o in range(0x60, 0x64) if b[o]] == [d.IMUNE[c]]
    b = d.bala_certa(l.ler("bull01", "itm"))
    assert d.struct.unpack_from("<H", b, 0x72 + 0x1C)[0] == 2
