"""1690: roteiro da lista em que outro mod trocou Die() por StateCheck(Myself,STATE_DEAD) (zombiew na candidata) tambem conta o preso, uma vez so; e quem tem Die() sai igual ao de antes"""
import shutil
import sys
from pathlib import Path

import pytest

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(Path.home() / "Projetos/univo-core/entregas-eet"))
TPH = AQUI.parent / "mods/univo_eet/lib/consertos_preso.tph"
VELHO = Path.home() / "Projetos/univo-core/entregas-eet/consertos_preso.tph"
NOVA, HELM = (Path.home() / "Jogos" / n for n in ("_prova-iwd2ui", "_prova-helm"))
pytestmark = pytest.mark.skipif(not all((j / "chitin.key").exists() for j in (NOVA, HELM)) or not shutil.which("weidu"), reason="precisa dos jogos e do WeiDU")


def so(tph, pasta, *nomes):
    """o mesmo conserto com a lista cortada: os outros roteiros nao vem para o rascunho"""
    t = tph.read_text()
    a, b = t.index("ACTION_FOR_EACH preso_bcs IN") + 28, t.index("\nBEGIN\n")
    x = pasta / f"{tph.parent.name}.tph"
    x.write_text(t[:a] + " " + " ".join(nomes) + t[b:])
    return x


def test_zumbi_da_fazenda(tmp_path):
    import roteiro_consertado as r
    texto = r.consertar(NOVA, so(TPH, tmp_path, "zombiew"), ["zombiew"], avisos=True)["zombiew"][1]
    blocos = texto.split("END\n")
    assert texto.count("ZombiesDead") == 2
    assert 'Global("UVPRESO","LOCALS",1)' in blocos[0] and "Myself,STATE_DEAD" not in blocos[0]
    assert '!Global("UVPRESO0","LOCALS",1)' in blocos[1] and "StateCheck(Myself,STATE_DEAD)" in blocos[1]


def test_quem_tem_die_nao_muda(tmp_path):
    import roteiro_consertado as r
    nomes = ["zombie", "zombieb", "ankhegg", "bdasc2", "vampaer"]
    antes, agora = (r.consertar(HELM, so(t, tmp_path, *nomes), nomes, avisos=True) for t in (VELHO, TPH))
    assert antes == agora
