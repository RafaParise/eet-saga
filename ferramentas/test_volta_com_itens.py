"""volta_com_itens.tph: o comando que destruia a mochila inteira sai dos dois roteiros de volta, e nada mais muda (P50)"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path.home() / "Projetos/univo-core/entregas-eet"))
r = pytest.importorskip("roteiro_consertado")
JOGO = Path.home() / "Jogos/_prova-p169"
LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib"
NOMES = ["id0000", "iw0000"]
pytestmark = pytest.mark.skipif(not JOGO.is_dir(), reason="sem a copia do jogo")


def test_so_o_comando_sai_e_duas_vezes_da_no_mesmo(tmp_path):
    nada = tmp_path / "nada.tph"
    nada.write_text("PRINT ~nada~\n")
    antes, uma, duas = (r.consertar(JOGO, t, NOMES, vezes=v) for t, v in ((nada, 1), (LIB / "volta_com_itens.tph", 1), (LIB / "volta_com_itens.tph", 2)))
    for n in NOMES:
        assert "DestroyAll" not in uma[n][1] and uma[n][0] == duas[n][0]
        assert uma[n][1].split() == [x for x in antes[n][1].split() if "DestroyAll" not in x]
