"""consertos_p35.tph instalado duas vezes num jogo de rascunho: o Anomen deixa de ser apagado, e nada mais muda no roteiro"""
import re
import shutil
from pathlib import Path

import pytest
import roteiro_consertado as r

JOGO = Path.home() / "Jogos/_prova-helm"
AQUI = Path(__file__).parent
precisa = pytest.mark.skipif(not (JOGO / "chitin.key").exists() or not shutil.which("weidu"), reason="precisa do jogo e do WeiDU")


@precisa
def test_anomen_vai_para_a_ordem_e_so_isso_muda(tmp_path):
    nada = tmp_path / "nada.tph"
    nada.write_text("COPY_EXISTING ~ar0505.bcs~ ~override~\n")
    linhas = lambda tph, v: [x.strip() for x in r.consertar(JOGO, tph, ["ar0505"], v)["ar0505"][1].splitlines()]  # noqa: E731
    antes, depois = linhas(nada, 1), linhas(AQUI / "consertos_p35.tph", 2)
    assert [x for x in antes if x not in depois] == [x for x in antes if re.search('Anomen.*DestroySelf|DestroySelf.*Anomen', x)] != []
    novas = [x for x in depois if x not in antes]
    assert len(depois) == len(antes) + 1 and len(novas) == 2 and "KickedOut" in novas[0] and 'ActionOverride("Anomen",EscapeAreaMove("AR0903",1516,1235,' in novas[1]


@precisa
def test_tph_que_avisa_reprova(tmp_path):
    ruim = tmp_path / "ruim.tph"
    ruim.write_text("WARN ~mudou de redacao~\n")
    with pytest.raises(RuntimeError):
        r.consertar(JOGO, ruim, ["ar0505"])
