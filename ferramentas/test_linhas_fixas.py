"""O defeito de 30/12/2026: uma linha do splprot sai do meio, e "nivel > n" vira "nivel <= n" para todo companheiro."""
import shutil
import struct
import subprocess
from pathlib import Path

import linhas_fixas as lf
import pytest

WEIDU = next((x for c in ("_prova-poderes", "_prova-final-r") if (x := Path.home() / "Jogos" / c / "weidu").exists()), None)
CABECA = "2DA V1.0\n0xffff\n STAT VALUE RELATION\n"
FIXO = "// gerado\nAPPEND ~splprot.2da~ ~3_UV_A 34 -1 3~\nAPPEND ~splprot.2da~ ~4_UV_B 34 -1 0~\n"


def tabela(n):
    return CABECA + "".join(f"{i}_X 1 {i} 1\n" for i in range(n))


def test_acusa_a_linha_fora_do_numero():
    assert lf.fora_do_lugar(tabela(3) + "3_UV_A 34 -1 3\n") == []
    assert lf.fora_do_lugar(tabela(2) + "3_UV_A 34 -1 3\n4_UV_B 34 -1 0\n") == [(2, "3_UV_A"), (3, "4_UV_B")]


def test_acusa_a_tabela_inchada():
    vaga = "".join(f"{i}_UV_VAGA 0 0 0\n" for i in range(3, 6))
    assert lf.inchada(tabela(256)) == [] and lf.inchada(tabela(3) + "3_UV_VAGA 0 0 0\n") == []
    assert len(lf.inchada(tabela(257))) == 1 and "3 vagas" in lf.inchada(tabela(3) + vaga)[0]


def test_reserva_entra_uma_vez_e_antes_da_primeira():
    t = lf.com_reserva(FIXO)
    assert t.index(lf.MARCA) < t.index("3_UV_A") and lf.com_reserva(t) == t
    assert lf.com_reserva("COPY ~a~ ~override~\n") == "COPY ~a~ ~override~\n"


@pytest.mark.skipif(not WEIDU, reason="sem o WeiDU")
@pytest.mark.parametrize("linhas,certo", [(2, True), (3, True), (4, False)])
def test_no_weidu_de_verdade(tmp_path, linhas, certo):
    jogo = tmp_path / "jogo"
    (jogo / "override").mkdir(parents=True)
    (jogo / "m").mkdir()
    shutil.copy2(WEIDU, jogo / "weidu")
    (jogo / "chitin.key").write_bytes(b"KEY V1  " + struct.pack("<4I", 0, 0, 24, 24))  # jogo vazio
    (jogo / "dialog.tlk").write_bytes(b"TLK V1  " + struct.pack("<HII", 0, 0, 18))
    (jogo / "override/splprot.2da").write_text(tabela(linhas))
    (jogo / "m/x.tph").write_text(lf.com_reserva(FIXO))
    (jogo / "m/m.tp2").write_text("BACKUP ~m/backup~\nAUTHOR ~x~\nBEGIN ~x~\nINCLUDE ~m/x.tph~\n")
    r = subprocess.run(["./weidu", "m/m.tp2", "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--force-install", "0"],
                       cwd=jogo, capture_output=True, text=True, errors="replace", stdin=subprocess.DEVNULL, timeout=60)
    t = (jogo / "override/splprot.2da").read_text()
    assert ("UV_A" in t) == certo, r.stdout[-1500:]
    if certo:
        assert lf.fora_do_lugar(t) == [] and t.split("3_UV_A")[0].count("_UV_VAGA") == 3 - linhas
