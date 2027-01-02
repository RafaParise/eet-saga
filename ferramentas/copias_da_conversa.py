#!/usr/bin/env python3
"""copias_da_conversa.py - P82: o companheiro que entra numa conversa repete as respostas do dono dela; se o conserto so mudou a do dono, com ele no grupo vale a velha. So le o jogo (02/01/2027)

Segue a cadeia inteira (o companheiro que entra depois do companheiro) e compara condicao, acao e destino das respostas de mesmo texto.
Uso: python3 copias_da_conversa.py JOGO [--todas]     saida 0 = iguais; 1 = ha diferente; 2 = nada lido
Sem --todas, so as falas que o 2960 sincroniza (a lista esta no copias_da_conversa.tph). Com --todas, a saga: candidatos, porque o mod pode mudar de proposito.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import respostas_gemeas as g  # noqa: E402

TPH = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/copias_da_conversa.tph"
NOSSA = re.compile(r'("globaluva_[a-z]_)[^"]*')  # a marca de alinhamento do 2200 leva o nome da conversa


def donos():
    return [(d, int(e)) for d, e in re.findall(r"^  ~(\w+)~,\s*(\d+) => 1", TPH.read_text(encoding="utf-8"), re.M)]


def liso(r):
    a, c = (NOSSA.sub(r"\1", re.sub(r"\s+", "", re.sub(r"//[^\n]*", "", r[k])).lower()) for k in ("acao", "cond"))
    return c, a, None if r["fim"] else (r["dlg"], r["fala"])


def cadeia(c, dono, fala):
    """as falas de companheiro a que se chega a partir da fala do dono, sem passar por resposta com texto nem voltar a ele"""
    fila, visto = [(dono, fala)], set()
    while fila:
        d, e = fila.pop(0)
        for r in c[d][e][2]:
            q = (r["dlg"], r["fala"])
            if r["texto"] is None and not r["fim"] and q[0] != dono and q not in visto and q[1] < len(c.get(q[0], [])):
                visto.add(q)
                fila.append(q)
                yield q


def velhas(c, lista=None):
    """[(dono, fala, companheiro, fala dele, texto, o que difere)]"""
    out = []
    for d, e in lista or [(d, e) for d in sorted(c) for e in range(len(c[d]))]:
        if e >= len(c.get(d, [])):
            continue
        do_dono = [r for r in c[d][e][2] if r["texto"] is not None]
        for q, k in cadeia(c, d, e) if do_dono else ():
            for r in c[q][k][2]:
                iguais = [liso(x) for x in do_dono if x["texto"] == r["texto"]]
                if r["texto"] is not None and iguais and liso(r) not in iguais:
                    out.append((d, e, q, k, r["texto"], "+".join(n for n, a, b in zip(("condicao", "acao", "destino"), iguais[0], liso(r)) if a != b)))
    return out


def main(arg):
    from lojas_itens import Leitor
    l = Leitor(Path(arg[0]))
    c = {n.lower(): v for n in l.nomes("dlg") if (v := g.conversa(l.ler(n, "dlg")))}
    z = velhas(c, None if "--todas" in arg else donos())
    print(f"{len(c)} conversas lidas; {len(z)} respostas de companheiro diferentes da do dono")
    for d, e, q, k, t, o in z:
        print(f"  {d} {e}, resposta {t}: {q} {k} difere em {o}")
    return 2 if not c else int(bool(z))


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1].startswith("-"):
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1:]))
