#!/usr/bin/env python3
"""texto_do_jogo.py - roteiros (.bcs) e conversas (.dlg) em texto, uma linha por resposta, para buscar com rg em vez de abrir arquivo por arquivo (so le o jogo; 27/12/2026)

  roteiro   nome.bcs b12 IF Global(GLOBALx,1) !Dead(fulano,0) THEN SetGlobal(2 0 0 0 0"GLOBALx" "") EscapeArea(...)
  conversa  nome.dlg f3 IF condicao DIZ fala        e, embaixo, nome.dlg f3 r1 IF condicao RESP resposta FAZ acoes VAI conversa fN | FIM DIARIO entrada
No roteiro o escopo vem COLADO no nome da variavel ("GLOBALx"), na conversa vem depois ("x","GLOBAL"): buscar so pelo nome, e SEMPRE sem diferenciar maiusculas (rg -i).
Uso: python3 ferramentas/texto_do_jogo.py JOGO PASTA                    escreve PASTA/bcs.txt e PASTA/dlg.txt (~25 s, ~310 MB; nao por no /tmp)
     python3 ferramentas/texto_do_jogo.py JOGO --ver celvan.dlg ...     so estes recursos, na tela (1 s)
"""
import argparse
import os
import re
import struct
import sys
from multiprocessing import get_context
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor, res  # noqa: E402
from missoes_exclusivas import RE_AC, RE_RS  # noqa: E402

RE_G = re.compile(r'TR\r?\n(\d+) (-?\d+) (\d+) (-?\d+) (-?\d+) "([^"]*)" "([^"]*)" OB(.*?)OB\r?\nTR', re.S)
RE_OBJ = re.compile(r'([-\d ]*)\[?[-\d. ]*\]?\s*"([^"]*)"')


def nomes_ids(t):
    """{numero: nome} de um .ids; o primeiro nome vale"""
    o = {}
    for x in t.splitlines():
        p = x.split(None, 1)
        if len(p) == 2 and re.fullmatch(r"0x[0-9a-fA-F]+|\d+", p[0]):
            o.setdefault(int(p[0], 0), p[1].split("(")[0].strip())
    return o


def objeto(t):
    """o nome da criatura, ou #numeros quando e' um objeto sem nome (#21 = Player1)"""
    m = RE_OBJ.search(t.strip())
    if not m or m[2]:
        return m[2] if m else ""
    ns = [x for x in m[1].split() if x != "0"]
    return "#" + ".".join(ns) if ns else ""


def linha(t):
    return re.sub(r"\s+", " ", t).strip()


def linhas_bcs(nome, t, acoes, gatilhos):
    for i, b in enumerate(re.split(r"(?:^|\n)CR\r?\n", t)):
        if not RE_RS.search(b):
            continue
        antes, depois = RE_RS.split(b, 1)
        gs = [("!" if int(m[3]) & 1 else "") + gatilhos.get(int(m[1]), m[1]) + "(" + ",".join(x for x in (objeto(m[8]), m[6], m[7], m[2], m[4] if m[4] != "0" else "") if x) + ")"
              for m in RE_G.finditer(antes)]
        for r in re.split(r"(?<=\n)RE\r?\n", depois)[1:]:
            ac = []
            for m in RE_AC.finditer(r):
                ps = re.split(r'(?<=["\n])OB', m[2])  # so o OB que fecha objeto: "GLOBAL" tambem tem OB
                ac.append(acoes.get(int(m[1]), m[1]) + "(" + ",".join([o for o in map(objeto, ps[:-1]) if o] + [linha(ps[-1])]) + ")")
            if ac:
                yield f"{nome}.bcs b{i} IF {' '.join(gs)} THEN {' '.join(ac)}"


def linhas_dlg(nome, d, txt):
    if d[:8] != b"DLG V1.0":
        return
    ne, oe, nr, orr, oce, nce, ocr, ncr, oa, na = struct.unpack_from("<10I", d, 8)

    def textos(o, n):
        return [linha(d[p:p + q].decode("latin-1")) for p, q in (struct.unpack_from("<II", d, o + 8 * i) for i in range(n))]
    ce, cr, ac = textos(oce, nce), textos(ocr, ncr), textos(oa, na)
    for i in range(ne):
        t, r, q, c = struct.unpack_from("<iIIi", d, oe + 16 * i)
        yield f"{nome}.dlg f{i} IF {ce[c] if 0 <= c < nce else ''} DIZ {linha(txt(t))}"
        for j in range(r, min(r + q, nr)):
            f, tr, di, g, a, dd, s = struct.unpack_from("<Iiiii8sI", d, orr + 32 * j)
            yield (f"{nome}.dlg f{i} r{j - r + 1} IF {cr[g] if f & 2 and 0 <= g < ncr else ''} RESP {linha(txt(tr)) if f & 1 else ''} FAZ {ac[a] if f & 4 and 0 <= a < na else ''} "
                   f"VAI {'FIM' if f & 8 else res(dd).lower() + ' f' + str(s)}{' DIARIO ' + linha(txt(di)) if f & 16 else ''}")


class Texto:
    def __init__(self, l):
        self.l, self.acoes, self.gatilhos = l, *(nomes_ids(l.ler(n, "ids").decode("latin-1")) for n in ("action", "trigger"))

    def de(self, nome, ext):
        d = self.l.ler(nome, ext)
        return list(linhas_dlg(nome, d, self.l.txt) if ext == "dlg" else linhas_bcs(nome, d.decode("latin-1"), self.acoes, self.gatilhos))


def _um(x):
    return "\n".join(_T.de(*x))


def main(argv=None):
    global _T
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("pasta", type=Path, nargs="?")
    ap.add_argument("--ver", nargs="+", metavar="NOME.EXT")
    o = ap.parse_args(argv)
    if bool(o.pasta) == bool(o.ver):
        ap.error("dar a PASTA de saida ou --ver, um dos dois")
    _T = Texto(Leitor(o.jogo))
    if o.ver:
        achou = [_T.de(*x.lower().rsplit(".", 1)) for x in o.ver]
        print("\n".join(y for x in achou for y in x))
        return 0 if all(achou) else 1
    os.nice(15)
    o.pasta.mkdir(parents=True, exist_ok=True)
    with get_context("fork").Pool(3) as p:  # o _T vai por heranca; o padrao do Python 3.14 em diante nao herda
        for ext in ("bcs", "dlg"):
            with open(o.pasta / f"{ext}.txt", "w", encoding="utf-8") as f:
                for t in p.imap(_um, [(n, ext) for n in _T.l.nomes(ext)], 64):
                    f.write(t + "\n" if t else "")
    return 0


if __name__ == "__main__":
    sys.exit(main())
