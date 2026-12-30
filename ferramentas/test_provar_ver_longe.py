"""provar_ver_longe.py: a leitura das fotos aprova a cena certa e reprova cada quebra (imagens feitas aqui, sem o jogo)"""
from PIL import Image

import provar_ver_longe as v

JOGO, MAPA = (90, 80, 70), (0, 0, 0)  # o canto da barra do jogo, e o da tela do mapa
CENA = {"0antes": (0, JOGO), "1mapa": (0, MAPA), "1virgem": (0, MAPA), "1depois": (30, JOGO), "2mapa": (30, MAPA), "2vivo": (60, JOGO), "2acabou": (30, JOGO), "3inimigo": (30, JOGO)}


def fotos(p, **troca):
    for n, (luz, canto) in (CENA | {k[1:]: x for k, x in troca.items()}).items():
        i = Image.new("RGB", (1280, 720), (luz,) * 3)
        i.paste(canto, (0, 520, 1280, 720))
        i.save(p / f"{n}.png")
    return [certo for _, certo, _ in v.ler(p)]


def test_cena_certa(tmp_path):
    assert all(fotos(tmp_path))


def test_cada_quebra_reprova(tmp_path):
    for troca in ({"_1virgem": (60, JOGO)}, {"_1depois": (0, JOGO)}, {"_2vivo": (30, MAPA)}, {"_2vivo": (30, JOGO)}, {"_2acabou": (60, JOGO)}, {"_3inimigo": (30, MAPA)}, {"_1mapa": (0, JOGO)}):
        assert not all(fotos(tmp_path, **troca)), troca
