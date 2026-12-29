import re
import shutil
import struct
import subprocess
from pathlib import Path

import pericia_de_mask as m
import provar_mask as p
import pytest
from lojas_itens import Leitor
from test_gerar_arremesso import COPIA

MOD = Path(__file__).resolve().parent.parent / "mods/univo_eet"

TAB = "2DA V1.0\n****\n 1 2 3 4 5 6 7 8\nABILITY1 **** **** **** **** **** **** **** ****\nUVPMAS " + "AP_UVPMAS15 " * 6 + "AP_UVPMAS5 ****\n"


def test_a_soma_segue_o_livro_e_para_no_teto():
    v = {"uvpmas15": 15, "uvpmas5": 5}
    assert [m.soma(TAB, v, n) for n in (1, 3, 6, 7, 8)] == [15, 45, 90, 95, 95]


def test_deus_com_pericia_se_reconhece_pelo_nome_ou_pelo_kit():
    assert all(m.DEUSES.search(x) for x in ("OHMASK Sacerdote de Mask", "XX Demarca", "K1 Hurndar de Vergadain"))
    assert not m.DEUSES.search("TALOS Sacerdote de Talos")


def test_a_ficha_conta_os_pontos():
    assert p.pericia({"UVPMAS15": 6, "UVPMAS5": 1, "UVKPEMAS": 3}) == 95 and p.pericia({"UVKPEMAS": 3}) == 0


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_componente(tmp_path):
    """o 2130 com o WeiDU de verdade (28/12: a linha 1000 reprovou so na instalacao inteira, 6 minutos depois)"""
    t = tmp_path
    for d in ("override", "lang/pt_BR", "m/lib"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes())  # sem recurso nenhum: so o que esta no override
    struct.pack_into("<II", k, 8, 0, 0)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    l = Leitor(COPIA)
    for n, x in (("uvkpemas", "spl"), ("ohmask", "2da"), ("kitlist", "2da")):
        (t / f"override/{n}.{x}").write_bytes(l.ler(n, x))
    antes = l.ler("ohmask", "2da").decode("latin-1").split("\n")
    shutil.copy(MOD / "lib/pericia_de_mask.tph", t / "m/lib")
    fala = re.search(r"^@1591 = ~.*?~", "\n".join(f.read_text(encoding="utf-8") for f in MOD.rglob("*.tra")), re.M | re.S)[0]
    (t / "m/m.tra").write_text(fala + "\n", encoding="utf-8")
    (t / "m/m.tp2").write_text("BACKUP ~m/backup~\nAUTHOR ~u~\nAUTO_TRA ~m~\nLANGUAGE ~pt~ ~pt~ ~m/m.tra~\nBEGIN ~a~\nINCLUDE ~m/lib/pericia_de_mask.tph~\n", encoding="utf-8")
    (t / "WeiDU.log").touch()
    s = subprocess.run(["weidu", "m/m.tp2", "--game", ".", "--use-lang", "pt_BR", "--language", "0", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--force-install", "0"], cwd=t, capture_output=True, text=True, errors="replace", timeout=100)
    assert s.returncode == 0 and "SUCCESSFULLY INSTALLED" in s.stdout, s.stdout[-1500:]
    v = {f"uvpmas{n}": m.pontos((t / f"override/uvpmas{n}.spl").read_bytes()) for n in (15, 5)}
    assert v == {"uvpmas15": 15, "uvpmas5": 5}
    depois = (t / "override/ohmask.2da").read_text(encoding="latin-1")
    assert [m.soma(depois, v, n) for n in (1, 6, 7, 40)] == [15, 90, 95, 95]
    assert [x.split() for x in antes if x.strip()] == [x.split() for x in depois.split("\n") if x.strip() and "UVPMAS" not in x]
