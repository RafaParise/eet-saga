"""sem_flecha.tph com o WeiDU de verdade num jogo de mentira, e o sem_flecha.py que o confere (01/01/2027)"""
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import sem_flecha as s
from test_provar_sem_flecha import ficha

TPH = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/sem_flecha.tph"


def cre(itens, ataques):
    b = bytearray(ficha(itens))
    b[:8], b[0x53] = b"CRE V1.0", ataques
    return bytes(b)


def test_parada():
    flecha, espada = ("AROW01", 20), ("SW1H01", 0)
    assert s.parada(cre([flecha, espada], 0))
    assert not s.parada(cre([flecha, espada], 1)) and not s.parada(cre([espada], 0))  # sem municao, 0 ataques pode ser de proposito (quem so lanca magia)


def test_chamados():
    d = bytearray(0x72 + 96)
    struct.pack_into("<I", d, 0x6A, 0x72)
    struct.pack_into("<H", d, 0x72, 67)
    d[0x72 + 20:0x72 + 28] = b"KOBOLDSU"
    struct.pack_into("<H", d, 0x72 + 48, 12)
    d[0x72 + 68:0x72 + 72] = b"NADA"
    assert s.chamados(bytes(d)) == {"koboldsu"}


class Jogo:
    """um .spl que chama o hobgoblin e a tabela monsum; o goblin sem municao e o orc que ninguem chama ficam fora"""
    def __init__(self, _):
        flecha = [("AROW01", 20)]
        d = bytearray(0x72 + 48)
        struct.pack_into("<I", d, 0x6A, 0x72)
        struct.pack_into("<H", d, 0x72, 67)
        d[0x72 + 20:0x72 + 28] = b"HOBGOBSU"
        self.a = {("x", "spl"): bytes(d), ("monsum01", "2da"): b"2DA V1.0\n0\n A\n1 KOB#NOVO\n2 GOBSU\n",
                  ("hobgobsu", "cre"): cre(flecha, 0), ("kob#novo", "cre"): cre(flecha, 0), ("gobsu", "cre"): cre([], 0), ("orc", "cre"): cre(flecha, 0)}

    def nomes(self, e):
        return [n for n, x in self.a if x == e]

    def ler(self, n, e):
        return self.a.get((n, e))


def test_montar_e_conferir(tmp_path, monkeypatch):
    monkeypatch.setattr(s, "Leitor", Jogo)
    assert s.main("montar", "J", str(tmp_path / "p")) == 0 and s.main("J") == 1 and s.main() == 2
    assert "BEGIN ~hobgobsu~ ~kob#novo~ END" in (tmp_path / "p/lista.tph").read_text()
    monkeypatch.setattr(Jogo, "nomes", lambda *_: [])
    assert s.main("montar", "J", str(tmp_path / "q")) == 2 and not (tmp_path / "q").exists() and s.main("J") == 2


@pytest.mark.parametrize("lista", ("~hobgobsu~ ~koboldsu~ ~sumiu~", ""))
@pytest.mark.skipif(not shutil.which("weidu"), reason="precisa do weidu")
def test_instala_so_na_lista_e_duas_vezes_da_no_mesmo(tmp_path, lista):
    t = tmp_path
    for d in ("override", "lang/en_US", "univo_eet/lib", "univo_eet/sem_flecha"):
        (t / d).mkdir(parents=True)
    (t / "chitin.key").write_bytes(b"KEY V1  " + struct.pack("<IIII", 0, 0, 24, 24))
    (t / "lang/en_US/dialog.tlk").write_bytes(b"TLK V1  \0\0" + struct.pack("<II", 1, 44) + bytes(26))
    shutil.copy(TPH, t / "univo_eet/lib")
    (t / "univo_eet/sem_flecha/lista.tph").write_text(f"ACTION_DEFINE_ARRAY uv_sem_flecha BEGIN {lista} END\n")
    itens = [("AROW01", 20), ("SW1H01", 0)]
    antes = {"hobgobsu": cre(itens, 0), "koboldsu": cre(itens, 0), "outro": cre(itens, 0)}
    for n, b in antes.items():
        (t / f"override/{n}.cre").write_bytes(b)
    inc = "INCLUDE ~univo_eet/lib/sem_flecha.tph~\n"
    (t / "m.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    for k in ("0", "1"):
        r = subprocess.run(["weidu", "m.tp2", "--force-install", k, "--game", ".", "--use-lang", "en_US", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60)
        assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-2000:]
        agora = {p.stem.lower(): p.read_bytes() for p in (t / "override").glob("*.[cC][rR][eE]")}
        for n in ("hobgobsu", "koboldsu"):
            assert agora[n][0x53] == int(bool(lista)) and agora[n][:0x53] + agora[n][0x54:] == antes[n][:0x53] + antes[n][0x54:]
        assert agora["outro"] == antes["outro"]
