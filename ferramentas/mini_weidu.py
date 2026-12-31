"""mini_weidu.py - instala UM .tph do univo_eet com o WeiDU de verdade numa pasta com so os recursos pedidos: segundos, em vez dos minutos da instalacao inteira (29/12/2026)."""
import shutil
import struct
import subprocess
from pathlib import Path

from lojas_itens import Leitor
from test_gerar_arremesso import COPIA

MOD = Path(__file__).resolve().parent.parent / "mods/univo_eet"


def instalar(t, tph, recursos=(), tipos=(), falas="", prontos=None):
    """t = pasta vazia; recursos = [(nome, tipo)]; tipos = extensoes levadas inteiras (ids, para mexer em roteiro); prontos = {arquivo: bytes} por cima. Devolve o Leitor da copia de origem"""
    for d in ("override", "lang/pt_BR", "m/lib"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes())  # sem recurso nenhum: so o que esta no override
    struct.pack_into("<II", k, 8, 0, 0)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    l = Leitor(COPIA)
    for n, x in (*recursos, *((n, x) for x in tipos for n in l.nomes(x))):
        (t / f"override/{n}.{x}").write_bytes(l.ler(n, x))
    for f, b in (prontos or {}).items():
        (t / "override" / f).write_bytes(b)
    shutil.copy(MOD / "lib" / tph, t / "m/lib")
    (t / "m/m.tra").write_text(falas + "\n", encoding="utf-8")
    (t / "m/m.tp2").write_text(f"BACKUP ~m/backup~\nAUTHOR ~u~\nAUTO_TRA ~m~\nLANGUAGE ~pt~ ~pt~ ~m/m.tra~\nBEGIN ~a~\nINCLUDE ~m/lib/{tph}~\n", encoding="utf-8")
    (t / "WeiDU.log").touch()
    s = subprocess.run(["weidu", "m/m.tp2", "--game", ".", "--use-lang", "pt_BR", "--language", "0", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--force-install", "0"], cwd=t, capture_output=True, text=True, errors="replace", timeout=100)
    assert s.returncode == 0 and "SUCCESSFULLY INSTALLED" in s.stdout and "PARSE ERROR" not in s.stdout, s.stdout[-1500:]
    return l
