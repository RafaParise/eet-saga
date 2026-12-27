#!/usr/bin/env python3
"""so_acrescenta.py - o que ja existia continua la, na mesma ordem? (so le os jogos; 27/12/2026)

Serve de prova para os motivos de docs/escopo-motivos.json: componente que so acrescenta nao muda o que as outras provas viram.
  .lua .menu   palavra por palavra    .ids .2da   linha por linha    .spl .itm   cabecalho (fora a contagem de efeitos), habilidades e efeitos    .key   biff e recursos
  .bam   quadro por quadro, cada um na mesma posicao (o jogo os chama pelo numero), e a mesma paleta
Uso: python3 so_acrescenta.py ANTES DEPOIS arquivo [arquivo ...]     (nome no override, ou chitin.key; "uvf*.bam" = todos os do override de DEPOIS)
  O que nao esta no override de uma das duas e lido do .bif dela.
Saida 0 = todos so acrescentam; 1 = algum mudou ou perdeu algo; 2 = falta o arquivo ou o tipo nao e conhecido.
"""
import fnmatch
import hashlib
import re
import struct
import sys
import zlib
from pathlib import Path

from origem_override import TIPOS, Jogo


def partes(nome, b):
    """lista de pedacos, na ordem do arquivo; None = tipo que nao sei partir"""
    fim = nome.lower().rsplit(".", 1)[-1]
    if fim in ("lua", "menu"):
        return re.findall(r"\w+|\S", b.decode("utf-8", "surrogateescape"))
    if fim in ("ids", "2da"):
        return [x.split() for x in b.decode("latin-1").splitlines() if x.strip()]
    if fim in ("spl", "itm"):
        oh, nh, oe = struct.unpack_from("<IHI", b, 0x64)
        passo = 40 if fim == "spl" else 56
        if oe < oh + nh * passo or (len(b) - oe) % 48:
            return None
        cab = bytearray(b[:oh])
        cab[0x70:0x72] = bytes(2)  # quantos efeitos globais
        habs = []
        for i in range(nh):
            h = bytearray(b[oh + i * passo:oh + (i + 1) * passo])
            h[0x1E:0x22] = bytes(4)  # quantos efeitos e onde comecam
            habs.append(bytes(h))
        return [bytes(cab), nh, *habs, *(b[i:i + 48] for i in range(oe, len(b), 48))]
    if fim == "bam":
        b = zlib.decompress(b[12:]) if b[:4] == b"BAMC" else b
        if b[:8] != b"BAM V1  ":
            return None
        nf, nc, rle = struct.unpack_from("<HBB", b, 8)
        of, op, ol = struct.unpack_from("<3I", b, 12)
        q = [struct.unpack_from("<HHhhI", b, of + 12 * i) for i in range(nf)]
        marcos = sorted({x[4] & 0x7FFFFFFF for x in q} | {of, op, ol, len(b)})
        fins = dict(zip(marcos, marcos[1:]))
        fig = [(*x[:4], x[4] >> 31, hashlib.md5(b[x[4] & 0x7FFFFFFF:fins.get(x[4] & 0x7FFFFFFF, len(b))]).digest()) for x in q]
        out = [(rle, b[op:op + 1024])]
        for c in range(nc):
            n, p = struct.unpack_from("<HH", b, of + 12 * nf + 4 * c)
            ks = struct.unpack_from(f"<{n}H", b, ol + 2 * p)
            out += [(c, i, fig[k] if k < nf else None) for i, k in enumerate(ks)]
        return out
    if fim == "key":
        nb, nr, ob, onr = struct.unpack_from("<IIII", b, 8)
        bif = []
        for i in range(nb):
            tam, o, n, _ = struct.unpack_from("<IIHH", b, ob + i * 12)
            bif.append((tam, b[o:o + n].rstrip(b"\0").lower()))
        return bif + [b[onr + i * 14:onr + i * 14 + 14] for i in range(nr)]
    return None


def sobra(antes, depois):
    """primeiro pedaco antigo que nao aparece mais, na ordem; None = so acrescentou"""
    it = iter(depois)
    return next((x for x in antes if not any(x == y for y in it)), None)


class Pasta:
    def __init__(self, raiz):
        self.raiz, self.bif = raiz, None
        self.soltos, self.over = ({p.name.lower(): p for p in d.iterdir()} if d.is_dir() else {} for d in (raiz, raiz / "override"))

    def ler(self, nome):
        """bytes do arquivo: override, raiz do jogo ou .bif; None = nao tem"""
        nome = nome.lower()
        p = self.over.get(nome) or self.soltos.get(nome)
        if p:
            return p.read_bytes()
        base, _, fim = nome.rpartition(".")
        if fim not in TIPOS or "chitin.key" not in self.soltos:
            return None
        self.bif = self.bif or Jogo(self.raiz)
        return self.bif.conteudo(base, TIPOS[fim])


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    antes, depois, pior = Pasta(Path(argv[0])), Pasta(Path(argv[1])), 0
    certos = 0
    for nome, calado in [(n, "*" in x) for x in argv[2:] for n in (sorted(fnmatch.filter(depois.over, x.lower())) or [x] if "*" in x else [x])]:
        x, y = (partes(nome, b) if b else None for b in (antes.ler(nome), depois.ler(nome)))
        if x is None or y is None:
            print(f"FALTA {nome}: nao existe numa das duas, ou tipo que nao sei comparar")
            pior = max(pior, 2)
            continue
        s = sobra(x, y)
        if s is None and calado:
            certos += 1
            continue
        print(f"{'ok   ' if s is None else 'MUDA '}{nome}: {len(x)} pedacos, agora {len(y)}" + ("" if s is None else f"; sumiu ou mudou: {str(s)[:120]}"))
        pior = max(pior, 0 if s is None else 1)
    if certos:
        print(f"ok   mais {certos} arquivo(s) pedidos com *: so acrescentam")
    return pior


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
