#!/usr/bin/env python3
"""prova_racas.py JOGO SAIDA.png - PROVA PEQUENA do P119, sem abrir o jogo: candidatos de corpo proprio para gnomo e meio-orc ao lado dos corpos atuais.

Corpo e arma passam pela MESMA escala em volta do ponto do pe (o centro do quadro no BAM): por isso a mao continua no cabo.
A escala trabalha nos numeros da paleta (nunca mistura cores), entao as sete tintas continuam funcionando. So le o jogo.
"""
import struct
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bam_foto  # noqa: E402
import gerar_aparencias as g  # noqa: E402

# nome, corpo, armas, escala x, escala y
CASOS = [("humano (hoje)", "CHMB", "WQL", 1, 1), ("meio-orc hoje", "CHMB", "WQL", 1, 1), ("meio-orc 116x106", "CHMB", "WQL", 1.16, 1.06),
         ("elfo (hoje)", "CEMB", "WQM", 1, 1), ("anao (hoje)", "CDMB", "WQS", 1, 1), ("gnomo hoje", "CDMB", "WQS", 1, 1), ("halfling (hoje)", "CIMB", "WQS", 1, 1),
         ("gnomo A: anao 80x90", "CDMB", "WQS", .80, .90), ("gnomo B: elfo 76x70", "CEMB", "WQM", .76, .70), ("gnomo C: humano 74x66", "CHMB", "WQL", .74, .66)]


def dobra(px, w, h):
    """Scale2x: dobra sem criar cor nova"""
    out = bytearray(4 * w * h)
    for y in range(h):
        for x in range(w):
            i = y * w + x
            p = px[i]
            a, b = px[i - w] if y else p, px[i + 1] if x < w - 1 else p
            c, d = px[i - 1] if x else p, px[i + w] if y < h - 1 else p
            o = 4 * w * y + 2 * x
            out[o] = a if c == a and c != d and a != b else p
            out[o + 1] = b if a == b and a != c and b != d else p
            out[o + 2 * w] = c if d == c and d != b and c != a else p
            out[o + 2 * w + 1] = d if b == d and b != a and d != c else p
    return bytes(out), 2 * w, 2 * h


def escala(tam, px, centro, sx, sy):
    """(tamanho, pontos, centro) na escala nova; sx = sy = 1 devolve igual"""
    if sx == sy == 1:
        return tam, px, centro
    w, h = tam
    g2, w2, h2 = dobra(*dobra(px, w, h))
    nw, nh = max(1, round(w * sx)), max(1, round(h * sy))
    novo = bytes(g2[min(h2 - 1, int((y + .5) * h2 / nh)) * w2 + min(w2 - 1, int((x + .5) * w2 / nw))] for y in range(nh) for x in range(nw))
    return (nw, nh), novo, (round(centro[0] * sx), round(centro[1] * sy))


def poe(tela, b, ciclo, passo, ponto, sx, sy):
    cs = bam_foto.ciclos(b)
    if ciclo >= len(cs) or not cs[ciclo]:
        return
    n = cs[ciclo][passo % len(cs[ciclo])]
    tam, px, pal = bam_foto.cru(b, n)
    c = struct.unpack_from("<hh", bam_foto.abre(b), struct.unpack_from("<I", bam_foto.abre(b), 12)[0] + 12 * n + 4)
    tam, px, c = escala(tam, px, c, sx, sy)
    im = Image.new("RGBA", tam)
    im.putdata([(0, 0, 0, 0) if x == 0 else (0, 0, 0, 90) if x == 1 else (*pal[x], 255) for x in px])
    tela.alpha_composite(im, (max(0, ponto[0] - c[0]), max(0, ponto[1] - c[1])))


def main():
    f = g.Fonte(sys.argv[1])
    poses = [("1G1", 9, 0), ("1G1", 11, 0), ("1A1", 0, 3), ("1A1", 2, 4), ("4A1", 1, 4)]  # corpo+armadura, ciclo, quadro
    L, A, Z = 110, 100, 2
    folha = Image.new("RGBA", (L * len(poses) * Z + 260, A * Z * len(CASOS)), (92, 88, 76, 255))
    d = ImageDraw.Draw(folha)
    for i, (nome, corpo, arma, sx, sy) in enumerate(CASOS):
        d.text((6, i * A * Z + 90), nome, fill="white")
        for j, (seq, ciclo, passo) in enumerate(poses):
            t = Image.new("RGBA", (L, A))
            for n in ((corpo[:3] + "F" if seq[0] == "4" else corpo) + seq, f"{arma}S1{seq[1:]}"):
                if f.tem(n, g.BAM):
                    poe(t, f.k.pega(n, g.BAM), ciclo, passo, (L // 2, 78), sx, sy)
            folha.alpha_composite(t.resize((L * Z, A * Z), 0), (260 + j * L * Z, i * A * Z))
    folha.convert("RGB").save(sys.argv[2])


if __name__ == "__main__":
    main()
