#!/usr/bin/env python3
"""provar_nome_bolsa.py [JOGO] - P197: instala o nome_bolsa.tph com o WeiDU num jogo em miniatura com todas as bolsas do JOGO, que so e lido.
Confere: nenhuma bolsa fica com o nome vazio ou de paragrafo; so os 4 bytes do nome mudam, e so nas que estavam ruins; reinstalar nao muda; desinstalar devolve. Saida 0 = certo."""
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import listar_bolsas as lb


def textos(tlk):
    d = tlk.read_bytes()
    n, o = struct.unpack_from("<II", d, 10)

    def ler(i):
        if not 0 <= i < n:
            return ""
        onde, tam = struct.unpack_from("<II", d, 18 + 26 * i + 18)
        return d[o + onde:o + onde + tam].decode("utf-8", "replace")
    return ler


def main():
    jogo = Path(sys.argv[1] if len(sys.argv) > 1 else Path.home() / "Jogos/_prova-final-pclx").resolve()
    k, solto, nome = lb.K(jogo), {p.name.upper(): p for p in (jogo / "override").iterdir()}, textos(jogo / "lang/pt_BR/dialog.tlk")

    def le(n, tipo, ext):
        p = solto.get(f"{n}.{ext}")
        return p.read_bytes() if p else k.ler(n, tipo)
    itens = {n: le(n, lb.ITM, "ITM") for n, x in lb.bolsas(jogo).items() if x}
    antes = {n: le(n, lb.STO, "STO") for n in itens}

    def titulo(b):
        return nome(struct.unpack_from("<i", b, 0x0C)[0])
    ruins = {n for n, b in antes.items() if not 0 < len(titulo(b).encode()) <= 60}
    with tempfile.TemporaryDirectory(prefix="nome-bolsa-", dir=Path.home() / ".cache") as tmp:
        m = Path(tmp)
        for x in ("override", "nb", "lang/pt_BR", "lang/en_US"):
            (m / x).mkdir(parents=True)
        for x in ("chitin.key", "data"):
            (m / x).symlink_to(jogo / x)
        for x in ("dialog.tlk", "lang/pt_BR/dialog.tlk", "engine.lua", "weidu.conf"):
            if (jogo / x).exists():
                shutil.copy(jogo / x, m / x)
        shutil.copy(jogo / "dialog.tlk", m / "lang/en_US/dialog.tlk")  # sem o ingles o WeiDU nao aceita o pt_BR
        for n in itens:
            (m / f"override/{n.lower()}.itm").write_bytes(itens[n])
            (m / f"override/{n.lower()}.sto").write_bytes(antes[n])
        (m / "nb/nb.tp2").write_text("BACKUP ~nb/backup~\nAUTHOR ~univo~\nBEGIN ~nb~\n" + Path(__file__).with_name("nome_bolsa.tph").read_text(encoding="utf-8"), encoding="utf-8")

        def weidu(modo, certo):
            r = subprocess.run([str(jogo / "weidu"), "nb/nb.tp2", "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--language", "0", modo, "0"],
                               cwd=m, capture_output=True, text=True, errors="replace", timeout=60, stdin=subprocess.DEVNULL)
            if certo not in r.stdout:
                sys.exit("weidu: " + r.stdout[-1500:])
            return {p.stem.upper(): p.read_bytes() for p in (m / "override").iterdir() if p.suffix.lower() == ".sto" and p.stem.upper() in antes}
        um, dois, fim = weidu("--force-install", "SUCCESSFULLY INSTALLED"), weidu("--force-install", "SUCCESSFULLY INSTALLED"), weidu("--force-uninstall", "SUCCESSFULLY REMOVED")
    mudou = {n for n in antes if um[n] != antes[n]}
    provas = {
        f"nenhuma das {len(antes)} bolsas com nome vazio ou de paragrafo (eram {len(ruins)})": len(ruins) > 0 and all(0 < len(titulo(b).encode()) <= 60 for b in um.values()),
        "so as que estavam ruins mudam": mudou == ruins,
        "so os 4 bytes do nome mudam": all(um[n][:0x0C] + um[n][0x10:] == antes[n][:0x0C] + antes[n][0x10:] for n in antes),
        "reinstalar nao muda": dois == um,
        "desinstalar devolve": fim == antes}
    print(*(f"{'certo' if v else 'ERRADO'}: {n}" for n, v in provas.items()), *sorted({titulo(um[n]) for n in ruins}), sep="\n")
    return int(not all(provas.values()))


if __name__ == "__main__":
    sys.exit(main())
