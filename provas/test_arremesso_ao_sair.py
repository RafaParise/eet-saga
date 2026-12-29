"""O remendo do 2330 (arremesso_ao_sair.patch) pelo WeiDU: o teste da propria EET passa com ele, e o UVPERTO instalado tem os mesmos bytes que a partida provou. So le a EET."""
import shutil
import struct
import subprocess
import sys
from pathlib import Path

import pytest

EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)"
TPH = "mods/univo_eet/lib/arremesso_de_perto.tph"


@pytest.mark.skipif(not (EET / TPH).is_file(), reason="precisa da EET")
def test_remendo_instala_e_vence(tmp_path, monkeypatch):
    casa, prontos = tmp_path / "x", tmp_path / "x/ferramentas"
    lib = casa / "mods/univo_eet/lib"
    shutil.copytree(EET / "mods/univo_eet/lib", lib)
    prontos.mkdir()
    shutil.copy(EET / "ferramentas/arremesso_de_perto.py", prontos)
    if "vence sozinho" not in (casa / TPH).read_text(encoding="utf-8"):
        subprocess.run(["git", "apply", str(Path(__file__).with_name("arremesso_ao_sair.patch"))], cwd=casa, check=True, capture_output=True)
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    monkeypatch.syspath_prepend(str(EET / "ferramentas"))
    monkeypatch.syspath_prepend(str(prontos))  # o conferidor com o remendo ganha do da EET
    import test_arremesso_de_perto as t
    monkeypatch.setattr(t, "LIB", lib)
    jogo = tmp_path / "jogo"
    jogo.mkdir()
    t.test_instala_duas_vezes_e_so_mexe_no_que_deve(jogo)
    b = (jogo / "override/uvperto.spl").read_bytes()
    efeitos = [(struct.unpack_from("<H", b, o)[0], struct.unpack_from("<i", b, o + 4)[0], b[o + 0xC], struct.unpack_from("<I", b, o + 0xE)[0], b[o + 0x12], struct.unpack_from("<I", b, o + 0x2C)[0]) for o in (0x9A, 0xCA, 0xFA)]
    assert efeitos == [(321, 0, 1, 0, 100, 0), (1, -1, 0, 14, 100, 0), (328, 0, 0, 12, 100, 1)]
