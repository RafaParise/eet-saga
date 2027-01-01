#!/usr/bin/env python3
"""retratos_sem_m.py - quais retratos de conversa saem esticados porque o desenho e pequeno (P373, 01/01/2027)

A tela de conversa desenha o retrato pequeno da ficha (0x34). Se o nome acaba em S, o getDialogPortrait() do ui.menu troca por um .BMP identico com M no fim, quando ha.
O nome sozinho nao prova nada (MARCUS e REGIS acabam em S por serem nomes): aqui vale a altura em pontos do arquivo que a tela desenha, contra a do quadro.
Quadro medido em 1280x720: 90x141. Desenho mais baixo que isso = esticado em qualquer tela. Numa tela maior o quadro cresce junto: --quadro 211 para 1920x1080.
Conta as fichas (.cre) com conversa (0x2CC), do override e dos BIFs, cada nome uma vez (vale a do override). So le; ~5 s.
Uso: python3 retratos_sem_m.py JOGO [--quadro PONTOS] [--lista]     --lista = a tabela de todas as alturas
Saida 0 = nenhum esticado; 1 = ha, e diz quais; 2 = nao leu.
Limites: conta ficha que EXISTE no jogo, usada ou nao numa area; nao ve retrato trocado em partida nem ficha guardada em save.
"""
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

BMP, CRE, DLG = 1, 0x3F1, 0x3F3
VAZIO = ("", "NONE")


def texto(b):
    return b.split(b"\0")[0].decode("latin-1").strip()


def chave(jogo):
    """([bif], {(NOME, tipo): lugar}) do chitin.key"""
    b = (jogo / "chitin.key").read_bytes()
    nb, nr, ob, orr = struct.unpack_from("<4I", b, 8)
    bifs = []
    for i in range(nb):
        _, o, n, _ = struct.unpack_from("<IIHH", b, ob + 12 * i)
        bifs.append(b[o:o + n].rstrip(b"\0").decode("latin-1").replace("\\", "/"))
    return bifs, {(texto(n).upper(), t): lugar for n, t, lugar in struct.iter_unpack("<8sHI", b[orr:orr + 14 * nr])}


def achar(jogo, caminho):
    p = jogo
    for parte in caminho.split("/"):
        p = p / parte if (p / parte).exists() else next(x for x in p.iterdir() if x.name.lower() == parte.lower())
    return p


def ficha(b):
    """(retrato pequeno, conversa) de uma CRE V1.0, ou None"""
    return (texto(b[0x34:0x3C]), texto(b[0x2CC:0x2D4])) if b[:8] == b"CRE V1.0" and len(b) >= 0x2D4 else None


def ler(jogo, bifs, recursos, soltos, tipo, ext, quantos):
    """{NOME: primeiros bytes} de todo recurso do tipo; o override vale mais, e cada BIF abre uma vez so"""
    out, por_bif = {}, defaultdict(dict)
    for (n, t), lugar in recursos.items():
        if t == tipo and (n, ext) not in soltos:
            por_bif[lugar >> 20][lugar & 0x3FFF] = n
    for i, quais in por_bif.items():
        with achar(jogo, bifs[i]).open("rb") as f:
            _, nf, _, o = struct.unpack("<8s3I", f.read(20))
            f.seek(o)
            for lugar, onde, tam, t, _ in struct.iter_unpack("<IIIHH", f.read(16 * nf)):
                if t == tipo and (n := quais.get(lugar & 0x3FFF)):
                    f.seek(onde)
                    out[n] = f.read(min(tam, quantos))
    for (n, e), p in soltos.items():
        if e == ext:
            with p.open("rb") as f:
                out[n] = f.read(quantos)
    return out


def altura(b):
    """pontos de altura de um .BMP; 0 = nao e BMP"""
    return abs(struct.unpack_from("<i", b, 22)[0]) if b[:2] == b"BM" and len(b) >= 26 else 0


def desenhado(r, bmps):
    """o arquivo que a tela usa: a regra do getDialogPortrait(), que so troca S maiusculo"""
    return r[:-1] + "M" if r.endswith("S") and r[:-1].upper() + "M" in bmps else r


def separar(fichas, alturas, conversas, quadro):
    """{grupo: {retrato desenhado: [fichas]}} das que tem conversa que existe"""
    g = {k: defaultdict(list) for k in ("inteiro", "esticado", "sem arquivo", "sem retrato")}
    for n, (r, c) in sorted(fichas.items()):
        if c.upper() in VAZIO or c.upper() not in conversas:
            continue
        d = desenhado(r, alturas).upper()
        k = "sem retrato" if d in VAZIO else "sem arquivo" if not alturas.get(d) else "esticado" if alturas[d] < quadro else "inteiro"
        g[k][d].append(n)
    return g


def main():
    a = sys.argv[1:]
    quadro = int(a.pop(a.index("--quadro") + 1)) if "--quadro" in a else 141
    a = [x for x in a if x not in ("--lista", "--quadro")]
    if len(a) != 1 or not (Path(a[0]).expanduser() / "chitin.key").is_file():
        print(__doc__)
        return 2
    jogo = Path(a[0]).expanduser()
    bifs, recursos = chave(jogo)
    soltos = {(p.stem.upper(), p.suffix[1:].lower()): p for d in ("override", "portraits") if (jogo / d).is_dir() for p in (jogo / d).iterdir() if p.suffix.lower() in (".bmp", ".cre", ".dlg")}
    f = {n: z for n, b in ler(jogo, bifs, recursos, soltos, CRE, "cre", 0x2D4).items() if (z := ficha(b))}
    if not f:
        print("nenhuma ficha lida")
        return 2
    alturas = {n: altura(b) for n, b in ler(jogo, bifs, recursos, soltos, BMP, "bmp", 26).items()}
    g = separar(f, alturas, {n for n, t in recursos if t == DLG} | {n for n, e in soltos if e == "dlg"}, quadro)
    print(f"{len(f)} fichas; com conversa: {sum(len(v) for q in g.values() for v in q.values())}; quadro de {quadro} pontos de altura")
    for k, q in g.items():
        print(f"{k}: {len(q)} retrato(s), {sum(map(len, q.values()))} ficha(s)")
    for k in ("esticado", "sem arquivo"):
        for r, quais in sorted(g[k].items(), key=lambda x: -len(x[1])):
            print(f"  {k}: {r} ({alturas.get(r, 0)} de altura) em {len(quais)}: {' '.join(quais[:6])}")
    if "--lista" in sys.argv:
        for h, n in sorted(Counter(alturas.get(r, 0) for q in g.values() for r in q).items()):
            print(f"  altura {h}: {n} retrato(s)")
    return int(bool(g["esticado"]))


if __name__ == "__main__":
    sys.exit(main())
