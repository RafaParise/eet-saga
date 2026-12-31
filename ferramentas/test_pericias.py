import os
import re
import shutil
import struct
import subprocess
from pathlib import Path
from unittest import mock

import convidados
import crash_eet
import pericias
import pericias_censo
import pytest
from eet_ptbr import ler_tlk
from lojas_itens import Leitor

COPIA, MOD = Path.home() / "Jogos/_prova-pccand", Path(__file__).resolve().parent.parent / "mods/univo_eet"
SEIS = {"00hadya", "00rogba1", "00rogba2", "00rogbas", "bpainord", "tanadv06"}  # so Silencio, e se escondem por roteiro


def test_a_biblioteca_e_do_mesmo_executavel_e_compila(tmp_path):
    assert convidados.build_id(pericias.FONTE.read_text(encoding="utf-8")) == convidados.build_id()
    assert pericias.compilar(tmp_path / "x.so").is_file()


def test_os_ganchos_batem_com_o_executavel():
    """cada inicio trocado e o do executavel de verdade; sem isto a biblioteca se cala e ninguem percebe"""
    exe = (Path(__file__).resolve().parent.parent / "Baldur's Gate II Enhanced Edition/BaldursGateII")
    if not exe.is_file():
        pytest.skip("sem o jogo original")
    c, b = pericias.FONTE.read_text(encoding="utf-8"), exe.read_bytes()
    onde = {n: int(x, 16) for n, x in re.findall(r"#define (ESCONDE|CONFERE|ESCURO|GOLPE) (0x[0-9a-f]+)", c)}
    linhas = re.findall(r"\{(ESCONDE|CONFERE|ESCURO|GOLPE), (\d+), \{([^}]*)\}", c)
    assert len(linhas) == len(onde) == 4
    for nome, n, bs in linhas:
        quer = bytes(int(x, 16) for x in bs.split(","))
        assert len(quer) == int(n) >= 13 and b[onde[nome]:onde[nome] + int(n)] == quer, nome

    hide = b[onde["ESCONDE"]:onde["ESCONDE"] + 0x210]  # P319: o kit lido em 0x79c e 0x79e, sem a marca 0x4000, contra o 33 do Dancarino, uma vez so
    assert hide.count(bytes.fromhex("0fb7839c070000 0fb7939e070000 c1e010 09d0 80e4bf 83f821")) == 1


def test_lancador_so_liga_com_o_2150(tmp_path):
    (tmp_path / "override").mkdir()
    (tmp_path / "BaldursGateII").write_bytes(b"\x7fELF" + b"GNU\0" + convidados.build_id())
    with mock.patch.dict(os.environ, {"LD_PRELOAD": ""}):
        assert "pericias.so" not in crash_eet.com_convidados(tmp_path)["LD_PRELOAD"]
        (tmp_path / "override" / pericias.MARCA).touch()
        assert "pericias.so" in crash_eet.com_convidados(tmp_path)["LD_PRELOAD"]


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_componente_instala_e_a_conferencia_sai_0(tmp_path):
    for d in ("override", "lang/en_US", "lang/pt_BR", "univo_eet/lib"):
        (tmp_path / d).mkdir(parents=True)
    (tmp_path / "univo_eet/pericias").mkdir()
    (tmp_path / "univo_eet/pericias/uvhistor.txt").write_text("sw1h51\nkey09\n", encoding="ascii")
    (tmp_path / "data").symlink_to((COPIA / "data").resolve())
    shutil.copy(COPIA / "chitin.key", tmp_path)
    for i in ("en_US", "pt_BR"):
        shutil.copy(COPIA / f"lang/{i}/dialog.tlk", tmp_path / "lang" / i)
    assert len(pericias.faltas(Leitor(tmp_path))) == 8 + len(pericias.TEXTOS)
    l = Leitor(COPIA)
    origem = {n: l.ler(n, "cre") for n in SEIS}
    assert {n for n, so, si, *_ in pericias_censo.levantar(l)[2] if (so == 0) != (si == 0)} == SEIS
    for n, d in origem.items():
        (tmp_path / f"override/{n}.cre").write_bytes(d)
    shutil.copy(MOD / "lib/pericias.tph", tmp_path / "univo_eet/lib")
    shutil.copy(MOD / "tra/pt_br/setup.tra", tmp_path / "univo_eet")
    (tmp_path / "univo_eet/univo_eet.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~univo~\nLANGUAGE ~pt~ ~pt_br~ ~univo_eet/setup.tra~\nBEGIN ~x~\nINCLUDE ~univo_eet/lib/pericias.tph~\n", encoding="utf-8")
    (tmp_path / "WeiDU.log").touch()
    r = subprocess.run(["weidu", "univo_eet/univo_eet.tp2", "--game", ".", "--use-lang", "pt_BR", "--language", "0", "--no-exit-pause", "--noautoupdate", "--skip-at-view", "--force-install", "0"],
                       cwd=tmp_path, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=100).stdout
    assert "SUCCESSFULLY INSTALLED" in r and "WARN" not in r, [x for x in r.splitlines() if re.search("WARN|ERROR|FAIL", x)] or r[-800:]
    assert pericias.faltas(Leitor(tmp_path)) == []
    for n in SEIS:
        assert (tmp_path / f"override/{n}.cre").read_bytes()[0x45] == origem[n][0x68] // 2 > 0, n
    b, tlk = (tmp_path / "override/uvsurpr3.spl").read_bytes(), ler_tlk(tmp_path / "lang/pt_BR/dialog.tlk")
    for n in (103060, 232341, 234084, 45867, 224234):  # a linha entra uma vez, antes da ancora, e o resto fica igual
        antes, depois = l.txt(n).split("\n"), Leitor(tmp_path).txt(n).split("\n")
        novas = [x for x in depois if x not in antes]
        assert len(novas) == 1 and [x for x in depois if x != novas[0]] == antes and depois[-1] != novas[0], (n, novas)
    fala = next(v for c, v, *_ in pericias.efeitos(b) if c == 139)
    assert tlk[fala] == "Surpreendido"
    assert tlk[next(v for c, v, *_ in pericias.efeitos((tmp_path / "override/uvpunga.spl").read_bytes()) if c == 139)] == "Percebeu o furto"
    assert (tmp_path / "override/uvhistor.txt").read_text(encoding="ascii").split() == ["sw1h51", "key09"]
    assert all(b[o + 2] == 2 for o in range(struct.unpack_from("<I", b, 0x6A)[0], len(b), 0x30))  # tudo na vitima


def test_grupo_de_quem_se_esconde():
    assert [pericias_censo.grupo(*x) for x in ((0, 0), (5, 0), (0, 5), (5, 5))] == ["nenhuma", "so esconder", "so silencio", "as duas"]
    assert pericias_censo.usa(b"RS\nAC\n18OB\n0", 18) and not pericias_censo.usa(b"RS\nAC\n180OB\n0", 18)
