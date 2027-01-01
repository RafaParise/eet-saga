"""Testes do retratos_consertar.py no mesmo jogo de mentira do test_retratos_unicos.py."""
import struct
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import retratos_consertar as C  # noqa: E402
import test_retratos_unicos as T  # noqa: E402
import retratos_unicos as U  # noqa: E402

# Khalid (0) e Jaheira (1) tem nome; Campones (2) e generico
FICHAS = [(0, "ret0l"), (1, "ret1l"), (2, "ret1l"), (2, "ret2l"), (2, "ret2l"), (2, "ret0l", "", "CONV", 4), (2, "ret4l", "", "CONV", 4), (2, "ret4l", "", "CONV", 4),
          (2, "ret3l")]  # o ret3l e de uma ficha so: nao se oferece


@pytest.fixture
def pasta(tmp_path, monkeypatch):
    T.jogo(tmp_path, monkeypatch, FICHAS, ["ret1l", "ret6l"], ["RECOR", "RET5", "RET7"], extra=True)
    monkeypatch.setattr(C, "PRONTOS", {"p0.chr": "RET5"})
    return tmp_path


def tudo(p):
    return {x.relative_to(p): x.read_bytes() for x in p.rglob("*") if x.is_file()}


def retrato(p, n):
    return U.R.nome8((p / f"override/c{n}.cre").read_bytes(), 0x34)


def test_simulacao_nao_grava(pasta):
    antes = tudo(pasta)
    assert C.main([str(pasta)]) == 0
    assert tudo(pasta) == antes


def test_aplica_zera_as_faltas_e_desfaz_igual(pasta):
    antes = tudo(pasta)
    assert C.main([str(pasta), "--aplicar"]) == 0
    s = U.levantar(U.Fichas(pasta))
    assert not s["B"] and not s["D"] and not s["E"]
    assert retrato(pasta, 0) == "ret0l" and retrato(pasta, 1) == "ret1l"  # personagem nao muda
    assert retrato(pasta, 2) == "ret2l"  # mesmo povo, e nao o ret3l
    assert retrato(pasta, 5) == "ret4l"  # o anao so recebe rosto de anao
    assert C.main([str(pasta), "--aplicar"]) == 2  # nao aplica por cima
    assert C.main([str(pasta), "--desfazer"]) == 0
    assert tudo(pasta) == antes


def test_pronto_so_muda_se_tem_falta_e_so_no_retrato(pasta):
    a, b = ((pasta / f"characters/p{i}.chr").read_bytes() for i in (0, 1))
    C.main([str(pasta), "--aplicar"])
    n, o = (pasta / "characters/p0.chr").read_bytes(), 0x64
    assert n != a and n[:o + 0x34] == a[:o + 0x34] and n[o + 0x44:] == a[o + 0x44:]
    assert (pasta / "characters/p1.chr").read_bytes() == b


def test_sem_b_deixa_os_figurantes_e_ainda_zera_d_e_e(pasta):
    antes = {p.name: p.read_bytes() for p in (pasta / "override").glob("*.cre")}
    assert C.main([str(pasta), "--aplicar", "--sem-b"]) == 0
    assert antes == {p.name: p.read_bytes() for p in (pasta / "override").glob("*.cre")}
    s = U.levantar(U.Fichas(pasta))
    assert s["B"] and not s["D"] and not s["E"]


def test_rosto_com_nome_de_personagem_nao_vai_para_figurante(tmp_path, monkeypatch, capsys):
    T.jogo(tmp_path, monkeypatch, [(0, "ret0l"), (2, "ret0l"), (2, "khali1"), (2, "khali1")], (), ["RET5"], extra=True)
    (tmp_path / "override/khali1.bmp").write_bytes(T.bmp(T.desenho(60)))
    C.main([str(tmp_path)])
    assert "SEM: c1" in capsys.readouterr().out


def test_sem_rosto_que_sirva_avisa_e_nao_mexe(tmp_path, monkeypatch, capsys):
    T.jogo(tmp_path, monkeypatch, [(0, "ret0l"), (2, "ret0l", "", "CONV", 6)], (), ["RET5"], extra=True)
    antes = (tmp_path / "override/c1.cre").read_bytes()
    C.main([str(tmp_path), "--aplicar"])
    assert "SEM: c1" in capsys.readouterr().out and (tmp_path / "override/c1.cre").read_bytes() == antes


def test_gosma_sai_de_cima_do_quayle(tmp_path, monkeypatch):
    T.jogo(tmp_path, monkeypatch, [(0, "quaylem", "quaylel")], (), ["RET5"], extra=True)
    ov = tmp_path / "override"
    dele, gosma = T.bmp(T.desenho(50)), T.bmp(T.desenho(51))
    (ov / "quaylel.bmp").write_bytes(dele)
    (ov / "quaylem.bmp").write_bytes(gosma)
    (ov / "quaylem.cre").write_bytes(T.ficha(2, "quaylem"))
    monkeypatch.setattr(T, "NO_JOGO", {("quaylem", 1): dele})
    assert set(U.levantar(U.Fichas(tmp_path, True))["C"]) == {"khalid"}
    C.main([str(tmp_path), "--aplicar"])
    assert (ov / "quaylem.bmp").read_bytes() == dele and (ov / "uvgosma.bmp").read_bytes() == gosma
    assert U.R.nome8((ov / "quaylem.cre").read_bytes(), 0x34) == "uvgosma"
    assert not U.levantar(U.Fichas(tmp_path, True))["C"]


def test_registro_guarda_o_tamanho_da_ficha(pasta):
    antes = {p.name: p.stat().st_size for p in (pasta / "override").glob("*.cre")}
    C.main([str(pasta), "--aplicar"])
    assert antes == {p.name: p.stat().st_size for p in (pasta / "override").glob("*.cre")}
    assert struct.unpack_from("<i", (pasta / "override/c2.cre").read_bytes(), 8)[0] == 2


def test_mesma_pessoa_volta_ao_rosto_dela_so_se_estiver_com_o_errado(pasta, monkeypatch):
    antes = tudo(pasta)
    monkeypatch.setattr(C, "MESMA", {"c6": ("ret4l", "ret2l"), "c0": ("ret7l", "ret2l"), "c1": ("ret1l", "naotem"), "nada": ("a", "ret2l")})
    C.main([str(pasta), "--aplicar", "--sem-b"])
    assert [retrato(pasta, n) for n in (6, 0, 1)] == ["ret2l", "ret0l", "ret1l"]
    C.main([str(pasta), "--desfazer"])
    assert tudo(pasta) == antes


def test_medio_que_falta_e_copia_do_grande(tmp_path, monkeypatch):
    """P373: a conversa so desenha o M. Com L e sem M, copia; com M, nao mexe; sem L, pede desenho novo e fica como esta"""
    T.jogo(tmp_path, monkeypatch, [(0, "sunas"), (1, "temms"), (2, "semls")], (), ["RET5"], extra=True)
    ov = tmp_path / "override"
    for i, n in enumerate(("sunas", "SUNAL", "temms", "temml", "temmm", "semls")):
        (ov / f"{n}.bmp").write_bytes(T.bmp(T.desenho(60 + i)))
    antes = tudo(tmp_path)
    C.main([str(tmp_path), "--aplicar", "--sem-b"])
    assert (ov / "SUNAM.BMP").read_bytes() == (ov / "SUNAL.bmp").read_bytes()
    assert (ov / "temmm.bmp").read_bytes() == antes[Path("override/temmm.bmp")]
    assert not [p for p in ov.iterdir() if p.name.lower() in ("semlm.bmp", "temmm.bmp") and p.name != "temmm.bmp"]
    C.main([str(tmp_path), "--desfazer"])
    assert tudo(tmp_path) == antes
