#!/usr/bin/env python3
"""brilho_elemental.py - P343: o desenho que entra POR CIMA do brilho da escola ao conjurar (docs/ANIMACOES-DAS-MAGIAS.md).

Le o brilho da escola (cg*.bam: abre, repete, fecha) e faz o elemento nascer da forma dele, quadro a quadro: no fogo, a luz do brilho sobe em linguas com turbulencia.
O miolo fica quase sem nada: o motor soma luz, e fogo em cima do roxo vira branco. Sai um .bam com os mesmos quadros, ciclos e centros: os dois andam juntos.
Os outros dezenove elementos moram em desenhos_elementais.py.
Uso: python3 ferramentas/brilho_elemental.py JOGO SAIDA [escola] [elemento]     (duas letras cada) grava SAIDA/uvcg<escola><elemento>.bam e a folha .png (nao mexe no jogo)
     python3 ferramentas/brilho_elemental.py JOGO SAIDA --todos                   os pares que a tabela docs/ELEMENTO-DAS-MAGIAS.md usa
"""
import os
import struct
import sys
import zlib
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from desenhos_elementais import desenhar  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
from turbulencia import ruido  # noqa: E402

ESCOLAS = {"ev": "cginvoca", "ne": "cgnecrom", "al": "cgaltera", "en": "cgenchan", "ab": "cgabjura", "il": "cgillusi", "in": "cgconjur", "ad": "cgdivina"}
# elemento: (quanto sobe, em pontos; quanto balanca; a rampa de cor, do escuro ao claro)
ELEMENTOS = {"fg": (46, 5, ((0, 0, 0), (110, 14, 0), (225, 70, 0), (255, 150, 20), (255, 225, 110)))}
# o elemento da tabela (elemento_da_magia.py) e as duas letras dele no nome do arquivo
LETRAS = {"fogo": "fg", "frio": "fr", "raio": "ra", "ácido": "ac", "veneno": "ve", "água": "ag", "pedra": "pe", "vento": "vt", "raiz": "rz", "sagrado": "sg", "morte": "mo", "vida": "vi", "mente": "me",
          "portal": "po", "tempo": "te", "miragem": "mi", "visão": "vs", "escudo": "es", "força": "fo", "mudança": "mu"}
NOMES = {v: k for k, v in LETRAS.items()}
VOLTA = 12  # quadros do ciclo que repete: a turbulencia volta ao comeco junto


def abrir(d):
    """([(rgb float altura x largura x 3, centro x, centro y)], [[quadro]]) de um .bam V1; o transparente vira preto (entra somando luz)"""
    if d[:4] == b"BAMC":
        d = zlib.decompress(d[12:])
    if d[:8] != b"BAM V1  ":
        raise ValueError("nao e BAM V1")
    nf, nc, rle = struct.unpack_from("<HBB", d, 8)
    fo, po, lo = struct.unpack_from("<III", d, 12)
    pal = np.frombuffer(d[po:po + 1024], np.uint8).reshape(256, 4)[:, 2::-1].astype(float).copy()
    pal[0] = 0
    fs = []
    for i in range(nf):
        w, h, x, y, o = struct.unpack_from("<HHhhI", d, fo + 12 * i)
        p, px = o & 0x7FFFFFFF, bytearray()
        if o >> 31:
            px = d[p:p + w * h]
        else:
            while len(px) < w * h:
                if d[p] == rle:
                    px += bytes([rle]) * (d[p + 1] + 1)
                    p += 2
                else:
                    px.append(d[p])
                    p += 1
        fs.append((pal[np.frombuffer(bytes(px[:w * h]), np.uint8)].reshape(h, w, 3), x, y))
    ciclos = [struct.unpack_from("<HH", d, fo + 12 * nf + 4 * i) for i in range(nc)]
    return fs, [[struct.unpack_from("<H", d, lo + 2 * (b + k))[0] for k in range(a)] for a, b in ciclos]


def gravar(quadros, ciclos):
    """.bam V1 comprimido, com uma paleta de 255 cores para todos os quadros"""
    tudo = np.concatenate([q.reshape(-1, 3) for q, _, _ in quadros]).clip(0, 255).astype(np.uint8)
    claros = tudo[tudo.max(1) > 6]
    n = max(1, int(np.ceil(len(claros) / 512)))
    base = Image.fromarray(np.resize(claros, (n, 512, 3)), "RGB").quantize(255, dither=Image.Dither.NONE)
    cores = (base.getpalette() + [0] * 765)[:765]
    pal = Image.new("P", (1, 1))
    pal.putpalette(cores + [0, 0, 0])
    tab = [bytes([0, 255, 0, 0])] + [bytes([cores[3 * i + 2], cores[3 * i + 1], cores[3 * i], 0]) for i in range(255)]
    corpo, ent = b"", []
    for q, x, y in quadros:
        q = q.clip(0, 255).astype(np.uint8)
        ind = np.asarray(Image.fromarray(q, "RGB").quantize(palette=pal, dither=Image.Dither.NONE)).astype(int) + 1
        ind = np.where(q.max(2) > 6, ind.clip(1, 255), 0).astype(np.uint8)
        ent.append((q.shape[1], q.shape[0], x, y, len(corpo)))
        corpo += ind.tobytes()
    fo = 24
    po = fo + 12 * len(quadros) + 4 * len(ciclos)
    lo = po + 1024
    lista = [k for c in ciclos for k in c]
    ini = lo + 2 * len(lista)
    d = b"BAM V1  " + struct.pack("<HBBIII", len(quadros), len(ciclos), 0, fo, po, lo)
    d += b"".join(struct.pack("<HHhhI", w, h, x, y, (ini + o) | 0x80000000) for w, h, x, y, o in ent)
    i = 0
    for c in ciclos:
        d += struct.pack("<HH", len(c), i)
        i += len(c)
    d += b"".join(tab) + struct.pack(f"<{len(lista)}H", *lista) + corpo
    return b"BAMCV1  " + struct.pack("<I", len(d)) + zlib.compress(d, 9)


def misturar(brilho, elemento):
    """os quadros por cima, um por quadro do brilho"""
    (fs, ciclos), (alto, balanco, cores) = brilho, elemento
    M, R, out = alto + 4, ruido(), []
    L = R.shape[0]
    for i, (q, x, y) in enumerate(fs):
        h, w = q.shape[:2]
        luz = np.zeros((h + 2 * M, w + 2 * M))
        luz[M:M + h, M:M + w] = q.max(2) / 255
        luz = np.where(luz > 0.12, luz, 0)
        yy, xx = np.mgrid[:luz.shape[0], :luz.shape[1]]
        sobe = i % VOLTA * L // VOLTA  # a turbulencia corre para cima e fecha a volta em 12 quadros
        fogo = np.zeros_like(luz)
        for s in range(0, alto, 2):
            t = s / alto
            lado = xx + np.round((R[(yy * 2 + sobe) % L, (xx + 31) % L] - 0.5) * 2 * balanco * (0.4 + 2 * t)).astype(int)
            fogo = np.maximum(fogo, luz[(yy + s).clip(0, luz.shape[0] - 1), lado.clip(0, luz.shape[1] - 1)] * (1 - t) ** 0.8)
        fogo = (fogo * 1.9 * R[(yy * 2 + sobe) % L, (xx * 3) % L] ** 0.8).clip(0, 1)
        fogo *= 1 - 0.85 * luz.clip(0, 1)
        passos = np.linspace(0, 1, len(cores))
        out.append((np.stack([np.interp(fogo, passos, [c[k] for c in cores]) for k in range(3)], 2), x + M, y + M))
    return out, ciclos


def folha(brilho, cima, destino, n=9):
    """a conta que o motor faz (soma de luz) em alguns quadros: escola, por cima, os dois juntos"""
    fs, ciclos = brilho
    seq = [k for c in ciclos for k in c]
    ks = [seq[j * (len(seq) - 1) // (n - 1)] for j in range(n)]
    L = 230
    W = np.full((3 * L, n * L, 3), 45.0)
    for c, k in enumerate(ks):
        for r, partes in enumerate(((fs[k],), (cima[k],), (fs[k], cima[k]))):
            for q, x, y in partes:
                a, b = max(0, r * L + 130 - y), max(0, c * L + L // 2 - x)
                t = q[:W.shape[0] - a, :W.shape[1] - b]
                W[a:a + t.shape[0], b:b + t.shape[1]] += t
    Image.fromarray(W.clip(0, 255).astype(np.uint8), "RGB").save(destino)


def por_cima(brilho, elemento):
    """(o .bam por cima, os quadros por cima)"""
    cima, ciclos = misturar(brilho, ELEMENTOS[elemento]) if elemento in ELEMENTOS else desenhar(brilho, NOMES[elemento])
    return gravar(cima, ciclos), cima


def fazer(l, escola, elemento):
    """(o .bam por cima, o brilho da escola, os quadros por cima)"""
    brilho = abrir(l.ler(ESCOLAS[escola], "bam"))
    d, cima = por_cima(brilho, elemento)
    return d, brilho, cima


def pares():
    """(escola, elemento) em letras, os que a tabela usa"""
    nomes = {"evocação": "ev", "necromancia": "ne", "alteração": "al", "encantamento": "en", "abjuração": "ab", "ilusão": "il", "invocação": "in", "adivinhação": "ad"}
    tab = Path(__file__).resolve().parent.parent / "docs/ELEMENTO-DAS-MAGIAS.md"
    cs = [x.split(" | ") for x in tab.read_text(encoding="utf-8").splitlines() if x.startswith("| ")]
    return sorted({(nomes[c[2]], LETRAS[c[3]]) for c in cs if c[2] in nomes})


def um(tarefa):
    """grava um par e devolve o tamanho; sai com erro se os quadros ou ciclos nao baterem com os do brilho"""
    saida, brilho, escola, elemento = tarefa
    d, cima = por_cima(brilho, elemento)
    nome = f"uvcg{escola}{elemento}"
    (saida / f"{nome}.bam").write_bytes(d)
    folha(brilho, cima, saida / f"{nome}.png")
    fs, ciclos = abrir(d)
    if [len(c) for c in ciclos] != [len(c) for c in brilho[1]] or len(fs) != len(brilho[0]):
        raise ValueError(f"{nome}: quadros ou ciclos diferentes dos do brilho da escola")
    return len(d)


def main():
    jogo, saida = Path(sys.argv[1]), Path(sys.argv[2])
    lista = pares() if "--todos" in sys.argv else [tuple((sys.argv[3:] + ["ev", "fg"][len(sys.argv) - 3:])[:2])]
    saida.mkdir(parents=True, exist_ok=True)
    l = Leitor(jogo)
    brilhos = {e: abrir(l.ler(ESCOLAS[e], "bam")) for e in {e for e, _ in lista}}
    with Pool(min(len(lista), max(1, (os.cpu_count() or 2) // 2))) as p:  # metade dos nucleos: o jogo pode estar aberto
        tam = p.map(um, [(saida, brilhos[e], e, el) for e, el in lista], chunksize=1)
    print(len(lista), "desenhos,", sum(tam), "bytes")


if __name__ == "__main__":
    main()
