#!/usr/bin/env python3
"""A pedra do Icewind Dale 2 nas artes antigas da interface (P83 e P100, pedido do Rafael em 24/12/2026: nada de tela roxa).

As telas que ainda nao tem desenho proprio do IWD2 usam estas artes da LeUI: cada uma guarda forma e tamanho, e so a cor vira a da pedra.
Quem chama e o iwd2_ui.py; sozinho, so desenha:  pele_iwd2.py JOGO SAIDA   um PNG de antes e depois de cada arte
"""
import struct
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

import telas_iwd2 as t

MOS = """GUICUSTB GUIERR GUICHISD GUIERR6 GUICONNB GUISLDR GOPSNDSB GUICREDT GUISTIDB GUISTBK3 GUICHISE GOPGAMB KEYBCKG GUIERR2 GUIERR7 BCKGRND
GUIINVHI STONEOPT NPCCHAP GUISTBSC GUISTBK2 GUISTBK1 GUISTDOB GUISTROB GUISTBBB GUISRRQB GUICGPR GUICGB GUIAPBR GUIDCX GUIERR9 GUIINVHB GUICONN1
GUIWLSP GUIWRSP START START2EE START3EE""".split()
BAM = "ROUNDBUT GUIOSW STARTMBT SLDRSTAR GUIBTBUT GUIRSP10 GUMPBUTX CBUTT DONATE GUISTBBC".split()
# estes levam a arte de verdade do IWD2, esticada sem deformar as pontas
BOTOES = "GUIOSTUR GUIOSTUL GUIOSTCL GUIOSTUM GUICHLNG GUIOSTLM GUIOSTLR DWOSTCL GUIOSTSM".split()
BARRAS = "GUISCRC GUISBR GUISCRP".split()
QUENTE = {"DONATE", "GUISTBBC", "GUISTDOB", "GUISTROB", "NPCCHAP", "GUIINVHI", "START"}  # pergaminho, metal e figuras ficam com a cor deles


CAPITULOS = [f"GUICHP{i}A" for i in range(9)] + [f"GUICHP{i}B" for i in range(1, 7)] + [f"GUIDRM{i}" for i in range(2, 8)] + ["BPEND", "ARRIVEA", "LEAVEA"]


class Leitor:
    """MOS e BAM do jogo das Enhanced Editions, V1 e V2 (blocos em paginas PVRZ)."""

    def __init__(self, raiz):
        self.jogo, self.paginas = t.Jogo(raiz), {}

    def pagina(self, n):
        if n not in self.paginas:
            d = t.zlib.decompress(self.jogo.ler(f"MOS{n:04d}", "PVRZ")[4:])
            fmt, = struct.unpack_from("<Q", d, 8)
            h, w = struct.unpack_from("<2I", d, 24)
            meta, = struct.unpack_from("<I", d, 48)
            self.paginas[n] = Image.frombytes("RGBA", (w, h), d[52 + meta:], "bcn", {7: 1, 9: 2, 11: 3}[fmt])
        return self.paginas[n]

    def blocos(self, d, o, n, tam):
        im = Image.new("RGBA", (max(1, tam[0]), max(1, tam[1])))
        for i in range(n):
            pg, sx, sy, w, h, x, y = struct.unpack_from("<7I", d, o + i * 28)
            im.paste(self.pagina(pg).crop((sx, sy, sx + w, sy + h)), (x, y))
        return im

    def mos(self, n):
        d = self.jogo.ler(n, "MOS")
        if d is None:
            return None
        d = t.descomprimir(d)
        if d[4:6] == b"V1":
            return t.mos(d)
        w, h, q, o = struct.unpack_from("<4I", d, 8)
        return self.blocos(d, o, q, (w, h))

    def bam(self, n):
        """([(imagem, cx, cy)], [[quadro, ...] por ciclo])"""
        d = self.jogo.ler(n, "BAM")
        if d is None:
            return None
        d = t.descomprimir(d)
        if d[4:6] == b"V1":
            b = t.Bam(d)
            return [(b.quadro(i), *b.quadros[i][2:4]) for i in range(len(b.quadros))], b.ciclos
        nq, nc, _, of, oc, ob = struct.unpack_from("<6I", d, 8)
        qs = []
        for i in range(nq):
            w, h, cx, cy, p, q = struct.unpack_from("<2H2h2H", d, of + i * 12)
            qs.append((self.blocos(d, ob + p * 28, q, (w, h)), cx, cy))
        cs = [struct.unpack_from("<2H", d, oc + i * 4) for i in range(nc)]
        return qs, [list(range(p, p + n)) for n, p in cs]


def tom(pedra):
    """Para cada brilho, a cor media da pedra naquele brilho (a rampa cinza-esverdeada do IWD2)."""
    soma = [[0, 0, 0, 0] for _ in range(256)]
    for r, g, b, _ in zip(*[iter(pedra.convert("RGBA").tobytes())] * 4):
        s = soma[(r * 299 + g * 587 + b * 114) // 1000]
        for i, v in enumerate((r, g, b, 1)):
            s[i] += v
    tabela = []
    for l in range(256):
        a = [sum(soma[k][i] for k in range(max(0, l - 10), min(256, l + 11))) for i in range(4)]
        # onde a pedra nao tem amostra, a proporcao do ultimo brilho que tem
        cor = [a[i] / a[3] for i in range(3)] if a[3] > 200 else None
        if cor is None:
            base = tabela[-1] if tabela else (0, 0, 0)
            k = l / max(1, (base[0] * 299 + base[1] * 587 + base[2] * 114) / 1000)
            cor = [min(255, 0.6 * v * k + 0.4 * l) for v in base]  # sem amostra, puxa para o cinza: a rampa sozinha amarelava
        tabela.append(tuple(cor))
    return tabela


def vestir(im, tabela, ganho=1.0, quente=False):
    im = im.convert("RGBA")
    l = im.convert("RGB").convert("L")
    canais = [l.point([min(255, round(tabela[min(255, round(v * ganho))][i])) for v in range(256)]) for i in range(3)]
    r = Image.merge("RGBA", (*canais, im.getchannel("A")))
    v, _, a, _ = im.split()
    cobre = ImageChops.subtract(v, a).point(lambda d: min(255, max(0, d - 8) * 16))
    if quente:
        r.paste(im, (0, 0), cobre)
    elif ganho > 0.5:  # o filete de cobre e bem mais claro que a pedra: sem isto a moldura sai branca
        r.paste(vestir(im, tabela, 0.5), (0, 0), cobre)
    return r


def esticar(b, w, h):
    """Botao do IWD2 em w x h: as pontas so ampliam, o meio cobre o resto."""
    k = h / b.height
    b = b.resize((max(2, round(b.width * k)), h), Image.LANCZOS)
    p = min(b.width // 4, w // 3)
    r = b.crop((p, 0, b.width - p, h)).resize((w, h), Image.LANCZOS)
    r.paste(b.crop((0, 0, p, h)), (0, 0))
    r.paste(b.crop((b.width - p, 0, b.width, h)), (w - p, 0))
    return r


def capitulo(im, moldura):
    """A pintura do capitulo (todas ocupam o mesmo lugar na arte antiga) dentro da moldura do IWD2, sumindo no escuro onde vem o texto."""
    q = im.convert("RGB").crop((56, 66, 968, 434)).resize((977, 385), Image.LANCZOS)
    m = Image.new("L", (977, 385), 255)
    d = ImageDraw.Draw(m)
    c = 84  # os cantos cortados da moldura antiga
    for x, y, a, b in ((0, 0, c, c), (976, 0, 976 - c, c), (0, 384, c, 384 - c), (976, 384, 976 - c, 384 - c)):
        d.polygon([(x, y), (a, y), (x, b)], fill=0)
    m = m.filter(ImageFilter.GaussianBlur(16))
    for y in range(300, 385):
        k = 1 - (y - 300) / 85
        m.paste(m.crop((0, y, 977, y + 1)).point(lambda v: round(v * k)), (0, y))
    r = moldura.copy()
    r.paste(Image.new("RGB", (977, 503), (12, 11, 9)), (24, 132))
    r.paste(q, (24, 132), m)
    return r


def pele(raiz, pedra, botao, barra, moldura):
    """{nome.EXT: (antes, depois)}; MOS = imagem, BAM = ([(imagem, cx, cy)], ciclos). botao: 4 quadros na ordem do motor; barra: 6."""
    le, tab, r = Leitor(raiz), tom(pedra), {}
    for n in MOS:
        im = le.mos(n)
        if im:
            r[f"{n}.MOS"] = (im, vestir(im, tab, 1.5, n in QUENTE))
    for n in CAPITULOS:
        im = le.mos(n)
        if im and im.size == (1024, 768):
            r[f"{n}.MOS"] = (im, capitulo(im, moldura))
    for n in BAM + BOTOES + BARRAS:
        b = le.bam(n)
        if not b:
            continue
        if n in BOTOES:
            qs = [(esticar(botao[min(i, 3)], *q.size), x, y) for i, (q, x, y) in enumerate(b[0])]
        elif n in BARRAS:
            qs = [(q, *b[0][min(i, len(b[0]) - 1)][1:]) for i, q in enumerate(barra)]
        else:
            qs = [(vestir(q, tab, 1.2, n in QUENTE), x, y) for q, x, y in b[0]]
        r[f"{n}.BAM"] = (b, (qs, b[1] if n not in BARRAS else [list(range(len(qs)))]))
    return r


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    saida = Path(sys.argv[2])
    t.fora_do_projeto(saida)
    saida.mkdir(parents=True, exist_ok=True)
    import iwd2_ui  # aqui para nao dar volta: e ele quem chama este modulo
    for n, (a, d) in iwd2_ui.Arte(t.Jogo()).pele(sys.argv[1]).items():
        if n.endswith("BAM"):
            a, d = (juntar([q[0] for q in x[0]]) for x in (a, d))
        juntar([a, d]).save(saida / f"{n}.png")
    return 0


def juntar(ims):
    f = Image.new("RGBA", (sum(i.width + 4 for i in ims), max(i.height for i in ims)), (90, 0, 90, 255))
    x = 0
    for i in ims:
        f.paste(i, (x, 0), i)
        x += i.width + 4
    return f


if __name__ == "__main__":
    sys.exit(main())
