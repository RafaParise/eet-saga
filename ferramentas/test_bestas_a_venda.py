"""2310 com WeiDU de verdade num jogo de mentira: cada loja ganha as bestas, uma de cada, identificadas; o resto da loja nao muda e instalar de novo da no mesmo."""
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

from lojas_itens import Leitor, ler_sto
from test_gerar_arremesso import COPIA

LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib"
VENDA = {"kusmith": {"ulxbw3b", "uhxbw3b"}, "ldd_nym": {"ulxbw5a", "uhxbw5a"}, "53heggr": {"ulxbw5a", "uhxbw5a"}}


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_poe_a_venda_e_duas_vezes_da_no_mesmo(tmp_path):
    t, l = tmp_path, Leitor(COPIA)
    for d in ("override", "lang/pt_BR", "univo_eet/lib", "data"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    antes = {s: l.ler(s, "sto") for s in VENDA}
    for s, d in antes.items():
        (t / f"override/{s}.sto").write_bytes(d)
    for n in set().union(*VENDA.values()):
        (t / f"override/{n}.itm").write_bytes(l.ler(n, "itm"))
    shutil.copy(LIB / "bestas_a_venda.tph", t / "univo_eet/lib")
    inc = "INCLUDE ~univo_eet/lib/bestas_a_venda.tph~\n"
    (t / "m.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    voltas = []
    for k in ("0", "1"):
        r = subprocess.run(["weidu", "m.tp2", "--force-install", k, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
        assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-2500:]
        voltas.append({s: next(p for p in (t / "override").iterdir() if p.name.lower() == f"{s}.sto").read_bytes() for s in VENDA})
    assert voltas[0] == voltas[1]
    for s, quer in VENDA.items():
        a, z = (list(ler_sto(x)[2]) for x in (antes[s], voltas[0][s]))
        assert [x for x in z if x[0] not in quer] == [x for x in a if x[0] not in quer]
        assert sorted(x[0] for x in z if x[0] in quer) == sorted(quer)
        o, n = struct.unpack_from("<II", voltas[0][s], 0x34)
        for i in range(n):
            nome, _, _, _, _, marcas, estoque, sem_fim = struct.unpack_from("<8s4H3I", voltas[0][s], o + 28 * i)
            if nome.split(b"\0")[0].decode().lower() in quer:
                assert (marcas & 1, estoque, sem_fim) == (1, 1, 0)
