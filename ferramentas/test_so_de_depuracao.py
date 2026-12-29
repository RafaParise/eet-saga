"""2350 com WeiDU de verdade num jogo de mentira: a conversa de teste nao da mais godbow nem princess, o resto dela fica igual e instalar de novo da no mesmo."""
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

from lojas_itens import Leitor
from so_de_depuracao import DA, FORA, conferir
from test_gerar_arremesso import COPIA

LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib"


def acoes(d):
    o, n = struct.unpack_from("<II", d, 0x28)
    return [d[a:a + c] for a, c in (struct.unpack_from("<II", d, o + 8 * i) for i in range(n))]


class Falso:
    """um jogo de tres arquivos"""
    def __init__(self, **a):
        self.a = a

    def nomes(self, ext):
        return [n for n, (e, _) in self.a.items() if e == ext]

    def ler(self, nome, ext):
        e, d = self.a.get(nome, ("", b""))
        return d if e == ext else b""


def test_conferidor_acusa_os_dois_casos():
    d = b'GiveItemCreate("GODBOW",Player1,0,0,0) GiveItemCreate("novo",Player1,0,0,0) GiveItemCreate("boot01",Player1,0,0,0)'
    ruins, so = conferir(Falso(bddebug=("dlg", d), loja=("sto", b"\0BOOT01\0\0"), bau=("are", b"\0princess")))
    assert ruins == ["dlg:bddebug godbow", "are:bau princess"] and so == ["novo"]
    assert conferir(Falso(bddebug=("dlg", b"NoAction()"))) == ([], [])


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_tira_e_duas_vezes_da_no_mesmo(tmp_path):
    t, l = tmp_path, Leitor(COPIA)
    for d in ("override", "lang/pt_BR", "univo_eet/lib", "data"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    guarda = COPIA / "univo_eet/backup/2350/bddebug.dlg"
    antes = guarda.read_bytes() if guarda.exists() else l.ler("bddebug", "dlg")
    alvo = t / "override/bddebug.dlg"
    alvo.write_bytes(antes)
    shutil.copy(LIB / "so_de_depuracao.tph", t / "univo_eet/lib")
    inc = "INCLUDE ~univo_eet/lib/so_de_depuracao.tph~\n"
    (t / "m.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    voltas = []
    for c in ("0", "1"):
        r = subprocess.run(["weidu", "m.tp2", "--force-install", c, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
        assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-2500:]
        voltas.append(alvo.read_bytes())
    assert voltas[0] == voltas[1] and len(voltas[0]) == len(antes)
    a, z = acoes(antes), acoes(voltas[0])
    mexidas = [i for i, x in enumerate(a) if {y.decode().lower() for y in DA.findall(x)} & FORA]
    assert len(mexidas) == 2
    for i, (x, y) in enumerate(zip(a, z)):
        assert y == (b"NoAction()" if i in mexidas else x)
    assert b"godbow" not in voltas[0].lower() and b"princess" not in voltas[0].lower()
