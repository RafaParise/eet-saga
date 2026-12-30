import io

import pytest
import retratos_da_equipe as R
from PIL import Image


@pytest.fixture
def dele(tmp_path, monkeypatch):
    """seis imagens de mentira no lugar das dele, com as mesmas caixas de rosto"""
    pasta, novos = tmp_path / "portraits", {}
    pasta.mkdir()
    for i, (n, (_, rosto)) in enumerate(R.ROSTOS.items()):
        im = Image.effect_noise(R.ORIGINAL, 60 + i).convert("RGB")
        im.save(pasta / f"{n}L.bmp")
        novos[n] = (R.digital(im), rosto)
    monkeypatch.setattr(R, "ROSTOS", novos)
    return pasta


@pytest.mark.parametrize("n", R.ROSTOS)
@pytest.mark.parametrize("t", R.TAMANHOS)
def test_enquadramento_de_cada_um(n, t):
    assert R.enquadramento(R.ROSTOS[n][1], t) == []
    e, c, d, b = R.janela(R.ROSTOS[n][1], t)
    assert e >= 0 and c >= 0 and d <= R.ORIGINAL[0] + 1e-9 and b <= R.ORIGINAL[1] + 1e-9


def test_gera_e_confere(dele, tmp_path):
    assert R.main([str(dele), "--saida", str(tmp_path / "s")]) == 0
    assert len(list((tmp_path / "s").iterdir())) == 18
    assert R.main([str(dele), "--conferir", str(tmp_path / "s")]) == 0


def test_l_igual_e_m_sem_mistura(dele):
    im = Image.open(dele / "BLADEL.bmp").convert("RGB")
    r = {t: Image.open(io.BytesIO(b)) for t, b in R.recortar((dele / "BLADEL.bmp").read_bytes()).items()}
    assert {t: x.size for t, x in r.items()} == R.TAMANHOS
    assert r["L"].tobytes() == im.tobytes()
    e, c, _, _ = R.janela(R.ROSTOS["BLADE"][1], "M")
    assert r["M"].getpixel((0, 0)) == im.getpixel((e, c)) and r["M"].getpixel((168, 265)) == im.getpixel((e + 168, c + 265))


@pytest.mark.parametrize("estrago", ["falta", "encolhido", "png", "cortado", "trocado"])
def test_conferente_pega(dele, tmp_path, estrago, capsys):
    s = tmp_path / "s"
    R.main([str(dele), "--saida", str(s)])
    p = s / "SHADOS.bmp"
    if estrago == "falta":
        p.unlink()
    elif estrago == "encolhido":  # o que o retratos.py faz hoje
        p.write_bytes(R.bmp(Image.open(dele / "SHADOL.bmp").resize(R.TAMANHOS["S"])))
    elif estrago == "png":
        Image.open(s / "SHADOS.bmp").save(p, "PNG")
    elif estrago == "cortado":
        p.write_bytes(p.read_bytes()[:-500])
    else:
        p.write_bytes((s / "PRIESS.bmp").read_bytes())
    capsys.readouterr()
    assert R.main([str(dele), "--conferir", str(s)]) == 1
    assert "SHADOS" in capsys.readouterr().out


def test_imagem_trocada_e_recusada(dele):
    Image.new("RGB", R.ORIGINAL).save(dele / "BERSEL.bmp")
    assert R.main([str(dele), "--conferir", str(dele)]) == 2


def test_imagem_de_outro_devolve_none():
    assert R.recortar(R.bmp(Image.new("RGB", R.ORIGINAL))) is None


@pytest.mark.parametrize("rosto,defeito", [((0, 100, 60, 200), "centro"), ((80, 100, 120, 130), "minimo")])
def test_caixa_ruim_reprova(rosto, defeito):
    assert any(defeito in x for x in R.enquadramento(rosto, "M"))
