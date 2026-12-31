"""test_moradores_do_vale.py - componente 2210 com o WeiDU de verdade, em pasta temporaria: so o byte da classe muda, e rodar de novo nao muda nada"""
import shutil
import struct
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import moradores_do_vale as m  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
from test_gerar_arremesso import COPIA  # noqa: E402


def brinquedo(t, tphs, cres=(), outros=()):
    """um jogo vazio em t, com os arquivos dados na override e um mod de um componente por INCLUDE"""
    for d in ("override", "lang/pt_BR", "m/lib"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes())
    struct.pack_into("<II", k, 8, 0, 0)  # sem recurso nenhum: so a override
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    for n, b in (*cres, *outros):
        (t / "override" / n).write_bytes(b)
    for x in tphs:
        shutil.copy(x, t / "m/lib")
    corpo = "".join(f"INCLUDE ~m/lib/{x.name}~\n" for x in tphs if x.suffix == ".tph")
    (t / "m/m.tp2").write_text("BACKUP ~m/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + corpo + "BEGIN ~b~\n" + corpo)
    (t / "WeiDU.log").touch()


def instalar(t, *quais, prazo=100):
    """[{arquivo: bytes}] da override depois de cada componente"""
    out = []
    for c in quais:
        r = subprocess.run(["weidu", "m/m.tp2", "--force-install", str(c), "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=prazo)
        assert r.returncode == 0 and "ERROR" not in r.stdout and "WARNING" not in r.stdout, r.stdout[-1500:]
        out.append({p.name.lower(): p.read_bytes() for p in (t / "override").iterdir()})
    return out


def test_so_a_classe_muda(tmp_path):
    l = Leitor(COPIA)
    nomes = m.lista()
    assert len(nomes) == len(set(nomes)) == 108 and not set(nomes) & m.HOMONIMO
    antes = {f"{n}.cre": l.ler(n, "cre") for n in (*nomes, "quinn", "drizzt")}
    assert all(antes.values())
    brinquedo(tmp_path, [m.TPH], antes.items())
    um, dois = instalar(tmp_path, 0, 1)
    assert um == dois
    for n, b in antes.items():
        muda = [i for i in range(len(b)) if b[i] != um[n][i]]
        assert len(b) == len(um[n]) and (muda in ([0x273], []) and um[n][0x273] == 155 if n[:-4] in nomes else not muda), (n, muda)
