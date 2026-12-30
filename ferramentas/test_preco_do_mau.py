import re
import subprocess
from pathlib import Path

import pytest

MOD = Path(__file__).resolve().parents[1] / "mods/univo_eet"
CAB = "2DA V1.0\n1000\n  1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20\n"
JOGO = CAB + "1 1000 1000 200 150 140 130 120 120 110 100 100 100 100 100 95 90 85 80 75 70\n"
# numeros da tabela do componente 3070 do Tweaks Anthology, copiados a mao
CERTO = [65, 70, 75, 80, 85, 90, 95, 100, 100, 100, 100, 100, 100, 100, 95, 90, 85, 80, 75, 70]


def rodar(t, tabela):
    """instala o .tph num jogo de mentira, sem ler nenhuma copia"""
    for d in ("override", "lang/pt_BR", "m/lib"):
        (t / d).mkdir(parents=True)
    (t / "chitin.key").write_bytes(b"KEY V1  " + bytes(8) + (24).to_bytes(4, "little") * 2)
    (t / "lang/pt_BR/dialog.tlk").write_bytes(b"TLK V1  " + bytes(2) + (1).to_bytes(4, "little") + (44).to_bytes(4, "little") + bytes(26))
    (t / "lang/en_US").symlink_to("pt_BR")
    (t / "override/repmodst.2da").write_text(tabela)
    (t / "m/lib/p.tph").write_text((MOD / "lib/preco_do_mau.tph").read_text(encoding="utf-8"), encoding="utf-8")
    (t / "m/m.tp2").write_text("BACKUP ~m/backup~\nAUTHOR ~u~\nBEGIN ~a~\nINCLUDE ~m/lib/p.tph~\n")
    (t / "WeiDU.log").touch()
    r = subprocess.run(["weidu", "m/m.tp2", "--force-install", "0", "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                       cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60)
    linha = next((x for x in (t / "override/repmodst.2da").read_text().splitlines()[3:] if x.split()[:1] == ["1"]), "")
    return r, list(map(int, linha.split()[1:]))


def test_mau_tem_o_desconto_do_mod_e_o_heroi_o_do_jogo(tmp_path):
    r, precos = rodar(tmp_path, JOGO)
    assert r.returncode == 0 and not re.search("ERROR|WARNING", r.stdout), r.stdout[-1500:]
    assert precos == CERTO


def test_desconto_maior_de_outro_mod_fica(tmp_path):
    assert rodar(tmp_path, CAB + "1 " + "60 " * 20 + "\n")[1] == [60] * 20


@pytest.mark.parametrize("ruim", [CAB + "9 " + "1 " * 20 + "\n", "2DA V1.0\n1000\n 1 2\n1 5 5\n"])
def test_tabela_estranha_para_a_instalacao(tmp_path, ruim):
    assert rodar(tmp_path, ruim)[0].returncode != 0


def test_componente_no_tp2_e_na_ordem():
    tp2 = (MOD / "univo_eet.tp2").read_text(encoding="utf-8")
    assert re.search(r"BEGIN @1648 DESIGNATED 2550 .*?INCLUDE ~univo_eet/lib/preco_do_mau\.tph~", tp2, re.S)
    assert "@1648 = ~" in (MOD / "tra/pt_br/setup.tra").read_text(encoding="utf-8")
    assert " 2540 2550 " in (MOD.parents[1] / "ferramentas/instalar_na_prova.sh").read_text(encoding="utf-8")
