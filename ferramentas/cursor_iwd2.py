#!/usr/bin/env python3
"""cursor_iwd2.py - P106 da EET: tira do IWD2 comprado os cursores (CURSORS.BAM) e a moldura da dica (BOX8.PVRZ) para o remendo cursor_iwd2.tph
(arte comprada: a pasta fica fora do git).
A dica das Enhanced Editions e um pergaminho em 9 fatias, BOX8, com texto marrom-escuro (48,16,0) CRAVADO no executavel (uiDrawTooltip):
no fundo preto do IWD2 ele sumiria. Por isso a borda e o filete sao os do IWD2 e o miolo e a pedra clara dele.
Só entrega se servir no lugar do da saga: 48 ciclos de um quadro, ponto do clique dentro do desenho.
Uso, de qualquer pasta: python3 cursor_iwd2.py PASTA_DO_MOD/cursor     Saída 0 = entregue; 1 = não serve; 2 = uso errado"""
import os
import struct
import sys
import zlib
from pathlib import Path

import numpy as np

from estocada_antiga import Bam  # põe a pasta ferramentas da EET no caminho

EET = Path(__file__).resolve().parent.parent


def serve(d):
    """"" se serve; senão, o que está errado"""
    b = Bam(d)
    if [len(c) for c in b.ciclos] != [1] * 48:
        return f"{len(b.ciclos)} ciclos, e o motor quer 48 de um quadro"
    fora = [k for k, (c,) in enumerate(b.ciclos) if c >= len(b.quadros) or not (0 <= b.quadros[c][1] < b.quadros[c][0].shape[1] and 0 <= b.quadros[c][2] < b.quadros[c][0].shape[0])]
    return f"ponto do clique fora do desenho: {fora}" if fora else ""


TEXTO = (48, 16, 0)  # a cor do texto da dica, no executavel
LADO, UNIDADE = 512, 4  # a textura tem 4 pontos por ponto da tela (o motor divide pelo tamanho dela); as fatias do motor: cantos de 32, meio de 64 e, no centro, UM ponto (64,64)
CAIXA = (1, 1, 127, 127)  # onde a moldura fica, em pontos da tela
ANEL = 9  # largura pintada: o resto fica transparente, como no pergaminho, para um canto nao cobrir o filete do outro na dica baixa


def contraste(a, b):
    """a razao de contraste da WCAG; 4,5 e o minimo para ler"""
    def luz(c):
        v = [x / 255 / 12.92 if x <= 10 else ((x / 255 + 0.055) / 1.055) ** 2.4 for x in c]
        return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]
    x, y = sorted((luz(a), luz(b)))
    return (y + 0.05) / (x + 0.05)


def moldura(borda, miolo):
    """RGBA de 512x512: as linhas de fora para dentro em borda, depois o miolo; o centro cheio cobre o ponto que o motor estica"""
    im = np.zeros((LADO, LADO, 4), np.uint8)
    im[..., :3] = miolo
    # o motor le a textura no meio (4k+2) ou na divisa (4k) de cada ponto da tela, conforme a dica cai em coordenada par ou impar:
    # a linha vai de 4k-1 a 4k+2 para as duas leituras cairem dentro dela; com a borda NA divisa o filete saia com falhas (25/12)
    y, x = (np.mgrid[0:LADO, 0:LADO] + 1) // UNIDADE
    x0, y0, x1, y1 = CAIXA
    fundo = np.minimum(np.minimum(x - x0, x1 - 1 - x), np.minimum(y - y0, y1 - 1 - y))
    for i, cor in enumerate(borda):
        im[fundo == i, :3] = cor
    centro = (abs(x - 64) < 32) & (abs(y - 64) < 32)
    im[..., 3] = np.where((fundo >= 0) & (fundo < ANEL) | centro, 255, 0)
    return im


def pvrz(im):
    """PVRZ em BC3 (o formato da BOX8). So serve a desenho com ate 2 cores e alfa 0 ou 255 em cada bloco de 4x4: o da moldura cabe, sem perda"""
    def c565(c):
        return (int(c[0]) * 31 + 127) // 255 << 11 | (int(c[1]) * 63 + 127) // 255 << 5 | (int(c[2]) * 31 + 127) // 255
    h, w = im.shape[:2]
    s = bytearray(struct.pack("<4sIQ9I", b"PVR\3", 0, 11, 0, 0, h, w, 1, 1, 1, 1, 0))
    for by in range(0, h, 4):
        for bx in range(0, w, 4):
            b = im[by:by + 4, bx:bx + 4].reshape(16, 4)
            cores = sorted({c565(p) for p in b}, reverse=True)
            if len(cores) > 2 or not set(b[:, 3].tolist()) <= {0, 255}:
                raise ValueError(f"bloco {bx},{by} com mais de 2 cores ou meio transparente")
            alfa = sum((0 if p[3] else 1) << 3 * i for i, p in enumerate(b))
            cor = sum(cores.index(c565(p)) << 2 * i for i, p in enumerate(b))
            s += struct.pack("<2B", 255, 0) + alfa.to_bytes(6, "little") + struct.pack("<2HI", cores[0], cores[-1], cor)
    return struct.pack("<I", len(s)) + zlib.compress(bytes(s), 9)


def dica(jogo):
    """a BOX8 com o filete da dica do IWD2 (TOOLTIP.BAM) e a pedra clara dele; "" + motivo se o texto nao se leria"""
    import telas_iwd2 as t
    b = t.Bam(t.descomprimir(jogo.ler("TOOLTIP", "BAM")))
    borda = np.asarray(b.quadro(0).convert("RGB"))[:3].mean(1).round().astype(int).tolist()
    pedra = np.asarray(t.mos(t.descomprimir(jogo.ler("GUISRSVB", "MOS"))).convert("RGB")).reshape(-1, 3).astype(int)
    luz = pedra @ (299, 587, 114) // 1000
    clara = pedra[luz >= np.percentile(luz, 90)].mean(0)
    miolo = (clara * (168 / clara.max())).round().astype(int).tolist()  # o tom e da pedra; o brilho, o que deixa o texto do motor legivel
    borda[2] = [round(0.85 * v) for v in miolo]  # a sombra escura do IWD2 deixava falhas: na emenda das fatias o motor pula uma linha (visto em jogo)
    if (k := contraste(miolo, TEXTO)) < 4.5:
        raise ValueError(f"texto da dica ilegivel: contraste {k:.1f}")
    return pvrz(moldura(borda, miolo))


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__)
        return 2
    saida = Path(argv[0]).resolve()
    os.chdir(EET)  # telas_iwd2 acha o jogo a partir daqui
    import telas_iwd2
    jogo = telas_iwd2.Jogo()
    d = jogo.ler("CURSORS", "BAM")
    if ruim := serve(d):
        print(ruim)
        return 1
    saida.mkdir(parents=True, exist_ok=True)
    (saida / "CURSORS.BAM").write_bytes(d)
    (saida / "BOX8.PVRZ").write_bytes(dica(jogo))
    print(f"{saida}: 48 cursores e a moldura da dica")
    return 0


if __name__ == "__main__":
    sys.exit(main())
