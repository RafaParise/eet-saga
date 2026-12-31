"""racas_numeros.tph (componente 2460, P191) no WeiDU de verdade, num jogo em miniatura com os arquivos de uma copia, que so e lida."""
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import classes_do_livro as cl

EET = Path(__file__).resolve().parents[1]
JOGO = next((p for p in (Path.home() / "Jogos" / n for n in ("_prova-bio", "_prova-leva18", "_prova-leva17")) if (p / "override").is_dir()), None)
ENCANTOS = ("uvje05", "uvma02", "uvog01", "uvse02")
ANOES = ("sr_dwgld", "sr_duerg")


def efeitos(b):
    o, = struct.unpack_from("<I", b, 0x6A)
    return [b[i:i + 48] for i in range(o, len(b), 48)]


def sem_teste(b):
    """a magia como era antes do conserto, venha a copia ja consertada ou nao"""
    b, o = bytearray(b), struct.unpack_from("<I", b, 0x6A)[0]
    ef = efeitos(b)
    bom = [e for e in ef if not (e[:2] == b"\x44\1" and e[8] in (15, 19))]
    struct.pack_into("<H", b, struct.unpack_from("<I", b, 0x64)[0] + 0x1E, len(bom))
    return bytes(b[:o]) + b"".join(bom)


@pytest.mark.skipif(not JOGO or not (JOGO / "weidu").exists(), reason="sem copia de prova")
def test_instala_repete_e_tira(tmp_path):
    l = cl.Leitor(JOGO)
    for x in ("override", "pr", "lang/pt_BR", "lang/en_US"):
        (tmp_path / x).mkdir(parents=True)
    for x in ("chitin.key", "data"):
        (tmp_path / x).symlink_to(JOGO / x)
    for x in ("dialog.tlk", "lang/pt_BR/dialog.tlk", "engine.lua", "weidu.conf"):
        if (JOGO / x).exists():
            shutil.copy(JOGO / x, tmp_path / x)
    shutil.copy(JOGO / "lang/pt_BR/dialog.tlk", tmp_path / "lang/en_US/dialog.tlk")
    antes = {n: sem_teste(l.ler(n, "spl")) for n in ENCANTOS}
    for n in ANOES:
        b = bytearray(l.ler(n, "spl"))
        o = next(o for o in range(struct.unpack_from("<I", b, 0x6A)[0], len(b), 48) if struct.unpack_from("<H", b, o)[0] == 219)
        struct.pack_into("<i", b, o + 44, 4)
        antes[n] = bytes(b)
    antes["uvcontro"] = l.ler("spwi506", "spl")  # ja testa: nao pode mudar
    for n, b in antes.items():
        (tmp_path / f"override/{n}.spl").write_bytes(b)
    tph = (EET / "mods/univo_eet/lib/racas_numeros.tph").read_text(encoding="utf-8")
    (tmp_path / "pr/pr.tp2").write_text(f"BACKUP ~pr/backup~\nAUTHOR ~univo~\nBEGIN ~um~\n{tph}\nBEGIN ~dois~\n{tph}", encoding="utf-8")

    def weidu(modo, n, certo):
        r = subprocess.run([str(JOGO / "weidu"), "pr/pr.tp2", "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--language", "0", modo, n],
                           cwd=tmp_path, capture_output=True, text=True, errors="replace", timeout=120, stdin=subprocess.DEVNULL)
        assert certo in r.stdout, r.stdout[-1500:]
        return {p.stem.lower(): p.read_bytes() for p in (tmp_path / "override").iterdir()}
    um = weidu("--force-install", "0", "SUCCESSFULLY INSTALLED")
    dois = weidu("--force-install", "1", "SUCCESSFULLY INSTALLED")
    weidu("--force-uninstall", "1", "SUCCESSFULLY REMOVED")
    fim = weidu("--force-uninstall", "0", "SUCCESSFULLY REMOVED")
    assert dois == um and fim == antes and um["uvcontro"] == antes["uvcontro"]
    for n in ANOES:
        a, b = antes[n], um[n]
        assert len(a) == len(b) and [(a[i], b[i]) for i in range(len(a)) if a[i] != b[i]] == [(4, 2)], n
    certo = cl.montar(l).spl
    for n in ENCANTOS:  # byte a byte o que o gerador escreve: o "classes_do_livro.py conferir" nao separa a copia consertada da montada do zero
        assert cl.so_efeitos(um[n]) == cl.so_efeitos(certo[n][0]), n
