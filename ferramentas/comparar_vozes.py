#!/usr/bin/env python3
"""comparar_vozes.py - quais vozes de jogador do Icewind Dale 2 sao a MESMA gravacao das que ja estao no jogo? (P10; so le)

Compara pelo SOM, nao pelo nome: poe tudo em 4 kHz mono e procura o deslocamento em que as duas ondas coincidem (correlacao >= 0,6 = mesma gravacao).
Uso: python3 ferramentas/comparar_vozes.py [--iwd2 PASTA] [--sons PASTA_DE_SONS] [--json ARQ]   (~1 min; sons ficam so na memoria)
"""
import argparse
import collections
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
HZ = 4000


def onda(arq):
    """o som em float, 4 kHz mono; o IWD2 guarda ACM dentro de um cabecalho WAVC de 28 bytes"""
    d = Path(arq).read_bytes()
    tipo = ["-f", "acm"] if d[:4] == b"WAVC" else []
    d = d[28:] if tipo else d
    r = subprocess.run(["ffmpeg", "-v", "quiet", "-threads", "1", *tipo, "-i", "pipe:0", "-ac", "1", "-ar", str(HZ), "-f", "s16le", "pipe:1"], input=d, capture_output=True)
    return np.frombuffer(r.stdout, "<i2").astype(np.float32)


def igual(a, b):
    """maior correlacao entre as duas ondas, em qualquer deslocamento (0 a 1)"""
    if len(a) < 200 or len(b) < 200:
        return 0.0
    n = 1 << int(np.ceil(np.log2(len(a) + len(b))))
    c = np.fft.irfft(np.fft.rfft(a - a.mean(), n) * np.conj(np.fft.rfft(b - b.mean(), n)), n)
    return float(np.abs(c).max() / (np.linalg.norm(a - a.mean()) * np.linalg.norm(b - b.mean()) + 1e-9))


def carregar(arqs):
    with ThreadPoolExecutor(max(2, (os.cpu_count() or 4) // 2)) as e:
        return dict(zip(arqs, e.map(onda, arqs)))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--iwd2", type=Path, default=RAIZ / "Icewind Dale 2")
    ap.add_argument("--sons", type=Path, default=RAIZ / "Icewind Dale Enhanced Edition/lang/en_US/sounds")
    ap.add_argument("--json", type=Path)
    a = ap.parse_args(argv)
    from vozes_jogador import conjuntos
    la = {f: n for n, s in conjuntos(a.sons).items() for f in s.values()}
    ca = {f: f.parent.name for f in sorted((a.iwd2 / "Sounds").rglob("*")) if f.suffix.lower() == ".wav"}
    A, B = carregar(list(la)), carregar(list(ca))
    mudos = [str(f) for f, w in {**A, **B}.items() if len(w) < 200]
    print(f"{len(A)} sons do IWD1, {len(B)} do IWD2; {len(mudos)} sem audio {mudos[:3]}")
    por = collections.defaultdict(list)  # por duracao, em decimos de segundo
    for f, w in A.items():
        por[len(w) // (HZ // 10)].append(f)

    def melhor(f):
        w = B[f]
        k = len(w) // (HZ // 10)
        c = [(igual(w, A[g]), g) for q in range(k - 3, k + 4) for g in por.get(q, [])]
        return f, max(c, default=(0.0, None), key=lambda x: x[0])
    with ThreadPoolExecutor(max(2, (os.cpu_count() or 4) // 2)) as e:
        r = list(e.map(melhor, ca))
    out = {}
    for n in sorted(set(ca.values())):
        meus = [(f, c, g) for f, (c, g) in r if ca[f] == n]
        q = collections.Counter(la[g] for _, c, g in meus if c >= 0.6)
        out[n] = {"sons": len(meus), "iguais": dict(q.most_common(2)), "pares": {f.stem: g.stem for f, c, g in meus if c >= 0.6}}
        print(f"{n:<20} {len(meus):>3} sons  {out[n]['iguais'] or 'voz nova'}")
    if a.json:
        a.json.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
