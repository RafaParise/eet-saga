#!/usr/bin/env python3
"""acentos_dobrados.py COPIA [--aplicar] - "cÃ©us" volta a "céus", nos textos do jogo (.tlk) e nos .tra em portugues dos mods da copia.

O banterpack ficou no disco com os acentos convertidos duas vezes desde a instalacao de 24/12; so o .tlk tinha sido consertado, e cada volta do mod trazia o defeito (28/12: 746 falas, e o 1450 parou no Jan).
So troca o que volta EXATO (cp1252 -> UTF-8 sem erro): "NÃÃÃO" de grito fica como esta. Rodar de novo nao muda nada. Saida 1 sem --aplicar se houver o que trocar. So numa _prova-*.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import consertar_tlk_eet as C  # noqa: E402

SINAL = re.compile("Ã[\x80-\uffff]|Â[\xa0-\xbf]|â€")


def volta(t):
    """o texto certo, ou o mesmo"""
    if not SINAL.search(t):
        return t
    try:
        return t.encode("cp1252").decode("utf-8")
    except UnicodeError:
        return t


def main(argv):
    c, aplicar, total = Path(argv[0]).resolve(), "--aplicar" in argv, 0
    if not c.name.startswith("_prova-"):
        print("so numa copia _prova-*"); return 2
    for nome in ("dialog.tlk", "dialogf.tlk"):
        p = c / "lang/pt_BR" / nome
        lingua, e = C.ler(p)
        n = 0
        for i, (h, b) in enumerate(e):
            try:
                s = b.decode("utf-8")
            except UnicodeError:
                continue
            v = volta(s)
            if v != s:
                e[i] = (h, v.encode("utf-8")); n += 1
        total += n
        print(nome, n, "falas")
        if n and aplicar:
            C.gravar(p, lingua, e)
    for q in [*c.glob("*/[Pp][Tt]_[Bb][Rr]/*.[Tt][Rr][Aa]"), *c.glob("*/*/[Pp][Tt]_[Bb][Rr]/*.[Tt][Rr][Aa]")]:
        try:
            s = q.read_bytes().decode("utf-8")
        except UnicodeError:
            continue
        v = "".join(volta(x) for x in s.splitlines(True))
        if v != s:
            total += 1; print(q.relative_to(c), "acentos dobrados")
            if aplicar:
                q.write_bytes(v.encode("utf-8"))
    return 1 if total and not aplicar else 0


if __name__ == "__main__":
    if len(sys.argv) < 2 or "-h" in sys.argv:
        print(__doc__); sys.exit(2)
    sys.exit(main(sys.argv[1:]))
