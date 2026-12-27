"""provar_municao.py: o tiro lento da prova volta ao que era, byte a byte, e nada sobra no override"""
import shutil
import struct
from pathlib import Path

import provar_municao as p
import pytest

JOGO = Path.home() / "Jogos/_prova-cong-pc3"


def test_so_a_velocidade_muda():
    b = bytes(range(256)) * 2
    z = p.mais_lento(b, 2)
    assert len(z) == len(b) and struct.unpack_from("<H", z, 0x0A)[0] == 2 and z[:0x0A] == b[:0x0A] and z[0x0C:] == b[0x0C:]


@pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
def test_devolve_mesmo_com_erro(tmp_path, monkeypatch):
    (tmp_path / "override").mkdir()
    for n in ("chitin.key", "dialog.tlk"):
        if (JOGO / n).exists():
            shutil.copy(JOGO / n, tmp_path)
    (tmp_path / "data").symlink_to((JOGO / "data").resolve())
    (tmp_path / "lang").symlink_to((JOGO / "lang").resolve())
    for x in (JOGO / "override").iterdir():
        if x.name.lower() in ("projectl.ids", "1dagg12.pro", "pshamma.pro"):
            shutil.copy(x, tmp_path / "override")
    antes = {x.name: x.read_bytes() for x in (tmp_path / "override").iterdir()}
    vistos = {}

    def falha(argv):
        vistos.update({x.name: x.read_bytes() for x in (tmp_path / "override").iterdir()})
        raise RuntimeError
    monkeypatch.setattr(p.g, "main", falha)
    with pytest.raises(RuntimeError):
        p.main([str(tmp_path), "x", "--municao", "dagg12,ax1h04,bull01,dagg12", "--devagar"])
    mudou = {n for n in vistos if vistos[n] != antes.get(n)}
    assert mudou and all(struct.unpack_from("<H", vistos[n], 0x0A)[0] == 2 for n in mudou)
    assert {x.name: x.read_bytes() for x in (tmp_path / "override").iterdir()} == antes


@pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
def test_nome_errado_nao_vira_prova():
    with pytest.raises(SystemExit, match="sling01"):
        p.main([str(JOGO), "x", "--arma", "sling01", "--municao", "bull01,bull02,bull03,bull04"])
