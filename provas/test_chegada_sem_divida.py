"""chegada_sem_divida.tph: a interface volta logo antes da conversa do Hrothgar, e o resto da cena não muda"""
import re
from pathlib import Path

import pytest
import roteiro_consertado as rc

JOGO = Path.home() / "Jogos/_prova-p35"
TPH = Path(__file__).with_name("chegada_sem_divida.tph")
pytestmark = pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")


def test_so_ganha_a_devolucao_antes_da_conversa(tmp_path):
    vazio = tmp_path / "vazio.tph"
    vazio.write_text("")
    antes, uma, duas = (rc.consertar(JOGO, f, ("ehhrotht",), vezes=v)["ehhrotht"] for f, v in ((vazio, 1), (TPH, 1), (TPH, 2)))
    limpa = lambda x: " ".join(re.sub(r"//.*", "", x[1]).split())  # noqa: E731
    assert "UnhideGUI()" not in limpa(antes) and limpa(uma).count("UnhideGUI() StartDialogNoSet(Player1)") == 1
    assert limpa(uma).replace("UnhideGUI() ", "") == limpa(antes) and uma[0] == duas[0]
