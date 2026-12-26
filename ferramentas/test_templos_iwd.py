"""templos_iwd.tph (1600) instalado uma e duas vezes num jogo de rascunho com as lojas da saga; o conferidor sai de muitas diferencas para 0"""
import shutil
import subprocess
from pathlib import Path

import pytest
import templos_iwd as t

JOGO = Path.home() / "Jogos/_prova-e"  # copia ainda sem o 1600
MOD = Path(__file__).resolve().parent.parent / "mods/univo_eet"
precisa = pytest.mark.skipif(not (JOGO / "chitin.key").exists() or not shutil.which("weidu"), reason="precisa do jogo e do WeiDU")


def test_comparar():
    assert t.comparar({"sppr215": 60, "sppr315": 9}, {"sppr214": 60}, t.TROCA2) == []
    assert t.comparar({"sppr214": 60, "sppr215": 20}, {"sppr214": 60}, t.TROCA2) == [("sppr214", None, 60), ("sppr215", 60, 20)]


def test_descricao():
    assert t.ruins_na_descricao({"a": "", "b": "Por que você quer ir para lá?", "c": "Graça Felina\n(Alteração)\n\nNível: 2\nAlcance: Toque\n" + "x" * 60}) == ["b"]


@precisa
def test_instala_e_confere(tmp_path, capsys):
    (tmp_path / "override").mkdir()
    (tmp_path / "lang/pt_BR").mkdir(parents=True)
    shutil.copy(JOGO / "chitin.key", tmp_path)
    shutil.copy(JOGO / "lang/pt_BR/dialog.tlk", tmp_path / "lang/pt_BR")
    (tmp_path / "lang/en_US").mkdir()  # o WeiDU so reconhece jogo EE pela pasta en_US
    shutil.copy(JOGO / "lang/en_US/dialog.tlk", tmp_path / "lang/en_US")
    (tmp_path / "data").mkdir()  # um atalho por arquivo: o leitor nao entra em pasta que e atalho
    for p in (JOGO / "data").iterdir():
        (tmp_path / "data" / p.name).symlink_to(p.resolve())
    for p in (JOGO / "override").iterdir():
        if p.suffix.lower() in (".sto", ".ids") or p.name.lower() == "speldesc.2da" or (p.suffix.lower() == ".spl" and p.name.lower()[:2] in ("sp", "iw", "id", "ef")):
            shutil.copy(p, tmp_path / "override" / p.name.lower())
    assert t.main([str(tmp_path)]) == 1
    antes, saidas = capsys.readouterr().out, []
    for i in range(2):
        m = tmp_path / f"m{i}"
        m.mkdir()
        shutil.copy(MOD / "lib/templos_iwd.tph", m / "x.tph")
        shutil.copy(MOD / "tra/pt_br/setup.tra", m / "setup.tra")
        (m / f"m{i}.tp2").write_text(f"BACKUP ~m{i}/backup~\nAUTHOR ~univo~\nLANGUAGE ~pt~ ~pt~ ~m{i}/setup.tra~\nBEGIN @998\nINCLUDE ~m{i}/x.tph~\n")
        r = subprocess.run(["weidu", f"m{i}/m{i}.tp2", "--game", ".", "--use-lang", "pt_BR", "--language", "0", "--no-exit-pause", "--noautoupdate", "--skip-at-view", "--force-install", "0"],
                           cwd=tmp_path, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=100)
        assert "SUCCESSFULLY INSTALLED" in r.stdout and "WARNINGS" not in r.stdout, r.stdout[-1500:]
        saidas.append({p.name: p.read_bytes() for p in (tmp_path / "override").iterdir() if p.suffix in (".sto", ".spl", ".2da")})
        assert t.main([str(tmp_path)]) == 0, capsys.readouterr().out + antes[-300:]
    assert saidas[0] == saidas[1]
