"""convidados_desarmados.tph: a cena da ida levanta a marca e a área recolhe os itens de quem é convidado; o resto dos dois roteiros não muda"""
import re
from pathlib import Path

import pytest
import roteiro_consertado as rc

JOGO = Path.home() / "Jogos/_prova-pclx"
TPH = Path(__file__).with_name("convidados_desarmados.tph")
pytestmark = pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
VALES = {1: ("idshcut1", "bg1001"), 2: ("iwshcut1", "ar0406")}
NOMES = [n for par in VALES.values() for n in par]


@pytest.fixture(scope="module")
def tres(tmp_path_factory):
    vazio = tmp_path_factory.mktemp("v") / "vazio.tph"
    vazio.write_text("")
    return [rc.consertar(JOGO, t, NOMES, vezes=v, juntos=("pdialog.2da",)) for t, v in ((vazio, 1), (TPH, 1), (TPH, 2))]


def recrutaveis():
    t = next(x for x in (JOGO / "override").iterdir() if x.name.lower() == "pdialog.2da").read_text(encoding="latin1").splitlines()
    return [x.split()[0] for x in t[3:] if x.split()]


@pytest.mark.parametrize("n", VALES)
def test_a_cena_so_ganha_a_marca_e_espera_o_mesmo(tres, n):
    antes, depois = (re.sub(r"//.*", "", x[VALES[n][0]][1]).split() for x in tres[:2])
    texto = " ".join(depois)
    novo = f'Wait(1) SetGlobal("UVDESARMA{n}","GLOBAL",1) Wait(2) ActionOverride("IWD_Container",TakeCreatureItems(Player1,ALL))'
    assert texto.count(novo) == 1
    assert texto.replace(novo, 'Wait(3) ActionOverride("IWD_Container",TakeCreatureItems(Player1,ALL))') == " ".join(antes)


@pytest.mark.parametrize("n", VALES)
def test_a_area_recolhe_de_cada_recrutavel_so_se_for_convidado(tres, n):
    antes, depois = (re.sub(r"[ \t]*//.*", "", x[VALES[n][1]][1]) for x in tres[:2])
    blocos, quem = re.split(r"(?m)^END\s*", depois), recrutaveis()
    assert len(quem) > 40 and "NEERA" in quem
    for b, q in zip(blocos, quem):
        for x in (f'Global("UVDESARMA{n}","GLOBAL",1)', f'InMyArea("{q}")', f'!InPartyAllowDead("{q}")', f'Allegiance("{q}",FAMILIAR)', f'ActionOverride("IWD_Container",TakeCreatureItems("{q}",ALL))', "Continue()"):
            assert x in b, (q, b)
    assert f'SetGlobal("UVDESARMA{n}","GLOBAL",2)' in blocos[len(quem)]
    assert "END".join(blocos[len(quem) + 1:]).split() == "END".join(re.split(r"(?m)^END\s*", antes)).split()


def test_duas_vezes_da_no_mesmo(tres):
    assert all(tres[1][n][0] == tres[2][n][0] for n in NOMES)
