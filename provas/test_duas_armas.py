"""duas_armas.tph: a tabela do estilo de duas armas fica com os numeros do livro, e as outras linhas nao mudam"""
import sys
from pathlib import Path

import pytest
import roteiro_consertado as rc

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
from chave_jogo import K  # noqa: E402

JOGO = Path.home() / "Jogos/_prova-p35"
TPH = Path(__file__).with_name("duas_armas.tph")
pytestmark = pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")


def tabela(b):
    return {x.split()[0]: x.split()[1:] for x in b.decode("latin-1").splitlines()[3:] if x.split()}


@pytest.fixture(scope="module")
def tres():
    novo = [rc.consertar(JOGO, TPH, ("bd0103",), vezes=v, outros=("stylbonu.2da",))["stylbonu.2da"][0] for v in (1, 2)]
    return [tabela(x) for x in (K(JOGO).pega("STYLBONU", 0x3F4), *novo)]


def test_os_numeros_do_livro(tres):
    assert {k: v[2:4] for k, v in tres[1].items() if k.startswith("TWOWEAPON")} == {"TWOWEAPON-0": ["2", "4"], **{f"TWOWEAPON-{n}": ["0", "2"] for n in (1, 2, 3)}}


def test_so_as_duas_colunas_mudam_e_ninguem_piora(tres):
    a, z, _ = tres
    assert a.keys() == z.keys()
    for k in a:
        if not k.startswith("TWOWEAPON"):
            assert a[k] == z[k]
        assert a[k][:2] + a[k][4:] == z[k][:2] + z[k][4:] and all(int(y) <= int(x) for x, y in zip(a[k][2:4], z[k][2:4]))


def test_duas_vezes_da_no_mesmo(tres):
    assert tres[1] == tres[2]
