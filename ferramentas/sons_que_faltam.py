#!/usr/bin/env python3
"""sons_que_faltam.py - P138: som que um feitico ou poder toca (efeito 174), nao existe no jogo e existe num dos jogos originais do Rafael.

Copia o som para o override e nada mais. Idempotente.
Uso: python3 ferramentas/sons_que_faltam.py JOGO [--aplicar | --desfazer] [--jogos PASTA_COM_OS_ORIGINAIS]     saida 1 = ainda falta algum (so na conferencia)
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kits_saga import ORIGINAIS, PROJETO  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

WAV, SPL = 4, 0x3EE


def tocados(l):
    """{som: {feiticos}} dos efeitos 174"""
    out = {}
    for n in {n for n, t in l.jogo.recursos if t == SPL} | {x[:-4] for x in l.over if x.endswith(".spl")}:
        p = l.over.get(f"{n}.spl")
        b = (p.read_bytes() if p else l.jogo.conteudo(n, SPL)) or b""
        if len(b) < 0x72 or b[:4] != b"SPL ":
            continue
        for q in range(struct.unpack_from("<I", b, 0x6A)[0], len(b) - 47, 48):
            som = b[q + 0x14:q + 0x1C].split(b"\0")[0].decode("latin1").lower()
            if struct.unpack_from("<H", b, q)[0] == 174 and som not in ("", "none", "null"):
                out.setdefault(som, set()).add(n)
    return out


def tem(l, som):
    return f"{som}.wav" in l.over or (som, WAV) in l.jogo.recursos


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--aplicar", action="store_true")
    g.add_argument("--desfazer", action="store_true")
    ap.add_argument("--jogos", type=Path, default=PROJETO)
    a = ap.parse_args(argv)
    l, falta = Leitor(a.jogo), 0
    originais = {j: Leitor(a.jogos / ORIGINAIS[j]) for j in ("BG1", "BG2", "IWD1")}
    for som, quem in sorted(tocados(l).items()):
        no_override = l.over.get(f"{som}.wav")
        if a.desfazer:  # so o que e byte a byte o de um original e nao mora no proprio jogo
            if no_override and (som, WAV) not in l.jogo.recursos and any(no_override.read_bytes() == o.jogo.conteudo(som, WAV) for o in originais.values() if (som, WAV) in o.jogo.recursos):
                no_override.unlink()
                print(f"{som}: tirado")
            continue
        if tem(l, som):
            continue
        de = next((j for j, o in originais.items() if (som, WAV) in o.jogo.recursos), None)
        if not de:
            print(f"{som} ({', '.join(sorted(quem))}): em nenhum original, fica como esta")
            continue
        if a.aplicar:
            (a.jogo / "override" / f"{som.upper()}.WAV").write_bytes(originais[de].jogo.conteudo(som, WAV))
        falta += not a.aplicar
        print(f"{som} ({', '.join(sorted(quem))}): {'copiado do' if a.aplicar else 'falta, existe no'} {de}")
    return int(bool(falta))


if __name__ == "__main__":
    sys.exit(main())
