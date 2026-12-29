"""test_provar_cores.py - o juiz das fotos do P183: cor faltando, sobrando ou opcao desligada que ainda pinta reprovam"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_cores as p  # noqa: E402

QUER = {"a": [1, -1, 0], "b": [0, 0, -1]}
CERTA = {"a": {1: 90, -1: 90, 0: 90, None: 3}, "b": {1: 0, -1: 90, 0: 90, None: 0}, "desligada": {1: 0, -1: 0, 0: 0, None: 200}}


def test_juiz():
    assert p.julgar(QUER, CERTA)[0] == 0
    for n, k, v in (("a", 1, 0), ("a", None, 200), ("b", 1, 80), ("desligada", 0, 80), ("desligada", None, 0)):
        assert p.julgar(QUER, CERTA | {n: CERTA[n] | {k: v}})[0] == 1, (n, k)
    assert p.julgar(QUER, {k: v for k, v in CERTA.items() if k != "b"})[0] == 1


def test_conta_a_cor_na_caixa_da_conversa(tmp_path):
    from PIL import Image
    im = Image.new("RGB", (1280, 720))
    im.paste(p.RGB[1], (300, 400, 310, 410))
    im.paste(p.RGB[-1], (0, 0, 50, 50))  # fora da caixa
    im.save(tmp_path / "x.png")
    assert p.pontos(tmp_path / "x.png") == {1: 100, 0: 0, -1: 0, None: 0}


def test_partida_abre_cada_conversa_e_repete_uma_desligada():
    t = p.lua()
    assert all(f"uvLog('fala {n}')" in t for n in (*p.FALAS, "desligada")) and t.count("'Cores da Fala', 0)") == 1
