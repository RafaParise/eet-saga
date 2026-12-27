#!/usr/bin/env python3
"""conferir_colchetes.py - falas que aparecem em branco porque o texto inteiro está entre colchetes (P19; pc-linux, 26/12/2026)

O jogo esconde na tela da conversa tudo o que está entre colchetes. Visto em partida: a fala 286676 do Hedron tem duas direções de ator, "[Indicação de direção]" e
"[Acabei de perceber...]", e a caixa não mostra nenhuma (~/.cache/p23/e2/partida/chegada.png). Por isso "[Resolved.]" no dseer não é defeito. Defeito é a fala que só tem colchete.
Uso: python3 conferir_colchetes.py JOGO [--lingua pt_BR] [--todas]      ~10 s, só lê
Saída 0 = nenhuma fala em branco; 1 = há (as marcas do próprio jogo, como [no text], não contam)
"""
import argparse
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
COLCHETE = re.compile(r"\[[^\]\n]*\]")
DO_JOGO = ("[no text]", "[null node]", "[debug]")


def em_branco(texto):
    """a caixa de conversa ficaria vazia?"""
    t = texto.strip()
    return bool(t) and not COLCHETE.sub("", t).strip() and not t.lower().startswith(DO_JOGO)


def textos(tlk):
    """função que lê um texto do dialog.tlk pelo número"""
    d = tlk.read_bytes()
    n, base = struct.unpack_from("<II", d, 10)

    def txt(i):
        if not 0 <= i < n:
            return ""
        a, t = struct.unpack_from("<II", d, 18 + 26 * i + 18)
        return d[base + a:base + a + t].decode("utf-8", "replace")
    return txt


def falas(jogo):
    """{número do texto: {conversas}} das falas e das respostas em uso"""
    from lojas_itens import Leitor
    x, out = Leitor(jogo), {}
    for n in x.nomes("dlg"):
        b = x.ler(n, "dlg")
        if not b or b[:3] != b"DLG":
            continue
        ns, os_, nt, ot = struct.unpack_from("<IIII", b, 8)
        for s in [struct.unpack_from("<i", b, os_ + 16 * i)[0] for i in range(ns)] + [s for f, s in (struct.unpack_from("<Ii", b, ot + 32 * i) for i in range(nt)) if f & 1]:
            out.setdefault(s, set()).add(n)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--lingua", default="pt_BR")
    ap.add_argument("--todas", action="store_true", help="lista também as que têm colchete e mostram o resto")
    o = ap.parse_args(argv)
    txt, uso = textos(o.jogo / "lang" / o.lingua / "dialog.tlk"), falas(o.jogo)
    com = [s for s in sorted(uso) if COLCHETE.search(txt(s))]
    ruins = [s for s in com if em_branco(txt(s))]
    for s in com if o.todas else ruins:
        print("EM BRANCO" if s in ruins else "ok       ", s, ",".join(sorted(uso[s])[:3]), repr(txt(s)[:160]))
    print(f"{len(uso)} falas em uso, {len(com)} com colchete, {len(ruins)} em branco")
    return int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main())
