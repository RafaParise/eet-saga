"""duet_continuidade.py: o pacote sai só do que está no git público, recusa dado pessoal, e nenhuma conta recebe a parte de outra"""
import io
import json
import re
import subprocess
import zipfile

import pytest

import duet_continuidade as m


def repo(tmp_path, texto):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/a.md").write_text(texto, encoding="utf-8")
    (tmp_path / "docs/foto.png").write_bytes(b"x")
    (tmp_path / "segredo.md").write_text("fora da lista", encoding="utf-8")
    g = ["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@t"]
    for c in (["init", "-q"], ["add", "docs", "segredo.md"], ["commit", "-qm", "x"]):
        subprocess.run([*g, *c], check=True)
    (tmp_path / "docs/solto.md").write_text("sem commit", encoding="utf-8")
    return tmp_path


def test_pacote(tmp_path):
    b, nome = m.montar(repo(tmp_path, "texto"), passagem=tmp_path / "DUET-PASSAGEM.md")
    assert re.fullmatch(r"eet-continuidade-[0-9a-f]{8}\.zip", nome)
    assert sorted(zipfile.ZipFile(io.BytesIO(b)).namelist()) == ["eet/LEIA-PRIMEIRO.md", "eet/docs/a.md"]
    (tmp_path / "DUET-PASSAGEM.md").write_text("o que o canal aprendeu", encoding="utf-8")
    b, _ = m.montar(tmp_path, passagem=tmp_path / "DUET-PASSAGEM.md")
    assert "eet/DUET-PASSAGEM.md" in zipfile.ZipFile(io.BytesIO(b)).namelist()


@pytest.mark.parametrize("ruim", ["fulano" + "@" + "gmail.com", "123.456.789" + "-00"])
def test_recusa_dado_pessoal(tmp_path, ruim):
    with pytest.raises(ValueError):
        m.montar(repo(tmp_path, ruim))


def test_partes_nao_se_repetem():
    r = json.loads((m.AQUI / "rodada.json").read_text(encoding="utf-8"))
    contas = [k for k in r if k not in ("comum", "revisao")]
    assert len(contas) == 4
    nomes = [re.match(r"DUET-[\w-]+\.md", t)[0] for c in contas for t in r[c]]
    assert len(nomes) == len(set(nomes))
    for c in contas:
        t = m.mensagem(r, c, "p.zip")
        assert "p.zip" in t and "{zip}" not in t and all(n in t for n in nomes if any(x.startswith(n) for x in r[c])) and "@" not in t


def test_ideias_so_as_limpas(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(m, "IDEIAS", ("LIMPA", "SUJA", "AUSENTE"))
    (tmp_path / "LIMPA.md").write_text("uma ideia", encoding="utf-8")
    (tmp_path / "SUJA.md").write_text("canal " + "claude" + ".ai/duet/chan_01abc", encoding="utf-8")
    assert [n for n, _ in m.ideias(tmp_path)] == ["ideias/LIMPA.md"] and "ideias/SUJA.md" in capsys.readouterr().out


def test_segunda_rodada():
    r = json.loads((m.AQUI / "rodada2.json").read_text(encoding="utf-8"))
    t = m.mensagem(r, "consertos", "p.zip")
    assert t.startswith("Segunda rodada da EET, parte: consertos.") and "{zip}" not in t and "6. DUET-PEDIDOS-ABERTOS.md" in t
