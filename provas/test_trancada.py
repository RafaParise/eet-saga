"""a prova que grava no override por conta propria roda com a copia trancada do comeco ao fim"""
import ast
import contextlib
import re
import sys
import types
from pathlib import Path

import pytest

import trancada

AQUI = Path(__file__).parent
GRAVA = {"write_bytes", "write_text", "unlink", "devolve"}
FORA = {  # nao abrem partida, ou nao mexem na copia
    "encolher_fotos.py", "interface_escondida.py", "weidu_leitura.py",
    "prototipo_pintar_item.py",  # prototipo sem main(), aposentado pelo provar_pintura_item.py
}


@pytest.fixture
def rapida(monkeypatch):
    """prova_rapida de mentira, que anota quem pegou e largou a tranca"""
    diario = []

    @contextlib.contextmanager
    def tranca(copia, *_):
        diario.append(f"pega {copia.name}")
        try:
            yield
        finally:
            diario.append(f"larga {copia.name}")
    p = types.SimpleNamespace(tranca=tranca, diario=diario)
    monkeypatch.setitem(sys.modules, "prova_rapida", p)
    return p


def chama(monkeypatch, rapida, *args, erro=None, dentro=()):
    def main():
        rapida.diario.append("grava")
        for d in dentro:
            with rapida.tranca(d):
                rapida.diario.append("joga")
        if erro:
            raise erro
        return 7
    monkeypatch.setattr(sys, "argv", ["prova.py", *map(str, args)])
    return trancada.rodar(main)


def test_grava_so_depois_da_tranca_e_nao_espera_por_si_mesma(tmp_path, monkeypatch, rapida):
    c = tmp_path / "_prova-x"
    c.mkdir()
    antes = rapida.tranca
    assert chama(monkeypatch, rapida, c, tmp_path / "destino", dentro=[c]) == 7
    assert rapida.diario == ["pega _prova-x", "grava", "joga", "larga _prova-x"]
    assert rapida.tranca is antes


def test_outra_copia_continua_com_a_tranca_dela(tmp_path, monkeypatch, rapida):
    a, b = tmp_path / "_prova-a", tmp_path / "_prova-b"
    a.mkdir(), b.mkdir()
    chama(monkeypatch, rapida, a, dentro=[b])
    assert rapida.diario == ["pega _prova-a", "grava", "pega _prova-b", "joga", "larga _prova-b", "larga _prova-a"]


def test_erro_no_meio_larga_a_tranca(tmp_path, monkeypatch, rapida):
    c = tmp_path / "_prova-x"
    c.mkdir()
    with pytest.raises(SystemExit):
        chama(monkeypatch, rapida, c, erro=SystemExit(1))
    assert rapida.diario[-1] == "larga _prova-x"


def test_so_comparar_e_sem_copia_nao_esperam_ninguem(tmp_path, monkeypatch, rapida):
    c = tmp_path / "_prova-x"
    c.mkdir()
    chama(monkeypatch, rapida, c, "--so-comparar")
    chama(monkeypatch, rapida, "--help")
    assert rapida.diario == ["grava", "grava"]


def grava_por_fora(texto):
    """tem um try cujo finally grava, apaga ou devolve arquivo: o jeito de antes, de mexer na copia por conta propria"""
    return any(isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute) and c.func.attr in GRAVA
               for n in ast.walk(ast.parse(texto)) if isinstance(n, ast.Try) for b in n.finalbody for c in ast.walk(b))


def test_nenhuma_prova_grava_na_copia_sem_tranca():
    soltas = [f.name for f in sorted(AQUI.glob("*.py")) if not f.name.startswith("test_") and f.name not in FORA
              and grava_por_fora(t := f.read_text(encoding="utf-8")) and not re.search(r"^    sys\.exit\(trancada\.rodar\(main", t, re.M)]
    assert not soltas, f"gravam na copia sem tranca (usar postos= ou trancada.rodar): {soltas}"
