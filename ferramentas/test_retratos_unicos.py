"""Testes do retratos_unicos.py com desenhos e um jogo de mentira."""
import io
import random
import struct
import sys
from pathlib import Path

import pytest
from PIL import Image, ImageFilter, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
import retratos_unicos as U  # noqa: E402


def desenho(semente):
    r = random.Random(semente)
    im = Image.new("L", (14, 22))
    im.putdata([r.randrange(256) for _ in range(14 * 22)])
    return im.resize((210, 330), Image.BICUBIC).convert("RGB")


def bmp(im):
    b = io.BytesIO()
    im.save(b, "BMP")
    return b.getvalue()


MUDANCAS = {
    "igual": lambda im: im,
    "menor": lambda im: im.resize((54, 84), Image.BOX),
    "recolorido": lambda im: ImageOps.colorize(im.convert("L"), (30, 0, 60), (150, 200, 120)),
    "espelhado": ImageOps.mirror,
    "recortado": lambda im: im.crop((20, 20, 188, 284)).resize((210, 330)),
    "escuro": lambda im: im.point(lambda v: v // 3),
    "borrado": lambda im: im.filter(ImageFilter.GaussianBlur(4)),
}


@pytest.mark.parametrize("como", MUDANCAS)
def test_acha_o_mesmo_desenho_mudado(como):
    a = desenho(1)
    pares = U.semelhantes({"a": bmp(a), "b": bmp(MUDANCAS[como](a)), "c": bmp(desenho(2))})
    assert [p[2:] for p in pares if p[0] >= U.CERTO] == [("a", "b")]


def test_desenhos_diferentes_nao_casam():
    assert not [p for p in U.semelhantes({str(i): bmp(desenho(i)) for i in range(25)}) if p[0] >= U.CERTO]


def test_imagem_quebrada_ou_lisa_nao_casa():
    liso = bmp(Image.new("RGB", (54, 84), "black"))
    assert U.semelhantes({"a": b"nada", "b": liso, "c": liso, "d": bmp(desenho(3))}) == []


FALAS = ["o camponês e a camponesa viram um soldado; o mago fala com a guarda.", "um escavador, um camponês, uma guarda, o mago e o soldado",
         "o capitão e o ferreiro", "um capitão sem navio", "Khalid! Jaheira! Khalid veio de Amn", "o escavador viu a camponesa"]


@pytest.mark.parametrize("nome,sai", [
    ("Khalid", {"khalid"}), ("Camponês", set()), ("Refugiado(a)", set()), ("Soldado de Amn", set()), ("Capitão Pudu", {"pudu"}),
    ("Maxiel de Silverymoon", {"maxiel", "silverymoon"}), ("Escavadores", set()), ("", set()), ("<CHARNAME>", set()), ("Guarda Lurraxol", set())])
def test_nome_proprio(nome, sai):
    assert U.proprias(nome, U.vocabulario(FALAS)) == sai


def test_nome_curto_e_completo_sao_a_mesma_pessoa_e_a_familia_nao():
    n = {"corwin": {"corwin"}, "schael corwin": {"schael", "corwin"}, "arden thurlow": {"arden", "thurlow"}, "baldemar thurlow": {"baldemar", "thurlow"}, "thurlow": {"thurlow"}}
    de = U.pessoas({k: frozenset(v) for k, v in n.items()})
    assert de["corwin"] == de["schael corwin"]
    assert len({de["arden thurlow"], de["baldemar thurlow"], de["thurlow"]}) == 3


def ficha(num, peq, gra="", fala="CONV", raca=1):
    d = bytearray(0x2D4)
    d[:8] = b"CRE V1.0"
    struct.pack_into("<i", d, 8, num)
    d[0x34:0x3C], d[0x3C:0x44] = peq.encode().ljust(8, b"\0"), (gra or peq).encode().ljust(8, b"\0")
    d[0x272], d[0x237] = raca, 1
    d[0x2CC:0x2D4] = fala.encode().ljust(8, b"\0")
    return bytes(d)


NO_JOGO = {}  # (nome, tipo) -> bytes: o que esta nos .bif


def jogo(tmp_path, monkeypatch, fichas, prontos=(), lista=(), desenhos=8, extra=False, postas=None):
    """postas: numeros das fichas que o roteiro cria; None = todas"""
    nomes = ["Khalid", "Jaheira", "Camponês", "Gaelan Bayle", "Gaylan Bayle"]
    (tmp_path / "override").mkdir()
    (tmp_path / "characters").mkdir()
    for i in range(desenhos):
        (tmp_path / f"override/ret{i}l.bmp").write_bytes(bmp(desenho(i)))
    (tmp_path / "override/recorl.bmp").write_bytes(bmp(MUDANCAS["recolorido"](desenho(0))))
    for i, (num, *r) in enumerate(fichas):
        (tmp_path / f"override/c{i}.cre").write_bytes(ficha(num, *r))
    for i, r in enumerate(prontos):
        c = ficha(0, r)
        (tmp_path / f"characters/p{i}.chr").write_bytes(b"CHR V2.0" + b"Pronto".ljust(32, b"\0") + struct.pack("<II", 0x64, len(c)) + bytes(0x64 - 0x30) + c)
    (tmp_path / "override/action.ids").write_text("7 CreateCreature(S:NewObject*,P:Location*,I:Face*DIR)\n30 SetGlobal(S:Name*,S:Area*,I:Value*)\n")
    linhas = "".join(f'AC\n{7 if postas is None or i in postas else 30}OB\n0 0 0OB\n0 0 0 0 0"c{i}" "" AC\n' for i in range(len(fichas)))
    (tmp_path / "override/cena.bcs").write_text(linhas)
    (tmp_path / "override" / U.R.LUA).write_text("portraits =\n{\n" + "".join(f"\t{{'{n}', 1}},\n" for n in lista) + "}\n")

    class Falso:
        def __init__(self, pasta):
            self.over = {p.name.lower(): p for p in (Path(pasta) / "override").iterdir()}
            self.tlk = nomes + FALAS
            self.jogo = type("J", (), {"recursos": list(NO_JOGO), "conteudo": staticmethod(lambda n, t: NO_JOGO[n, t])})

        def nomes(self, ext):
            return sorted(x[:-4] for x in self.over if x.endswith("." + ext))

        def ler(self, n, ext):
            return self.over[f"{n}.{ext}"].read_bytes()

        def txt(self, i):
            return nomes[i]
    monkeypatch.setattr(U.R, "Leitor", Falso)
    if extra:
        return None
    return U.levantar(U.Fichas(tmp_path))


def test_jogo_certo_nao_tem_falta(tmp_path, monkeypatch):
    s = jogo(tmp_path, monkeypatch, [(0, "ret0l"), (0, "ret0l"), (1, "ret1l"), (2, "ret2l"), (2, "ret3l")], ["ret4l", "ret5l"], ["RET6", "RET7"])
    assert not any(s[k] for k in "ABCDE") and s["personagens"] == 2


def test_cada_falta_aparece(tmp_path, monkeypatch):
    s = jogo(tmp_path, monkeypatch, [(0, "ret0l"), (1, "recorl"), (1, "ret1l"), (2, "ret1l"), (3, "ret3l"), (4, "ret3l")], ["ret1l", "ret5l", "ret5l"], ["RECOR", "RET6", "NADA"])
    assert list(s["A"].values()) == [["jaheira", "khalid"]]  # o mesmo rosto recolorido
    assert list(s["B"].values()) == [[["jaheira"], ["campones"]]]
    assert set(s["C"]) == {"jaheira"}
    assert [x[0] for x in s["D"]] == ["p0.chr", "p2.chr"]
    assert [x[0] for x in s["E"]] == ["RECOR", "NADA"]
    assert [g for _, g in s["versoes"]] == [["gaelan bayle", "gaylan bayle"]]


def test_pequeno_diferente_do_grande_e_falta(tmp_path, monkeypatch):
    assert set(jogo(tmp_path, monkeypatch, [(0, "ret0l", "ret1l")])["C"]) == {"khalid"}


def test_quem_nao_fala_nao_conta(tmp_path, monkeypatch):
    assert jogo(tmp_path, monkeypatch, [(0, "ret0l"), (1, "ret0l", "", "NONE")])["A"] == {}


def test_programa_grava_doc_e_folhas_e_sai_1(tmp_path, monkeypatch):
    pasta, saida = tmp_path / "jogo", tmp_path / "saida"
    pasta.mkdir()
    jogo(pasta, monkeypatch, [(0, "ret0l"), (1, "recorl"), (1, "ret1l")], ["ret1l"], ["RECOR", "RET6"])
    saida.mkdir()
    antes = {p: p.read_bytes() for p in pasta.rglob("*") if p.is_file()}
    assert U.main([str(pasta), "--doc", str(saida / "d.md"), "--folha", str(saida), "--conferir"]) == 1
    assert "jaheira; khalid" in (saida / "d.md").read_text()
    assert {p.name for p in saida.glob("*.jpg")} == {"A-repetido-01.jpg", "C-varios-rostos-01.jpg", "D-prontos-01.jpg", "E-lista-01.jpg"}
    assert antes == {p: p.read_bytes() for p in pasta.rglob("*") if p.is_file()}  # so le


def test_ficha_que_o_jogo_nunca_poe_na_tela_nao_conta(tmp_path, monkeypatch):
    s = jogo(tmp_path, monkeypatch, [(0, "ret0l"), (1, "ret0l"), (1, "ret1l")], postas={0, 2})
    assert s["fichas"] == 2 and not s["A"] and not s["C"]
    assert U.levantar(U.Fichas(tmp_path, todas=True))["A"]


def test_mesma_pessoa_escrita_de_dois_jeitos_nao_pede_rosto(tmp_path, monkeypatch):
    s = jogo(tmp_path, monkeypatch, [(3, "ret0l"), (4, "ret0l")])
    assert not s["A"] and s["versoes"] and s["faltam"] == {"gente": 0, "criatura": 0}


def test_motivo_tira_a_ficha_de_c_e_homonimo_de_outra_raca_nao_conta(tmp_path, monkeypatch):
    jogo(tmp_path, monkeypatch, [(0, "ret0l"), (0, "ret1l"), (1, "ret2l", "", "UMA"), (1, "ret3l", "", "OUTRA", 4)], extra=True)
    f = U.Fichas(tmp_path)
    assert set(U.levantar(f)["C"]) == {"khalid"}
    assert not U.levantar(f, {"c1": "disfarce"})["C"]


@pytest.mark.parametrize("entrada,sai", [("NJAHEIR", "jaheira"), ("BDIMOEN", "imoen"), ("NEDWIN", "edwin"), ("GNOMO01", None), ("HELM", None), ("SKAN", None)])
def test_dono_pelo_nome_do_arquivo(entrada, sai):
    assert U.dono_pelo_nome(entrada, {"jaheira", "imoen", "edwin", "gnomodafenda", "helmuth", "skandar"}) == sai


def test_nome_de_gente_escrito_em_minuscula_nas_falas_segue_nome():
    comuns = U.vocabulario(["falei com elminster", "o elminster veio", "o velho mago", "um velho mago"])
    assert U.proprias("Elminster", comuns) == {"elminster"} and not U.proprias("Velho Mago", comuns)
