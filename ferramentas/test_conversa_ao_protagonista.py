"""test_conversa_ao_protagonista.py - P302: a copia do bloco vai ao protagonista, o original fica inteiro embaixo, e quem procura uma raca certa nao muda"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conversa_ao_protagonista as c  # noqa: E402

PC, VISTO = '2 0 0 0 0 0 0 0 0 0 0 0 ""OB\n', '0 0 0 0 0 0 0 1 18 0 0 0 ""OB\n'


def ac(n, alvo):
    return f'AC\n{n}OB\n{c.NADA}OB\n{alvo}OB\n{c.NADA}0 0 0 0 0"" "" AC\n'


def bl(ve=PC, *acoes):
    return f'CR\nCO\nTR\n16412 0 0 0 0 "" "" OB\n{ve}TR\nCO\nRS\nRE\n100{"".join(acoes)}RE\nRS\nCR\n'


def arq(*b):
    return "SC\n" + "".join(b) + "SC\n"


def test_copia_em_cima_e_original_embaixo():
    b = bl(PC, ac(22, PC), ac(198, PC))
    novo, n = c.roteiro(arq(b))
    assert n == 1 and novo.startswith("SC\nCR\nCO\n") and novo.endswith(b + "SC\n") and novo.count("SC\n") == 2
    copia = novo[3:-len(b) - 3]
    assert copia.count(c.P1) == 4 and c.MARCA in copia and "100AC\n22OB" in copia  # anda e fala com ele; duas condicoes


def test_de_novo_nao_muda_nada():
    for b in ([bl(PC, ac(8, VISTO))], [bl(PC, ac(8, PC)), bl(PC, ac(1, PC)), bl(PC, ac(198, VISTO))]):
        novo, n = c.roteiro(arq(*b))
        assert n == len([x for x in b if "\n8OB" in x or "\n198OB" in x]) and c.roteiro(novo) == (novo, 0)


def test_quem_fica_de_fora():
    drow = '2 0 1 0 0 0 0 0 0 0 0 0 ""OB\n'
    for b in (bl(drow, ac(198, VISTO)), bl(PC, ac(198, c.P1)), bl(PC, ac(8, '0 0 0 0 0 0 0 19 0 0 0 0 ""OB\n')), bl(PC, ac(8, '0 0 0 0 0 0 0 0 0 0 0 0 "IMOEN2"OB\n')), bl(PC, ac(22, PC)), bl(PC, ac(8, drow))):
        assert c.roteiro(arq(b)) == (arq(b), 0)
