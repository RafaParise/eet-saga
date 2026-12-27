"""a fila de cenas da viagem nao devolve o teclado no meio; quem encerra e a ultima cena de cada trecho"""
from pathlib import Path

import pytest
import roteiro_consertado as r

JOGO = Path.home() / "Jogos/_prova-dezA"
MEIO = ["idshcut1", "iwshcut1", "idto1006", "iwto1000", "idtoeet", "iwtoeet"]


@pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
def test_so_a_ultima_cena_devolve_o_teclado(tmp_path):
    vazio = tmp_path / "v.tph"
    vazio.write_text("OUTER_SET uv_nada = 0\n")
    tph = Path(__file__).with_name("cenas_sem_brecha.tph")
    fim = ["ehhrothc", "idtoeet1", "iwtoeet1"]
    antes, uma, duas = (r.consertar(JOGO, t, [*MEIO, *fim, "iw1000"], n) for t, n in ((vazio, 1), (tph, 1), (tph, 2)))
    for n in MEIO:
        assert antes[n][1].count("EndCutSceneMode()") == 1 and uma[n][1] == antes[n][1].replace("    EndCutSceneMode()\n", "" if n.endswith("eet") else "    SetCutSceneLite(TRUE)\n"), n
        assert uma[n][1].count("SetCutSceneLite(TRUE)") == 1
    for n in fim:
        assert uma[n][1] == antes[n][1] and "EndCutSceneMode()" in uma[n][1], n
    a, b = antes["iw1000"][1].splitlines(), uma["iw1000"][1].splitlines()
    assert [(x.strip(), y.strip()) for x, y in zip(a, b, strict=True) if x != y] == [("SetCutSceneLite(FALSE)", "NoAction()")]
    assert {n: x[0] for n, x in uma.items()} == {n: x[0] for n, x in duas.items()}
