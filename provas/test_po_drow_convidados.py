"""po_drow_convidados.tph instalado uma e duas vezes num jogo de rascunho: o ar2500.bcs so ganha um bloco por recrutavel e por item que ele ja trocava, cada um com o seu HasItem"""
import re
import shutil
from pathlib import Path

import pytest
import roteiro_consertado as r

JOGO = next((p for p in (Path.home() / "Jogos/_prova-luth4", Path.home() / "Jogos/_prova-congelada") if (p / "chitin.key").exists()), Path("/nao-ha"))
TPH = Path(__file__).with_name("po_drow_convidados.tph")
pytestmark = pytest.mark.skipif(not (JOGO / "chitin.key").exists() or not shutil.which("weidu"), reason="precisa do jogo e do WeiDU")
BLOCO = re.compile(r"(?ms)^IF$.*?^END$")


def limpa(t):
    return [re.sub(r"[ \t]*//.*", "", b) for b in BLOCO.findall(t)]


@pytest.fixture(scope="module")
def feito(tmp_path_factory):
    nada = tmp_path_factory.mktemp("n") / "nada.tph"
    nada.write_text("COPY_EXISTING ~ar2500.bcs~ ~override~\n")
    return [r.consertar(JOGO, t, ["ar2500"], v, juntos=("pdialog.2da",))["ar2500"] for t, v in ((nada, 1), (TPH, 1), (TPH, 2))]


def novos(feito):
    velho, uma = limpa(feito[0][1]), limpa(feito[1][1])
    return [b for b in uma if b not in velho], velho, uma


def test_duas_vezes_da_no_mesmo(feito):
    assert feito[1][0] == feito[2][0] != feito[0][0]


def test_nada_do_que_havia_muda(feito):
    n, velho, uma = novos(feito)
    assert [b for b in uma if b not in n] == velho


def test_um_bloco_por_recrutavel_e_por_item(feito):
    n, velho, _ = novos(feito)
    itens = {x.upper() for b in velho for x in re.findall(r'(?i)TakeItemReplace\("DWDUST","([^"]+)",Player1\)', b)}
    tabela = next(p for p in (JOGO / "override").iterdir() if p.name.lower() == "pdialog.2da").read_text().splitlines()[3:]
    gente = {x.split()[0].upper() for x in tabela if x.strip()} - {"MULTIG"}
    assert len(itens) >= 16 and "MISC9W" in itens and len(gente) > 50
    vistos = []
    for b in n:
        quem, = re.findall(r'(?i)Allegiance\("([^"]+)",FAMILIAR\)', b)
        tem, = re.findall(r'HasItem\("([^"]+)","([^"]+)"\)', b)
        assert tem == re.findall(r'TakeItemReplace\("DWDUST","([^"]+)","([^"]+)"\)', b)[0] and tem[1] == quem  # sem a pergunta, a troca cria po do nada
        assert b.count("(") == 5 and 'Global("DROWITEMCHECKDONE","GLOBAL",0)' in b and b.endswith("Continue()\nEND")
        vistos.append((quem.upper(), tem[0].upper()))
    assert sorted(vistos) == sorted((q, i) for q in gente for i in itens)


def test_entram_antes_de_a_marca_fechar(feito):
    n, _, uma = novos(feito)
    fecha = next(i for i, b in enumerate(uma) if 'SetGlobal("DROWITEMCHECKDONE","GLOBAL",1)' in b)
    assert max(uma.index(b) for b in n) < fecha
