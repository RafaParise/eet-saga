import shutil
import struct
import subprocess
from pathlib import Path

import grafia_override as g
import pytest

FINAL = Path.home() / "Jogos/_prova-final-pclx"


def jogo(tmp, arquivos, key=((b"bdrobe05", 0x3ED), (b"SW1H01", 0x3ED), (b"Misto", 0x3F1))):
    (tmp / "override").mkdir(parents=True)
    (tmp / "chitin.key").write_bytes(b"KEY V1  " + struct.pack("<IIII", 0, len(key), 24, 24) + b"".join(struct.pack("<8sHI", n, t, 0) for n, t in key))
    for a in arquivos:
        (tmp / "override" / a).write_bytes(a.encode())
    return tmp


def nomes(j):
    return sorted(x.name for x in (j / "override").iterdir())


ANTES = ["BDROBE05.ITM", "MISTO.CRE", "bdrobe05.bam", "novo.ITM", "sw1h01.itm", "BGEE.LUA", "ui.menu", "x.ids.installed", "CERTO.itm"]
DEPOIS = ["bdrobe05.itm", "Misto.cre", "BDROBE05.bam", "NOVO.itm", "SW1H01.itm", "BGEE.LUA", "ui.menu", "x.ids.installed", "CERTO.itm"]


def test_simula_aplica_repete_e_desfaz(tmp_path):
    j = jogo(tmp_path / "j", ANTES)
    assert g.main([str(j)]) == 1 and nomes(j) == sorted(ANTES)
    assert g.main([str(j), "--aplicar"]) == 0 and nomes(j) == sorted(DEPOIS)
    assert all((j / "override" / d).read_bytes() == a.encode() for a, d in zip(ANTES, DEPOIS))
    assert g.main([str(j), "--aplicar"]) == 0 and g.main([str(j)]) == 0
    assert g.main([str(j), "--desfazer"]) == 0 and nomes(j) == sorted(ANTES)


def test_mod_posto_depois_tambem_volta(tmp_path):
    j = jogo(tmp_path / "j", ["um.itm"])
    g.main([str(j), "--aplicar"])
    (j / "override/dois.itm").write_bytes(b"2")
    assert g.main([str(j), "--aplicar"]) == 0 and nomes(j) == ["DOIS.itm", "UM.itm"]
    g.main([str(j), "--desfazer"])
    assert nomes(j) == ["dois.itm", "um.itm"]


def test_colisao_nao_perde_arquivo(tmp_path):
    j = jogo(tmp_path / "j", ["um.itm", "UM.itm", "dois.ITM", "Dois.itm"])
    assert g.main([str(j), "--aplicar"]) == 2 and nomes(j) == sorted(["um.itm", "UM.itm", "dois.ITM", "Dois.itm"])


def test_partida_aberta_nao_mexe(tmp_path, monkeypatch):
    j = jogo(tmp_path / "j", ["um.itm"])
    monkeypatch.setattr(g, "aberto", lambda _: True)
    assert g.main([str(j), "--aplicar"]) == 2 and nomes(j) == ["um.itm"]


def test_nao_e_jogo(tmp_path):
    assert g.main([str(tmp_path)]) == 2 and g.main([]) == 2


@pytest.mark.skipif(not (FINAL / "weidu").is_file(), reason="sem o jogo")
def test_weidu_acha_o_arquivo_renomeado(tmp_path):
    m = tmp_path
    for x in ("override", "uvm", "lang/pt_BR", "lang/en_US"):
        (m / x).mkdir(parents=True)
    for x in ("chitin.key", "data"):
        (m / x).symlink_to(FINAL / x)
    for x in ("dialog.tlk", "lang/pt_BR/dialog.tlk", "engine.lua", "weidu.conf"):
        if (FINAL / x).exists():
            shutil.copy(FINAL / x, m / x)
    shutil.copy(FINAL / "dialog.tlk", m / "lang/en_US/dialog.tlk")
    (m / "override/uvmai.ITM").write_bytes(bytes(200))
    (m / "uvm/uvm.tp2").write_text("BACKUP ~uvm/backup~\nAUTHOR ~univo~\nBEGIN ~a~\nCOPY_EXISTING ~uvmai.itm~ ~override~ WRITE_BYTE 0x20 7\nBEGIN ~b~\nCOPY_EXISTING ~uvmai.itm~ ~override~ WRITE_BYTE 0x21 9\n")

    def weidu(modo, c):
        r = subprocess.run([str(FINAL / "weidu"), "uvm/uvm.tp2", "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--language", "0", modo, c], cwd=m, capture_output=True, text=True, errors="replace", timeout=60, stdin=subprocess.DEVNULL)
        assert "SUCCESSFULLY" in r.stdout, r.stdout[-800:]
        (um,) = [x for x in (m / "override").iterdir() if x.name.lower() == "uvmai.itm"]  # um so: sem copia dobrada
        return um.name, um.read_bytes()[0x20:0x22]
    assert weidu("--force-install", "0")[1] == b"\7\0"
    assert g.main([str(m), "--aplicar"]) == 0
    assert weidu("--force-install", "1") == ("UVMAI.itm", b"\7\t")
    assert weidu("--force-uninstall", "1")[1] == b"\7\0" and weidu("--force-uninstall", "0")[1] == b"\0\0"
