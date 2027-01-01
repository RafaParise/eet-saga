"""Testes do retratos.py com um pacote e um jogo de mentira."""
import io
import random
import struct
import sys
from pathlib import Path

import pytest
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import retratos as R  # noqa: E402


def bmp(semente, tam=(169, 266)):
    r, im = random.Random(semente), Image.new("RGB", (17, 16))
    im.putdata([(r.randrange(256),) * 3 for _ in range(17 * 16)])
    b = io.BytesIO()
    im.resize(tam, Image.BICUBIC).save(b, "BMP")
    return b.getvalue()


def cre(retrato="", fala="CONV", num=0, raca=1, sexo=1, classe=2):
    d = bytearray(0x2D4)
    d[:8] = b"CRE V1.0"
    struct.pack_into("<i", d, 8, num)
    d[0x34:0x3C] = retrato.encode().ljust(8, b"\0")
    d[0x272], d[0x237], d[0x273] = raca, sexo, classe
    d[0x2CC:0x2D4] = fala.encode().ljust(8, b"\0")
    return bytes(d)


NOMES = ["Camponês", "Garota", "Kitthix, a única", "Nobre"]


class LeitorFalso:
    def __init__(self, pasta):
        self.over = {p.name.lower(): p for p in (Path(pasta) / "override").iterdir()}

    def nomes(self, ext):
        return sorted(x[:-4] for x in self.over if x.endswith("." + ext))

    def ler(self, nome, ext):
        p = self.over.get(f"{nome}.{ext}")
        return p.read_bytes() if p else b""

    def txt(self, i):
        return NOMES[i]


def montar(tmp, monkeypatch):
    monkeypatch.setattr(R, "Leitor", LeitorFalso)
    ov, pk = tmp / "override", tmp / "PPE"
    for d in (ov, pk / "Portraits", pk / "RandomPortraits/A", tmp / "meus/portraits", tmp / "meus/characters"):
        d.mkdir(parents=True)
    for k, col in enumerate(("S9MLE", "S9FEM", "S9GIRL", "S9NBM", "S9LFM")):
        for i in range(1, 7):
            (pk / f"RandomPortraits/A/{col}{i}.bmp").write_bytes(bmp(f"{col}{i}"))
    (ov / "minscl.bmp").write_bytes(bmp("minsc", (210, 330)))
    (ov / "livrel.bmp").write_bytes(bmp("livre", (210, 330)))
    (ov / "gemeol.bmp").write_bytes(bmp("minsc", (169, 266)))  # o mesmo desenho do Minsc com outro nome
    (ov / "bgee.lua").write_text("portraits =\n{\n\t{'MINSC', 1},\n\t{'GEMEO', 1},\n\t{'LIVRE', 1},\n}\n")
    (ov / "minsc.cre").write_bytes(cre("MINSCL", num=2))
    (ov / "minsc2.cre").write_bytes(cre("", num=2))
    (ov / "campo.cre").write_bytes(cre("", num=0))
    (ov / "garota.cre").write_bytes(cre("", num=1, sexo=2))
    (ov / "nobre.cre").write_bytes(cre("NAOEXIST", num=3))
    (ov / "mudo.cre").write_bytes(cre("", fala=""))
    (tmp / "meus/portraits/EUL.bmp").write_bytes(bmp("eu", (420, 900)))
    (tmp / "meus/portraits/EUZL.bmp").write_bytes(bmp("eu", (420, 900)))
    return tmp


def rodar(pasta, *op):
    return R.main([str(pasta), "--meus", str(pasta / "meus"), *op])


def test_todos_ganham_retrato_lista_sem_repetir_e_desfazer_volta_igual(tmp_path, monkeypatch):
    p = montar(tmp_path, monkeypatch)
    antes = {f.name: f.read_bytes() for f in (p / "override").iterdir()}
    assert rodar(p, "--conferir") == 1
    assert rodar(p, "--aplicar") == 0
    assert rodar(p, "--conferir") == 0
    ov = p / "override"
    ret = {c: R.nome8((ov / f"{c}.cre").read_bytes(), 0x34) for c in ("minsc2", "campo", "garota", "nobre", "mudo")}
    assert ret["minsc2"] == "minscl"  # mesma pessoa, mesmo rosto
    assert ret["campo"].startswith("s9mle") and ret["garota"].startswith("s9girl") and ret["nobre"].startswith("s9nbm") and ret["mudo"] == ""
    lista = (ov / R.LUA).read_text()
    assert "LIVRE" in lista and "MINSC" not in lista and "GEMEO" not in lista
    assert lista.index("'EU'") < lista.index("LIVRE") and "EUZ" not in lista
    depois = {f.name: f.read_bytes() for f in ov.iterdir()}
    assert rodar(p, "--aplicar") == 2  # recusa de proposito: a segunda vez perderia a guarda do original
    assert {f.name: f.read_bytes() for f in ov.iterdir()} == depois  # rodar de novo nao muda nada
    assert rodar(p, "--desfazer") == 0
    assert {f.name: f.read_bytes() for f in ov.iterdir()} == antes


def test_conferir_acusa_lista_com_rosto_de_personagem(tmp_path, monkeypatch):
    p = montar(tmp_path, monkeypatch)
    rodar(p, "--aplicar")
    (p / "override" / R.LUA).write_text("portraits =\n{\n\t{'GEMEO', 1},\n}\n")
    assert rodar(p, "--conferir") == 1


def test_retrato_da_equipe_ja_gravado_fica(tmp_path, monkeypatch):
    """a montagem do zero poe a equipe antes: o recorte dela vale, e outro dono do mesmo nome continua parando tudo"""
    p = montar(tmp_path, monkeypatch)
    dela = {x: bmp("outro recorte", (210, 330)) for x in ("EUS", "EUM", "EUL")}
    for x, b in dela.items():
        (p / f"override/{x}.bmp").write_bytes(b)
    with pytest.raises(SystemExit):
        rodar(p, "--aplicar")
    (p / ".equipe-padrao.json").write_text('{"arquivos": ["characters/EU.chr", "override/EUS.bmp", "override/EUM.bmp", "override/EUL.bmp"]}')
    assert rodar(p, "--aplicar") == 0
    assert {f.name: f.read_bytes() for f in (p / "override").iterdir() if f.name.lower().startswith("eu")} == {f"{x}.bmp": b for x, b in dela.items()}
    assert "'EU'" in (p / "override" / R.LUA).read_text()


def test_recorte_nos_tres_tamanhos_sem_esticar():
    im = Image.new("RGB", (420, 900), "black")
    im.paste("white", (100, 200, 300, 400))  # quadrado
    b = io.BytesIO()
    im.save(b, "PNG")
    for t, d in R.recortar(b.getvalue()).items():
        r = Image.open(io.BytesIO(d))
        assert r.size == R.TAMANHOS[t] and r.mode == "RGB"
        x0, y0, x1, y1 = r.convert("L").point(lambda v: 255 * (v > 127)).getbbox()
        assert abs((x1 - x0) - (y1 - y0)) <= 2


def test_nome_base_cabe_com_a_letra_do_tamanho():
    assert R.base_do_nome("BLADEL") == "BLADE"
    assert R.base_do_nome("yanner2a") == "YANNE2A"
    assert len({R.base_do_nome("yanner2" + c) for c in "abcdef"}) == 6
