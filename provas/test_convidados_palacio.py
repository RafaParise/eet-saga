"""convidados_palacio.tph: cada recrutavel ganha a ordem do bau, entre a mochila das vagas e a dispensa; o resto do palacio nao muda"""
import re
from pathlib import Path

import pytest
import roteiro_consertado as rc

JOGO = Path.home() / "Jogos/_prova-p35"
TPH = Path(__file__).with_name("convidados_palacio.tph")
pytestmark = pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")


@pytest.fixture(scope="module")
def tres(tmp_path_factory):
    vazio = tmp_path_factory.mktemp("v") / "vazio.tph"
    vazio.write_text("")
    return [rc.consertar(JOGO, t, ("bd0103",), vezes=v, juntos=("pdialog.2da",))["bd0103"] for t, v in ((vazio, 1), (TPH, 1), (TPH, 2))]


def blocos(x):
    return re.split(r"(?<= END) (?=IF )", " ".join(re.sub(r"//.*", "", x[1]).split()))


def recrutaveis():
    t = next(x for x in (JOGO / "override").iterdir() if x.name.lower() == "pdialog.2da").read_text(encoding="latin1").splitlines()
    return [x.split()[0] for x in t[1:] if len(x.split()) > 1 and not x.strip().lower().startswith(("imoen", "post_dialog_file", "2da", "multig"))]


def test_so_entram_os_blocos_do_bau_um_por_recrutavel(tres):
    antes, depois = map(blocos, tres[:2])
    novos = [b for b in depois if "PlayerChest00" in b and ",ALL)" in b]
    assert [b for b in depois if b not in novos] == antes
    quem = recrutaveis()
    assert len(quem) > 40 and {"MINSC", "CORAN", "DYNAHEIR"} <= {q.upper() for q in quem}
    assert novos == [f'IF GlobalLT("BD_PLOT","GLOBAL",51) InPartyAllowDead("{q}") THEN RESPONSE #100 ActionOverride("PlayerChest00",TakeCreatureItems("{q}",ALL)) Continue() END' for q in quem]


def test_o_bau_vem_depois_das_vagas_e_antes_da_dispensa(tres):
    d = blocos(tres[1])
    vagas = next(i for i, b in enumerate(d) if "TakeCreatureItems(Player6,BACKPACK)" in b)
    sai = next(i for i, b in enumerate(d) if "LeaveParty()" in b)
    dele = [i for i, b in enumerate(d) if ",ALL)" in b and "PlayerChest00" in b]
    assert vagas < min(dele) and max(dele) < sai


def test_duas_vezes_da_no_mesmo(tres):
    assert tres[1][0] == tres[2][0]
