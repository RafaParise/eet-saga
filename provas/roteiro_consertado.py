#!/usr/bin/env python3
"""roteiro_consertado.py - instala um .tph num jogo minimo de rascunho e devolve os roteiros que sairam; o jogo so e lido (P35; pc-linux, 26/12/2026)
Uso: python3 roteiro_consertado.py JOGO TPH ROTEIRO...      escreve o texto de cada um; saida 0 = instalou sem aviso"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def consertar(jogo, tph, nomes, vezes=1, dialogos=(), juntos=(), outros=(), avisos=False):
    """{roteiro: (bytes do .bcs, texto)} e {dialogo: (bytes do .dlg, "")}; vezes=2 instala de novo por cima, que tem de dar no mesmo; juntos = outros arquivos do override que o .tph confere (nome inteiro); outros = idem, e voltam no resultado; avisos = aceita aviso (o .tph cita roteiros que nao vieram para o rascunho)"""
    jogo, tph = Path(jogo), Path(tph)
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        for d in ("override", "lang/en_US", "out"):
            (t / d).mkdir(parents=True)
        shutil.copy(jogo / "chitin.key", t)
        shutil.copy(jogo / "lang/en_US/dialog.tlk", t / "lang/en_US")
        (t / "data").symlink_to((jogo / "data").resolve())
        quer = {f"{n}.bcs".lower() for n in nomes} | {f"{n}.dlg".lower() for n in dialogos} | {x.lower() for x in (*juntos, *outros)}
        for p in (jogo / "override").iterdir():
            if p.suffix.lower() == ".ids" or p.name.lower() in quer:
                shutil.copy(p, t / "override" / p.name.lower())

        def weidu(*a):
            return subprocess.run(["weidu", "--game", ".", "--use-lang", "en_US", "--no-exit-pause", "--noautoupdate", "--skip-at-view", *a], cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=100).stdout
        for i in range(vezes):
            m = t / f"m{i}"
            m.mkdir()
            shutil.copy(tph, m / "x.tph")
            (m / f"m{i}.tp2").write_text(f"BACKUP ~m{i}/backup~\nAUTHOR ~univo~\nBEGIN ~m{i}~\nINCLUDE ~m{i}/x.tph~\n")
            r = weidu(f"m{i}/m{i}.tp2", "--force-install", "0")
            if "SUCCESSFULLY INSTALLED" not in r and not (avisos and "INSTALLED WITH WARNINGS" in r) or "WARNINGS" in r and not avisos:
                raise RuntimeError("\n".join(x for x in r.splitlines() if "WARN" in x or "ERROR" in x)[:1200] + "\n...\n" + r[-600:])
        dlgs = {n: ((t / "override" / f"{n}.dlg").read_bytes(), "") for n in dialogos} | {n: ((t / "override" / n).read_bytes(), "") for n in outros}
        weidu("--out", "out", *[f"{n}.bcs" for n in nomes])
        bcs = {n: t / "override" / f"{n}.bcs" for n in nomes}  # o que mora no pacote do jogo e o .tph nao tocou volta com bytes vazios
        return {n: (bcs[n].read_bytes() if bcs[n].exists() else b"", next(p for p in (t / "out").iterdir() if p.name.lower() == f"{n}.baf").read_text()) for n in nomes} | dlgs


if __name__ == "__main__":
    for n, (_b, texto) in consertar(sys.argv[1], sys.argv[2], [x.lower() for x in sys.argv[3:]]).items():
        print(f"// {n}", texto, sep="\n")
