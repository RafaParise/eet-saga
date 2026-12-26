"""volta_sem_trava.tph: a interface volta antes do aviso ao mago, nas duas cenas, e nada mais muda (P50)"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path.home() / "Projetos/univo-core/entregas-eet"))
import provar_cena_volta as t

r = pytest.importorskip("roteiro_consertado")
JOGO = Path.home() / "Jogos/_prova-p169"


def test_trava_so_conta_com_a_fala_terminada():
    duas = ["comeca", "volta 1", "volta 2"]
    assert t.julgar(duas, 3, 8) == (False, 2)
    assert t.julgar(duas, 2, 2) == (False, 2)
    assert t.julgar(duas, 2, 8)[0] and t.julgar(["comeca"], 0, 8)[0] and t.julgar(["menu"], 0, 8)[0]  # 26/12: o mago nem nasceu e a prova disse "travou"


@pytest.mark.skipif(not JOGO.is_dir(), reason="sem a copia do jogo")
def test_o_aviso_vem_depois_da_interface_e_so_isso_muda(tmp_path):
    nomes, nada = ["idtoeet1", "iwtoeet1"], tmp_path / "nada.tph"
    nada.write_text("PRINT ~nada~\n")
    antes, uma, duas = (r.consertar(JOGO, x, nomes, vezes=v) for x, v in ((nada, 1), (t.TPH, 1), (t.TPH, 2)))
    for n in nomes:
        a, d = antes[n][1].split(), uma[n][1].split()
        assert sorted(a) == sorted(d) and uma[n][0] == duas[n][0]
        fim = [x for x in d if x.startswith(("EndCut", "SetGlobal(\"FC_"))]
        assert fim[0] == "EndCutSceneMode()" and len(fim) == 2
        assert a.index("EndCutSceneMode()") > next(i for i, x in enumerate(a) if x.startswith('SetGlobal("FC_'))
