"""po_drow_trono.tph instalado uma e duas vezes num jogo de rascunho: AR6100 e AR4500 so ganham um bloco por recrutavel e por item, colados no bloco que volta a marca a 0; o baldur25.bcs nao muda"""
import re

import pytest
import roteiro_consertado as r
from test_po_drow_convidados import JOGO, limpa, pytestmark  # noqa: F401
from pathlib import Path

TPH = Path(__file__).with_name("po_drow_trono.tph")
AREAS = ["ar6100", "ar4500"]
MARCA = 'SetGlobal("oh_drow_items_safe","GLOBAL",0)'


@pytest.fixture(scope="module")
def feito(tmp_path_factory):
    from concurrent.futures import ThreadPoolExecutor
    nada = tmp_path_factory.mktemp("n") / "nada.tph"
    nada.write_text("".join(f"COPY_EXISTING ~{a}.bcs~ ~override~\n" for a in [*AREAS, "baldur25"]))
    with ThreadPoolExecutor(3) as e:
        return list(e.map(lambda x: r.consertar(JOGO, x[0], [*AREAS, "baldur25"], x[1], juntos=("pdialog.2da",)), ((nada, 1), (TPH, 1), (TPH, 2))))


def novos(feito, area):
    velho, uma = limpa(feito[0][area][1]), limpa(feito[1][area][1])
    return [b for b in uma if b not in velho], velho, uma


@pytest.mark.parametrize("area", AREAS)
def test_duas_vezes_da_no_mesmo(feito, area):
    assert feito[1][area][0] == feito[2][area][0] != feito[0][area][0]


def test_baldur25_nao_muda(feito):
    assert limpa(feito[0]["baldur25"][1]) == limpa(feito[1]["baldur25"][1])


@pytest.mark.parametrize("area", AREAS)
def test_nada_do_que_havia_muda(feito, area):
    n, velho, uma = novos(feito, area)
    assert [b for b in uma if b not in n] == velho


@pytest.mark.parametrize("area", AREAS)
def test_um_bloco_por_recrutavel_e_por_item(feito, area):
    itens = {x.upper() for x in re.findall(r'(?i)TakeItemReplace\("DWDUST","([^"]+)",Player1\)', feito[0]["baldur25"][1])}
    tabela = next(p for p in (JOGO / "override").iterdir() if p.name.lower() == "pdialog.2da").read_text().splitlines()[3:]
    gente = {x.split()[0].upper() for x in tabela if x.strip()} - {"MULTIG"}
    assert len(itens) == 14 and len(gente) > 50
    vistos = []
    for b in novos(feito, area)[0]:
        quem, = re.findall(r'(?i)Allegiance\("([^"]+)",FAMILIAR\)', b)
        tem, = re.findall(r'HasItem\("([^"]+)","([^"]+)"\)', b)
        assert tem == re.findall(r'TakeItemReplace\("DWDUST","([^"]+)","([^"]+)"\)', b)[0] and tem[1] == quem
        assert '!Global("oh_drow_items_safe","GLOBAL",0)' in b and "InMyArea(Player1)" in b and b.endswith("Continue()\nEND")
        vistos.append((quem.upper(), tem[0].upper()))
    assert sorted(vistos) == sorted((q, i) for q in gente for i in itens)


@pytest.mark.parametrize("area", AREAS)
def test_colados_antes_da_marca(feito, area):
    n, _, uma = novos(feito, area)
    fecha = next(i for i, b in enumerate(uma) if MARCA in b)
    assert uma[fecha - len(n):fecha] == n
