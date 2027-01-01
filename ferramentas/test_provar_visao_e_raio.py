import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_visao_e_raio as x

BOM = ["dano extra desligado = 0", "raio 1 no 1", "raio 2 no 1", "fim"]


def test_so_vale_quem_chegou_ao_fim_com_todos_os_raios():
    assert x.julga(BOM, 2) == []
    assert x.julga(BOM[:-1], 2) == ["nao chegou ao fim"]
    assert x.julga(BOM, 3) == ["sairam 2 de 3 raios"]
    assert "Suppress" in x.julga(["fim"], 0)[0]


def test_o_controle_so_difere_no_lancamento():
    a, b = x.fases_visao(True), x.fases_visao(False)
    assert "SPWI424" in a[1][1] and "SPWI424" not in str(b) and [m for m, _ in a] == [m for m, _ in b]


def test_cada_raio_tem_alvo():
    fases, n = x.fases_raio(range(1, 7), 2)
    assert n == 12 and all(f'Player{i})' in str(fases) for i in range(1, 7)) and "'fim'" in fases[-1][1]
