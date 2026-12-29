import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import classes_do_livro as cl  # noqa: E402
import provar_classes_do_livro as p  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

COPIA = Path.home() / "Jogos/_prova-final-r"


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_o_que_se_espera():
    l = Leitor(COPIA)
    m = cl.montar(l)
    nato, sempre = p.esperado(m, "FIGHTER", 9)
    assert sorted(nato.values()) == [3] and list(sempre.values()) == [2]  # Retomar o folego 3 vezes; Treino com arma, +2 e +2
    assert sorted(p.esperado(m, "OLD_ORDER", 9)[0].values()) == [1, 3]  # Curar a si; Postura no 2, 5 e 9
    q = {k: (c, v) for k, c, v in p.quem(l)}
    assert q["ABJURER"] == (1, 0x400000) and q["KENSAI"] == (2, 0x40030000) and q["FIGHTER"] == (2, 0)
    assert all(a < b < c for a, b, c in p.experiencia(l).values())
