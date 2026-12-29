from pathlib import Path

import provar_recrutas_do_livro as r
import pytest
from lojas_itens import Leitor

COPIA = Path.home() / "Jogos/_prova-final-r"


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_kit_na_ficha_e_casos():
    l = Leitor(COPIA)
    assert r.valor_do_kit(l, "BARBARIAN") == 0x4000 and r.valor_do_kit(l, "KENSAI") == 0x40030000 and r.valor_do_kit(l, "ILLUSIONIST") == 0x04000000 and r.valor_do_kit(l, "FIGHTER") == 0x40000000
    assert all(k == r.NENHUM or k in r.cl.CODIGO for k, *_ in r.CASOS) and sorted(sum(r.PARTIDAS, ())) == list(range(len(r.CASOS)))
