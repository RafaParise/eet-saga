"""P348 a P350: o gesto de cada magia, perguntado ao proprio C da biblioteca."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gestos_de_conjurar as c  # noqa: E402

NOVO, VELHO = (56, 10, 29, 20, 94, 8, 20, 7), (34, 6, 11, 8, 7, 8, 8, 8)  # quadros por grupo do CA, medidos nos 680 corpos em 29/12


@pytest.fixture(scope="module")
def tudo():
    return c.pergunta()


def test_todo_quadro_existe_no_corpo(tudo):
    for (n, v, l), (total, passos, _) in tudo[0].items():
        assert total > 0 and passos, n
        assert all(0 <= q < (VELHO if v else NOVO)[g] for g, q in passos), (n, v, l)


def test_cada_familia_tem_o_seu_e_os_originais_ficam(tudo):
    assert c.proprios(tudo[0]) == []


def test_nenhum_gesto_de_uma_familia_se_repete_em_outra_escola(tudo):
    for v in (0, 1):
        p = [tuple(x[1]) for (n, a, l), x in tudo[0].items() if a == v and not l and c.da_familia(n) != "original"]
        assert len(p) == len(set(p)) == 26


def test_quem_conjura_decide(tudo):
    q = tudo[1]
    assert q[2, 0, 3, 6, 0] == "sacerdote evocacao"          # a mesma magia: clerigo
    assert q[2, 0, 11, 6, 0] == "druida evocacao"            # e druida
    assert q[2, 0, 12, 0, 1] == q[2, 0, 21, 0, 0] == "druida"  # patrulheiro e xama
    assert q[2, 1, 18, 2, 0] == "druida conjuracao"          # clerigo/patrulheiro com magia so de druida (bit 30)
    assert q[2, 0, 18, 2, 0] == "sacerdote conjuracao"
    assert {q[1, 0, 1, 6, s] for s in (0, 1)} == {"mago evocacao", "original evocacao"}
    assert q[4, 0, 6, 0, 0] == "sacerdote"                   # impor as maos, do paladino
    assert q[4, 0, 2, 0, 0] == q[1, 0, 1, 0, 0] == q[0, 0, 3, 1, 0] == "-"


def test_a_volta_nao_passa_pelo_comeco(tudo):
    total, passos, lista = tudo[0]["sacerdote abjuracao", 0, 0]
    assert "|" in lista
    assert passos[0] == (2, 0) and (2, 0) not in passos[13:]  # os bracos sobem uma vez so e ficam no alto


def test_lista_lida_como_escrita(tudo):
    assert tudo[0]["druida ilusao", 1, 0][1][:8] == [(2, 0), (2, 1), (2, 1), (2, 1), (2, 1), (2, 0), (2, 0), (2, 0)]  # /3 = cada quadro tres tiques
