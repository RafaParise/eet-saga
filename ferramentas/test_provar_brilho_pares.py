"""a folha da prova dos pares mostra todas as fotos, em qualquer quantidade"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from provar_brilho_pares import folhas


def test_nenhuma_foto_fica_de_fora():
    for n in (0, 1, 5, 10, 11, 23):
        g = folhas(list(range(n)))
        assert sum(g, []) == list(range(n)) and all(0 < len(x) <= 5 for x in g)
