#!/usr/bin/env python3
"""fichas_magias_iwd2.py - P93: a ficha original de cada magia do IWD2 (efeitos por nivel e descricao) ao lado da convertida pelo iwd2_eet. So le.

Uso: python3 ferramentas/fichas_magias_iwd2.py JOGO SAIDA.txt [--iwd2 PASTA] [--so spwi909,sppr729]
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import magias_iwd2 as m2  # noqa: E402
from eet_ptbr import ler_tlk  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
from origem_override import TIPOS  # noqa: E402


def efeito(d, p):
    op, al, _pw, a, b, ti, re, du, p1, p2, res, mx, mn, sv, sb = struct.unpack_from("<HBBiiBBiBB8siiii", d, p)
    nome = res.split(b"\0")[0].decode("latin1")
    txt = f"op{op} alvo{al} p1={a} p2={b & 0xffff}" + (f"+{b >> 16}h" if b >> 16 else "") + f" t{ti} dur={du}"
    return txt + (f" res{re}" if re else "") + (f" {p2}-{p1}%" if (p1, p2) != (100, 0) else "") + (f" [{nome}]" if nome else "") \
        + (f" {mx}d{mn}" if mx or mn else "") + (f" save={sv:#x}/{sb}" if sv or sb else "")


def ficha(d):
    """linhas: cabecalho e, por forma, so os efeitos que mudaram da forma anterior"""
    if d[:3] != b"SPL":
        return [f"nao e magia: {d[:8]!r}"]
    ho, hn, eo, _, gn = struct.unpack_from("<IHIHH", d, 0x64)
    out = [f"marcas={struct.unpack_from('<I', d, 0x18)[0]:#x} tipo={d[0x1c]} escola={d[0x25]} nivel={d[0x34]} icone={d[0x3a:0x42].split(bytes(1))[0].decode('latin1')} formas={hn}"]
    out += ["  geral: " + efeito(d, eo + 48 * i) for i in range(gn)]
    antes = None
    for h in range(hn):
        b = ho + 40 * h
        n, f = struct.unpack_from("<HH", d, b + 0x1e)
        es = [efeito(d, eo + 48 * (f + i)) for i in range(n)]
        topo = f"  nv{struct.unpack_from('<H', d, b + 0x10)[0]} alvo={d[b + 0xc]}/{d[b + 0xd]} alcance={struct.unpack_from('<H', d, b + 0xe)[0]} veloc={struct.unpack_from('<H', d, b + 0x12)[0]} proj={struct.unpack_from('<H', d, b + 0x26)[0]}"
        if antes is None or len(antes) != len(es):
            out += [topo] + ["     " + x for x in es]
        else:
            muda = [f"#{i} {x}" for i, (x, y) in enumerate(zip(es, antes)) if x != y]
            if h in (1, hn - 1) and muda:
                out += [topo + " muda:"] + ["     " + x for x in muda]
        antes = es
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("saida", type=Path)
    ap.add_argument("--iwd2", type=Path, default=m2.PROJETO / "Icewind Dale 2")
    ap.add_argument("--so")
    a = ap.parse_args(argv)
    j, tlk, l = m2.JogoIwd2(a.iwd2), ler_tlk(a.iwd2 / "dialog.tlk"), Leitor(a.jogo)
    over = {p.name.lower(): p for d in a.iwd2.iterdir() if d.name.lower() == "override" for p in d.iterdir()}
    nomes = a.so.split(",") if a.so else sorted(m2.CRIAR) + sorted(m2.EQUIVALE)
    out = []
    for n in nomes:
        d = over[n + ".spl"].read_bytes() if n + ".spl" in over else j.conteudo(n, TIPOS["spl"])
        if not d:
            out.append(f"==== {n}: nao achei")
            continue
        s = lambda o: (tlk[i].strip() if 0 <= (i := struct.unpack_from("<i", d, o)[0]) < len(tlk) else "")  # noqa: E731
        out += [f"==== {n} {s(8)}", s(0x50), "-- IWD2 " + "\n".join(ficha(d))]
        c = l.ler("iw" + n[2:], "spl")
        if c:
            out.append("-- iwd2_eet " + "\n".join(ficha(c)))
    a.saida.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(len(nomes), "magias em", a.saida)


if __name__ == "__main__":
    main()
