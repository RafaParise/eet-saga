"""titulos.tph com WeiDU de verdade num jogo de mentira: tres pontos da tela, o numero de cada biografia, duas vezes igual, e recusa de tela desconhecida."""
import os
import re
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import equipe_padrao as q
import provar_titulos as pt
import titulos_na_ficha as f
from lojas_itens import Leitor

COPIA = Path(os.environ.get("EET_COPIA", Path.home() / "Jogos/_prova-l18t"))
LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib"
TELA = '\t\ttext lua "characters[currentID].class"\n' * 2 + '\t\ttooltip lua "characters[id].class"\n\treturn char.class\n'


def montar(t, tela):
    for d in ("override", "lang/pt_BR", "univo_eet/lib", "characters"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    lingua, falas = q.ler_tlk(COPIA / "lang/pt_BR/dialog.tlk")
    q.gravar_tlk(t / "lang/pt_BR/dialog.tlk", lingua, falas[:1000])
    (t / "lang/en_US").symlink_to("pt_BR")
    (t / "characters/OBBLADE.bio").write_bytes("  Rafael, o que canta.\r\n  Fim.".encode())
    (t / "override/ui.menu").write_text(tela, encoding="utf-8")
    for a in ("titulos.tph", "titulos.lua"):
        shutil.copy(LIB / a, t / "univo_eet/lib")
    inc = "INCLUDE ~univo_eet/lib/titulos.tph~\n"
    (t / "m.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()


def instalar(t, k):
    r = subprocess.run(["weidu", "m.tp2", "--force-install", k, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"], cwd=t, capture_output=True, text=True)
    return "SUCCESSFULLY INSTALLED" in r.stdout, r.stdout[-1500:]


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_instala_duas_vezes(tmp_path):
    montar(tmp_path, TELA)
    vezes = []
    for k in "01":
        certo, saida = instalar(tmp_path, k)
        assert certo, saida
        vezes.append([(tmp_path / f"override/{n}").read_bytes() for n in ("ui.menu", "m_uvtitu.lua")])
    assert vezes[0] == vezes[1]
    tela, lua = (x.decode("utf-8") for x in vezes[0])
    assert tela.count("uvTitulo(characters[currentID])") == 2 and tela.count("uvTitulo(characters[id])") == 1 and "return char.class" in tela
    n = {t: int(x) for x, t in re.findall(r'\[(-?\d+)\] = "([^"]+)"', lua)}
    assert "%uv_" not in lua and "'^%s+'" in lua and Leitor(tmp_path).txt(n["Cantor da Donzela Sombria"]).split() == "Rafael, o que canta. Fim.".split()
    assert n["Fúria Vermelha"] < 0  # sem o .bio: numero que ninguem tem


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_recusa_tela_desconhecida(tmp_path):
    montar(tmp_path, TELA.replace("tooltip", "outra"))
    certo, saida = instalar(tmp_path, "0")
    assert not certo and "outra ficha" in saida


@pytest.mark.skipif(not shutil.which("luajit"), reason="precisa do luajit")
@pytest.mark.parametrize("nome,pc,numero,texto,quer", [
    ("Rafael Parise", 1, 0xF0000D, "  Desde os primeiros instantes de vida, Rafael Parise, editado", "Cantor da Donzela Sombria"),
    ("Rafael Parise", 1, 0xF0000D, "Bodil Gunnhildr nasceu nos gelados picos", "Espadachim"),  # o defeito do P384: a biografia da outra
    ("Boddil Gunnhildr", 1, 0xF00012, "Bodil Gunnhildr nasceu nos gelados picos", "Fúria Vermelha"),
    ("Xan", 1, 0xFFFFFFFF, "", "Espadachim"), ("Xan", 1, 0xF0000D, "Era uma vez", "Espadachim"), ("Xan", 0, 210206, "", "Manto-Cinzento"),
    ("Rafael Parise", 0, 0xF0000D, "Desde os primeiros instantes de vida, Rafael Parise", "Espadachim")])
def test_a_placa(tmp_path, nome, pc, numero, texto, quer):
    lua = re.sub(r"%uv_bio_(\d)%", r"-\1", (LIB / "titulos.lua").read_text(encoding="utf-8"))
    (tmp_path / "t.lua").write_text(f"function Infinity_FetchString() return '{texto}' end\n{lua}\nio.write(uvTitulo({{name='{nome}', PC={pc}, biography={numero}, class='Espadachim'}}))", encoding="utf-8")
    r = subprocess.run(["luajit", "t.lua"], cwd=tmp_path, capture_output=True, text=True)
    assert (r.stdout, r.stderr) == (quer, "")


def test_saves_acusa_numero_trocado(tmp_path, monkeypatch):
    def cre(dono, bio):
        d = bytearray(0x300)
        struct.pack_into("<I", d, 0x1CC, bio)
        d[0x234], d[0x280:0x283] = 7, dono
        return bytes(d)
    (tmp_path / "BALDUR.gam").write_bytes(b"x")
    rec = {"xan": {"titulo": "Manto-Cinzento"}}
    for bio, certas, erradas in ((210206, 1, 0), (5, 0, 1)):
        monkeypatch.setattr(f, "equipe", lambda _: [("", cre(b"xan", bio)), ("", cre(b"bob", 1))])
        niveis, ruim = f.nos_saves([tmp_path], {210206: "Manto-Cinzento"}, rec)
        assert (len(niveis), len(ruim)) == (certas, erradas)


def test_a_prova_acusa():
    linhas = ["placa 0 [Bardo] [Bardo]", "INFO: LUA: UVREF placa 1 [Lutador] [Lutador]"]  # o motor das provas ja tira o prefixo; o jogo.log nao
    tem = pt.lidos(linhas)
    assert pt.erros("x", [None, None], tem) == []
    assert pt.erros("x", [None, "Fúria"], tem) == ["x, lugar 1: 'Lutador' em vez de 'Fúria'"]
    assert pt.erros("x", [None, None], pt.lidos(["UVREF placa 0 [Manto-Cinzento] [Bardo]", linhas[1]]))  # impostor com titulo
    assert pt.erros("x", [None] * 6, tem)
