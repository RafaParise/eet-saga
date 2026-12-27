"""o circulo desenhado de mentira tem de ser medido certo; foto sem circulo da None"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_mira as m


def fotos(pasta, raio, mira="mira"):
    for nome, centro in ((mira, (m.MIRA_X, 410)), ("mira2", (905, 290))):
        i = Image.new("RGB", (1280, 720), (90, 80, 60))
        if raio:
            r = raio * m.ZOOM
            ImageDraw.Draw(i).ellipse((centro[0] - r, centro[1] - r * .75, centro[0] + r, centro[1] + r * .75), outline=(0, 255, 0))
        i.save(pasta / f"{nome}.png")


def test_mede_o_raio(tmp_path):
    for raio in (120, 200, 256):
        fotos(tmp_path, raio)
        assert abs(m.medir(tmp_path) - raio) <= 2


def test_o_pulso_nao_conta_mas_o_raio_errado_sim(tmp_path):
    fotos(tmp_path, 125)
    fotos(tmp_path, 120, "pulso1")
    assert abs(m.medir(tmp_path) - 120) <= 2
    fotos(tmp_path, 130, "pulso1")
    assert m.medir(tmp_path) > 123


def test_sem_circulo(tmp_path):
    fotos(tmp_path, 0)
    assert m.medir(tmp_path) is None
