"""convidados_desarmados.tph: cada recrutável ganha um bloco na cena da ida, que só vale para convidado, e o mago abre a cena avaliando as condições; o resto não muda"""
import re
from pathlib import Path

import pytest
import roteiro_consertado as rc

JOGO = Path.home() / "Jogos/_prova-p35"  # a _prova-pclx fica com a cena trocada enquanto uma partida roda nela
TPH = Path(__file__).with_name("convidados_desarmados.tph")
pytestmark = pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
CENAS = {1: "idshcut1", 2: "iwshcut1"}


@pytest.fixture(scope="module")
def tres(tmp_path_factory):
    vazio = tmp_path_factory.mktemp("v") / "vazio.tph"
    vazio.write_text("")
    return [rc.consertar(JOGO, t, CENAS.values(), vezes=v, dialogos=("fciwdelm",), juntos=("pdialog.2da",)) for t, v in ((vazio, 1), (TPH, 1), (TPH, 2))]


def recrutaveis():
    t = next(x for x in (JOGO / "override").iterdir() if x.name.lower() == "pdialog.2da").read_text(encoding="latin1").splitlines()
    return [x.split()[0] for x in t[3:] if x.split()]


@pytest.mark.parametrize("n", CENAS)
def test_um_bloco_por_recrutavel_e_a_cena_antiga_so_ganha_a_marca(tres, n):
    antes, depois = (" ".join(re.sub(r"//.*", "", x[CENAS[n]][1]).split()) for x in tres[:2])
    primeiro, *blocos = re.split(r"(?<= END) ", depois)
    assert primeiro.replace(f' SetGlobal("UVDESARMA{n}","GLOBAL",1)', "") == antes and "UVDESARMA" in primeiro
    quem = recrutaveis()
    assert len(quem) > 40 and "NEERA" in quem and len(blocos) == len(quem)
    for b, q in zip(blocos, quem):
        assert b == (f'IF InMyArea("{q}") !InPartyAllowDead("{q}") Allegiance("{q}",FAMILIAR) THEN RESPONSE #100 CutSceneId("{q}") Wait(6) '
                     f'ActionOverride("IWD_Container",TakeCreatureItems("{q}",ALL)) END')


def test_a_conversa_so_muda_o_jeito_de_abrir_a_cena(tres):
    antes, depois = (x["fciwdelm"][0] for x in tres[:2])
    for c in CENAS.values():
        antes = re.sub(rf'(StartCutSceneEx\("{c}",)FALSE\)'.encode(), rb"\1TRUE) ", antes, flags=re.I)
    assert antes == depois and depois.count(b",TRUE) ") >= 2


def test_duas_vezes_da_no_mesmo(tres):
    assert all(tres[1][n][0] == tres[2][n][0] for n in (*CENAS.values(), "fciwdelm"))
