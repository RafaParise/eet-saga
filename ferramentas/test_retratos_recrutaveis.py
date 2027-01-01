import io

import pytest
import retratos_recrutaveis as Q
from PIL import Image, ImageDraw


def bmp(tam, cor):
    f = io.BytesIO()
    Image.new("RGB", tam, cor).save(f, "BMP")
    return f.getvalue()


def ficha(nome, peq, grande=b"XL"):
    b = bytearray(b"CRE V1.0".ljust(0x2D4, b"\1"))
    b[0x34:0x3C], b[0x3C:0x44], b[0x280:0x2A0] = peq.ljust(8, b"\0"), grande.ljust(8, b"\0"), nome.ljust(32, b"\0")
    return bytes(b)


@pytest.fixture
def jogos(monkeypatch):
    """jogos de mentira: {pasta: {arquivo do BIF: bytes}}; o override e de verdade e ganha"""
    bif = {}

    class L:
        def __init__(self, pasta):
            self.a = {**bif[str(pasta)], **{p.name.lower(): p.read_bytes() for p in (pasta / "override").iterdir()}}

        def nomes(self, ext):
            return sorted(x[:-4] for x in self.a if x.endswith("." + ext))

        def ler(self, n, ext):
            return self.a.get(f"{n.lower()}.{ext}", b"")
    monkeypatch.setattr(Q, "Leitor", L)
    return bif


def montar(bif, pasta):
    (pasta / "override").mkdir(parents=True)
    (pasta / "chitin.key").write_bytes(b"")
    bif[str(pasta)] = {"pdialog.2da": b"2DA V1.0\nX\n  A\nMinsc a\nKHALID a\nTIAX a\nBLADE a\n", "minscm.bmp": bmp((169, 266), (200, 0, 0)), "minscl.bmp": bmp((210, 330), (0, 9, 0)),
                       "khalidm.bmp": bmp((169, 266), (0, 0, 200)), "tiax.bmp": bmp((38, 60), (1, 1, 1)), "minsc7.cre": ficha(b"Minsc", b"MINSCM"), "khalid.cre": ficha(b"KHALID", b"KHALIDS"),
                       "tiax.cre": ficha(b"TIAX", b"TIAX"), "guarda.cre": ficha(b"GUARDA", b"MINSCM"), "blade.cre": ficha(b"BLADE", b"BLADES"), "bladem.bmp": bmp((169, 266), (5, 5, 5))}
    return pasta


def test_liga_so_os_recrutaveis_com_m_e_repetir_nao_muda(jogos, tmp_path):
    j, antes = montar(jogos, tmp_path / "j"), montar(jogos, tmp_path / "antes")
    assert Q.conferir(j)
    assert Q.ligar(j) == 3 and Q.ligar(j) == 0  # a ficha do Minsc e os dois S; a do Khalid ja apontava para o S
    assert sorted(p.name.lower() for p in (j / "override").iterdir()) == ["khalids.bmp", "minsc7.cre", "minscs.bmp"]
    assert Q.texto((j / "override/minsc7.cre").read_bytes()[Q.CAMPO]) == "MINSCS"
    assert Q.conferir(j, antes) == []
    assert Q.planejar(j)[2] == [("TIAX", ["tiax"])]


@pytest.mark.parametrize("arquivo, estrago, diz", [
    ("minsc7.cre", lambda b: b[:0x18] + b"\7" + b[0x19:], "fora do campo"),
    ("minsc7.cre", lambda b: ficha(b"Minsc", b"MINSCM"), "falta ligar"),
    ("minscs.bmp", lambda b: b[:100], "falta ligar"),
    ("minscm.bmp", lambda b: bmp((169, 266), (9, 9, 9)), "a arte do jogo mudou"),
])
def test_conferente_pega(jogos, tmp_path, arquivo, estrago, diz):
    j, antes = montar(jogos, tmp_path / "j"), montar(jogos, tmp_path / "antes")
    Q.ligar(j)
    p = next((x for x in (j / "override").iterdir() if x.name.lower() == arquivo), j / "override" / arquivo)
    p.write_bytes(estrago(p.read_bytes() if p.is_file() else b""))
    assert any(diz in x for x in Q.conferir(j, antes))


def test_circulo_volta_redondo_na_barra():
    m = Image.new("RGB", (169, 266))
    ImageDraw.Draw(m).ellipse((44, 60, 124, 140), fill="white")
    e, c, d, b = Q.pequeno(m).resize((470, 510)).convert("L").point(lambda v: 255 * (v > 127)).getbbox()
    assert abs((d - e) / (b - c) - 1) < 0.04


def test_pasta_errada(tmp_path):
    assert Q.main(["--ver", str(tmp_path)]) == 2
