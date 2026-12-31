"""desenhos_elementais.py - P343: os dezenove desenhos que, com o fogo (brilho_elemental.py), entram por cima do brilho da escola. Cada elemento tem movimento proprio.

Cada desenho e uma funcao (tela, fase de 0 a 1, raio do brilho): ponto (0, 0) no centro do brilho, y para baixo. A fase 1 e igual a 0, senao o ciclo pula.
A forca de cada quadro (abre, repete, fecha) vem do brilho da escola, e o miolo dele fica quase vazio: o motor soma luz e estouraria em branco.
"""
from math import cos, pi, sin

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from turbulencia import ruido

LADO, ESC, VOLTA = 200, 3, 12
TAU = 2 * pi
R = ruido()


class Tela:
    """quadro cinza de LADO x LADO, desenhado ESC vezes maior; (0, 0) cai em (cx, cy)"""

    def __init__(self, cx, cy):
        self.im = Image.new("L", (LADO * ESC, LADO * ESC))
        self.d, self.cx, self.cy = ImageDraw.Draw(self.im), cx, cy

    def p(self, x, y):
        return (self.cx + x) * ESC, (self.cy + y) * ESC

    def linha(self, pts, forca=1.0, larg=1.0, afina=False):
        """afina: a linha morre na ponta"""
        n = max(1, len(pts) - 1)
        for i in range(len(pts) - 1):
            k = 1 - i / n if afina else 1
            self.d.line([self.p(*pts[i]), self.p(*pts[i + 1])], fill=int(255 * min(1, max(0, forca * (0.25 + 0.75 * k)))), width=max(1, round(larg * ESC * (0.4 + 0.6 * k))))

    def ponto(self, x, y, raio, forca=1.0):
        a, b = self.p(x, y)
        self.d.ellipse([a - raio * ESC, b - raio * ESC, a + raio * ESC, b + raio * ESC], fill=int(255 * min(1, max(0, forca))))

    def forma(self, pts, forca=1.0):
        self.d.polygon([self.p(*q) for q in pts], fill=int(255 * min(1, max(0, forca))))

    def anel(self, rx, ry, forca=1.0, larg=1.0, de=0.0, ate=TAU, gira=0.0):
        n = max(8, int(40 * abs(ate - de) / TAU))
        pts = []
        for i in range(n + 1):
            a = de + (ate - de) * i / n
            x, y = rx * cos(a), ry * sin(a)
            pts.append((x * cos(gira) - y * sin(gira), x * sin(gira) + y * cos(gira)))
        self.linha(pts, forca, larg)

    def luz(self):
        """o traco mais um halo, de 0 a 1"""
        nit = self.im.filter(ImageFilter.GaussianBlur(0.5 * ESC)).resize((LADO, LADO), Image.Resampling.BOX)
        nit = np.asarray(nit).astype(float) / 255
        halo = np.asarray(self.im.resize((LADO, LADO), Image.Resampling.BOX).filter(ImageFilter.GaussianBlur(3.5))).astype(float) / 255
        return (nit + 1.1 * halo).clip(0, 1)


def vidas(n, fase, semente):
    """n particulas eternas: (indice, vida de 0 a 1, brilho que nasce e morre em zero, tres sorteios fixos)"""
    r = np.random.default_rng(semente).random((n, 3))
    for i in range(n):
        v = (fase + (i + 0.5 * r[i, 0]) / n) % 1
        yield i, v, sin(pi * v), r[i]


def frio(t, f, r):
    """seis agulhas de gelo crescem para fora e recolhem; flocos descem devagar"""
    for k in range(6):
        a, c = k * TAU / 6 + pi / 6, r * (1.25 + 0.3 * sin(TAU * f + k * 2.1))
        u, v = cos(a), sin(a)
        t.linha([(u * r * 0.45, v * r * 0.45), (u * c, v * c)], 0.9, 1.5, True)
        for m in (0.62, 0.82):
            for lado in (-1, 1):
                b = a + lado * pi / 3
                t.linha([(u * c * m, v * c * m), (u * c * m + cos(b) * r * 0.24, v * c * m + sin(b) * r * 0.24)], 0.6, 1, True)
    for i, v, b, s in vidas(9, f, 1):
        x, y, q = (s[1] - 0.5) * 2.8 * r + 3 * sin(TAU * v), (-1.1 + 2.5 * v) * r, 1.6 + 1.6 * s[2]
        for k in range(3):
            a = k * pi / 3 + s[0]
            t.linha([(x - q * cos(a), y - q * sin(a)), (x + q * cos(a), y + q * sin(a))], b * 0.8, 0.6)


def raio(t, f, r):
    """descargas que saltam: o caminho muda a cada quadro"""
    s = np.random.default_rng(700 + round(f * VOLTA) % VOLTA)
    for k in range(6):
        a, c = (k + s.random()) * TAU / 6, r * (1.35 + 0.65 * s.random())
        pts = [(cos(a) * r * 0.35, sin(a) * r * 0.35)]
        for i in range(1, 9):
            d, e = r * 0.35 + (c - r * 0.35) * i / 8, (s.random() - 0.5) * r * 0.4
            pts.append((cos(a) * d - sin(a) * e, sin(a) * d + cos(a) * e))
        t.linha(pts, 1, 2.3 if k % 2 else 1.5, True)
        i, b = 3 + int(s.random() * 3), a + (s.random() - 0.5) * 2
        x, y = pts[i]
        t.linha([(x, y), (x + cos(b) * r * 0.25, y + sin(b) * r * 0.25), (x + cos(b + 0.6) * r * 0.45, y + sin(b + 0.6) * r * 0.45)], 0.8, 1.1, True)


def acido(t, f, r):
    """escorre: gotas engrossam na borda, caem esticadas e respingam"""
    for i, v, b, s in vidas(9, f, 2):
        x = (i / 8 - 0.5) * 2 * r + (s[1] - 0.5) * 5
        y0 = (max(0, r * r * 1.05 - x * x)) ** 0.5 * 0.75
        if v < 0.75:
            q = max(0, v - 0.2) / 0.55
            y = y0 + q * q * r * 1.5
            t.linha([(x, y), (x, y - 3 - 13 * q)], 0.85, 1.8, True)
            t.ponto(x, y, 1.7 + 0.9 * s[2], 1)
        else:
            q, y = (v - 0.75) / 0.25, y0 + r * 1.5
            for lado in (-1, 1):
                t.ponto(x + lado * q * 8, y - 7 * sin(pi * q), 0.9, 1 - q)


def veneno(t, f, r):
    """bolhas ocas sobem balancando da fumaca e estouram no alto"""
    for i, v, b, s in vidas(13, f, 3):
        x, y = (s[1] - 0.5) * 2.9 * r + 4 * sin(TAU * (v + s[2])), (0.6 - 2.3 * v) * r
        q, nasce = 2 + 4.5 * s[2] * (0.4 + v), min(1, 4 * v)
        if v < 0.88:
            t.linha([(x + q * cos(a), y + q * sin(a)) for a in np.linspace(0, TAU, 15)], nasce, 1.2)
            t.ponto(x - q * 0.35, y - q * 0.35, 0.8, nasce)
        else:
            for k in range(5):
                a, e = k * TAU / 5 + s[0], q + (v - 0.88) * 45
                t.ponto(x + cos(a) * e, y + sin(a) * e, 0.8, (1 - v) / 0.12)


def agua(t, f, r):
    """aneis de onda abrem deitados no chao; gotas saltam em arco"""
    for k in range(3):
        v = (f + k / 3) % 1
        pts = []
        for a in np.linspace(0, TAU, 91):
            q = r * (0.55 + 1.35 * v) * (1 + 0.02 * sin(5 * a + TAU * f) + 0.018 * sin(9 * a - TAU * f))
            pts.append((q * cos(a), r * 0.45 + q * 0.42 * sin(a)))
        t.linha(pts, sin(pi * v) * 0.95, 2.6 * (1 - 0.5 * v))
    for i, v, b, s in vidas(16, f, 4):
        a = i * 7 * TAU / 16 + s[1]
        x, y = cos(a) * r * (0.35 + 1.3 * v), r * 0.4 + sin(a) * r * 0.35 * (0.4 + v) - sin(pi * v) * r * (0.9 + 0.8 * s[2])
        t.linha([(x, y), (x - cos(a) * 3, y + 6 * (1 - 2 * v))], min(1, 3 * b), 2.2, True)


def pedra(t, f, r):
    """lascas grandes de rocha giram em volta, umas na frente e outras atras, cada uma com o rasto de poeira; mais poeira cai"""
    for i in range(7):
        a = TAU * (f + i) / 7  # um setimo de volta por ciclo: cada lasca chega ao lugar da seguinte
        frente = 0.8 + 0.2 * sin(a)
        onde = lambda b, i=i: (cos(b) * r * 1.8, sin(b) * r * 0.95 + r * 0.1 * sin(TAU * f + i * TAU / 7))  # noqa: E731
        t.linha([onde(a - 0.09 * j) for j in range(1, 8)], frente * 0.55, 4.5, True)
        x, y = onde(a)
        q = 9 * (0.85 + 0.25 * (i % 3) / 2)
        pts = [(x + cos(k * TAU / 6) * q * (1, 0.75, 1.1, 0.8, 1, 0.7)[k], y + sin(k * TAU / 6) * q * (0.9, 1, 0.7, 1, 0.8, 1.1)[k]) for k in range(6)]
        t.forma(pts, frente * 0.42)
        t.linha([pts[2], pts[3], pts[4], pts[5]], 1, 1.8)
        t.linha([pts[4], (x, y), pts[1]], 0.75, 1.2)
    for i, v, b, s in vidas(18, f, 6):
        t.ponto((s[1] - 0.5) * 3.4 * r, (0.1 + 1.4 * v * v) * r + 3 * s[2], 1.1, b * 0.9)


def vento(t, f, r):
    """fitas em espiral correm depressa em volta, mais largas em cima"""
    for k in range(7):
        a0, alt = k * TAU / 7 * 3 + TAU * f, (k / 6 - 0.5) * 2.1 * r
        larg = r * (0.85 + 0.5 * (1 - k / 6))
        pts = [(cos(a0 - j * 0.16) * larg, alt - j * 0.35 + sin(a0 - j * 0.16) * larg * 0.28) for j in range(18)]
        t.linha(pts, 0.8 + 0.2 * (k % 2), 2.6, True)


def raiz(t, f, r):
    """gavinhas nascem na beira do brilho, crescem para fora, enrolam a ponta e recolhem; folhas nelas"""
    for k in range(7):
        a, c = k * TAU / 7 + 0.3, 0.75 + 0.25 * sin(TAU * f + k * TAU / 7 * 2)
        lado, x, y, d = (-1) ** k, cos(a) * r * 0.8, sin(a) * r * 0.8, a
        pts = [(x, y)]
        for j in range(int(28 * c)):
            d += lado * (0.03 + 0.42 * (j / 28) ** 2.2)
            x, y = x + cos(d) * r * 0.075, y + sin(d) * r * 0.075
            pts.append((x, y))
        t.linha(pts, 1, 3.4, True)
        for j in (5, 10, 15):
            if j < len(pts) - 1:
                px, py = pts[j]
                b = a + lado * (1.2 if j % 2 else -1.2)
                t.forma([(px, py), (px + cos(b - 0.4) * 4.6, py + sin(b - 0.4) * 4.6), (px + cos(b) * 8.5, py + sin(b) * 8.5), (px + cos(b + 0.4) * 4.6, py + sin(b + 0.4) * 4.6)], 0.95)


def sagrado(t, f, r):
    """fachos descem do alto, abrem e respiram; faiscas caem por eles"""
    for k in range(7):
        x, b = (k - 3) * r * 0.36, 0.3 + 0.3 * sin(TAU * f + k * 2.4)
        for j in range(24):  # o facho nasce e morre macio
            h, g = j / 24, (j + 1) / 24
            a, c = x * (0.5 + 0.8 * h), x * (0.5 + 0.8 * g)
            t.forma([(a - 1 - 2 * h, r * (-2.2 + 3.3 * h)), (a + 1 + 2 * h, r * (-2.2 + 3.3 * h)), (c + 1 + 2 * g, r * (-2.2 + 3.3 * g)), (c - 1 - 2 * g, r * (-2.2 + 3.3 * g))], b * sin(pi * (h + 0.02)) ** 0.8)
    for i, v, b, s in vidas(14, f, 8):
        x, y, q = (s[1] - 0.5) * 2.4 * r, (-1.7 + 2.6 * v) * r, 3 * b * (0.5 + s[2])
        t.linha([(x - q * 0.6, y), (x + q * 0.6, y)], b, 0.9)
        t.linha([(x, y - q), (x, y + q)], b, 0.9)


def morte(t, f, r):
    """veus de alma sao puxados para dentro em espiral e se desfazem"""
    for i, v, b, s in vidas(10, f, 9):
        a0, n = i * 3 * TAU / 10 + s[1] * 0.6, 44
        for j in range(n):  # o veu e largo no meio e some nas duas pontas
            w, h = v - j * 0.011, sin(pi * (j + 0.5) / n)
            q, a = r * (1.95 - 1.45 * max(0, w) ** 1.3), a0 + 2.0 * w
            x, y = cos(a) * q + 3 * sin(j * 0.22 + TAU * v), sin(a) * q * 0.9 + 3 * cos(j * 0.2 + TAU * v)
            t.ponto(x, y, 0.8 + 2.6 * h, 0.5 * b * h)


def vida(t, f, r):
    """duas fitas de luz sobem trancadas, com brotos de luz em volta"""
    for frente in (False, True):
        for k in range(2):
            for j in range(170):
                h = j / 169
                a = TAU * (1.25 * h - f) + k * pi
                if (sin(a) > 0) == frente:
                    t.ponto(cos(a) * r * 1.45, (1.15 - 2.7 * h) * r + sin(a) * r * 0.15, 1.3 + 0.9 * sin(a), sin(pi * h) * (0.7 + 0.3 * sin(a)))
    for i, v, b, s in vidas(12, f, 10):
        x, y, q = (s[1] - 0.5) * 3.2 * r, (0.8 - 2.2 * v) * r, 3.6 * b
        t.linha([(x - q, y), (x + q, y)], b, 1.2)
        t.linha([(x, y - q), (x, y + q)], b, 1.2)


def mente(t, f, r):
    """espiral hipnotica de dois bracos gira e fecha sobre o centro"""
    for k in range(2):
        pts = []
        for j in range(56):
            h = j / 55
            a = h * 2.6 * pi - TAU * f / 2 + k * pi  # dois bracos: meia volta fecha o ciclo
            q = r * (2.0 - 1.5 * h)
            pts.append((cos(a) * q, sin(a) * q * 0.85))
        t.linha(pts[::-1], 0.95, 3.0, True)


def portal(t, f, r):
    """boca oval em pe gira por dentro e solta pontos de estrela para fora"""
    for k, (e, b) in enumerate(((1.0, 0.9), (1.1, 0.45))):
        pts = []
        for i in range(61):
            a = i * TAU / 60
            q = 1 + 0.025 * sin(7 * a + (-1) ** k * TAU * f) + 0.02 * sin(4 * a - TAU * f)
            pts.append((cos(a) * r * 0.95 * e * q, sin(a) * r * 1.45 * e * q))
        t.linha(pts, b, 1.7)
    for k in range(6):
        a0 = k * TAU / 6 + TAU * f / 6
        t.linha([(cos(a0 - j * 0.13) * r * (0.86 - 0.05 * j), sin(a0 - j * 0.13) * r * 1.45 * (0.9 - 0.05 * j)) for j in range(11)], 0.8, 2.2, True)
    for i, v, b, s in vidas(10, f, 11):
        a = i * TAU / 10 + s[1]
        x, y, q = cos(a) * r * (0.95 + 0.8 * v), sin(a) * r * (1.4 + 0.5 * v), 1.9 * b
        t.linha([(x - q, y), (x + q, y)], b, 0.7)
        t.linha([(x, y - q), (x, y + q)], b, 0.7)


def tempo(t, f, r):
    """mostrador de doze marcas; o ponteiro grande da uma volta e o rastro o segue"""
    R = r * 1.45
    for k in range(12):
        a = k * TAU / 12 - pi / 2
        perto = 1 - ((f - k / 12) % 1)  # a marca acende quando o ponteiro passa
        t.linha([(cos(a) * R * (0.84 if k % 3 else 0.76), sin(a) * R * (0.84 if k % 3 else 0.76)), (cos(a) * R, sin(a) * R)], 0.35 + 0.65 * perto ** 3, 1.6 if k % 3 else 2.3)
    t.anel(R * 1.09, R * 1.09, 0.8, 1.2, TAU * f - pi / 2 - 2.6, TAU * f - pi / 2)  # so o arco que o ponteiro acaba de varrer
    for j in range(10, -1, -1):
        a = TAU * f - pi / 2 - j * 0.07
        t.linha([(cos(a) * R * 0.3, sin(a) * R * 0.3), (cos(a) * R * 0.8, sin(a) * R * 0.8)], 1 if j == 0 else 0.32 * (1 - j / 11), 1.5)


def visao(t, f, r):
    """um olho: palpebras respiram, a iris varre de um lado ao outro, cilios de luz"""
    ab = r * (0.78 + 0.1 * sin(TAU * f))
    for lado in (-1, 1):
        t.linha([(x * r * 1.65, lado * ab * (1 - x * x)) for x in np.linspace(-1, 1, 31)], 0.95, 1.7)
        for x in np.linspace(-0.7, 0.7, 7):
            y = lado * ab * (1 - x * x)
            c = 5 + 2.5 * sin(TAU * f + x * 5)
            t.linha([(x * r * 1.65, y + lado * 2), (x * r * 1.85, y + lado * (3 + c))], 0.5, 1.8, True)
    x = r * 0.35 * sin(TAU * f)
    pts = [(x + cos(a) * r * 0.55, sin(a) * r * 0.55) for a in np.linspace(0, TAU, 31)]
    t.linha(pts, 0.8, 1.5)


def escudo(t, f, r):
    """casca de placas de seis lados; um reflexo corre por ela"""
    R, q = r * 1.55, r * 0.36
    for lin in range(-6, 7):
        for col in range(-5, 6):
            x, y = (col + 0.5 * (lin % 2)) * q * 1.732, lin * q * 1.5
            d = (x * x + y * y) ** 0.5 / R
            if 0.5 < d < 1.0:
                onda = max(0, cos(TAU * (f - (x + y) / (4 * R)))) ** 4
                t.linha([(x + cos(k * TAU / 6 + pi / 6) * q * 0.88, y + sin(k * TAU / 6 + pi / 6) * q * 0.88) for k in range(7)], (0.28 + 0.7 * onda) * (0.4 + 0.6 * d), 0.9)
    for k in range(3):  # tres reflexos correm pela borda
        t.anel(R * 1.05, R * 1.05, 0.8, 1.6, TAU * (f + k) / 3, TAU * (f + k) / 3 + 1.3)


def forca(t, f, r):
    """linhas retas de forca convergem para o centro, como setas"""
    for i, v, b, s in vidas(16, f, 13):
        a = (i * 7 % 16) * TAU / 16 + 0.15 * s[1]
        de, c = r * (2.0 - 1.6 * v ** 1.5), r * (0.35 + 0.5 * v)
        t.linha([(cos(a) * de, sin(a) * de), (cos(a) * (de + c), sin(a) * (de + c))], b, 2.8, True)


CORES = {"frio": ((0, 0, 0), (10, 50, 110), (60, 150, 225), (170, 225, 255), (240, 252, 255)), "raio": ((0, 0, 0), (25, 30, 130), (90, 120, 255), (185, 205, 255), (255, 255, 255)),
         "ácido": ((0, 0, 0), (50, 70, 0), (130, 175, 0), (205, 240, 30), (245, 255, 150)), "veneno": ((0, 0, 0), (25, 60, 15), (45, 120, 30), (90, 180, 60), (190, 235, 140)),
         "água": ((0, 0, 0), (0, 40, 90), (10, 105, 170), (70, 185, 220), (200, 245, 255)), "pedra": ((0, 0, 0), (42, 37, 31), (86, 77, 66), (132, 120, 103), (212, 201, 180)),
         "vento": ((0, 0, 0), (45, 55, 65), (115, 135, 150), (190, 208, 218), (245, 252, 255)), "raiz": ((0, 0, 0), (45, 55, 5), (80, 130, 15), (115, 205, 45), (215, 255, 130)),
         "sagrado": ((0, 0, 0), (85, 55, 5), (190, 140, 40), (250, 215, 110), (255, 250, 215)), "morte": ((0, 0, 0), (25, 45, 40), (70, 110, 95), (140, 180, 155), (215, 235, 205)),
         "vida": ((0, 0, 0), (90, 25, 45), (205, 85, 95), (255, 165, 140), (255, 235, 200)), "mente": ((0, 0, 0), (70, 0, 65), (180, 25, 140), (245, 95, 190), (255, 205, 235)),
         "portal": ((0, 0, 0), (20, 15, 100), (60, 60, 205), (120, 140, 255), (220, 230, 255)), "tempo": ((0, 0, 0), (60, 45, 25), (150, 115, 60), (220, 185, 115), (255, 240, 200)),
         "visão": ((0, 0, 0), (0, 50, 75), (30, 130, 165), (120, 210, 225), (235, 255, 255)), "escudo": ((0, 0, 0), (20, 45, 85), (65, 115, 175), (145, 190, 230), (235, 245, 255)),
         "força": ((0, 0, 0), (55, 20, 100), (125, 75, 215), (185, 150, 255), (240, 230, 255)), "mudança": ((0, 0, 0), (75, 45, 0), (180, 115, 10), (240, 180, 60), (255, 235, 170)),
         "miragem": None}
DESENHOS = {"frio": frio, "raio": raio, "ácido": acido, "veneno": veneno, "água": agua, "pedra": pedra, "vento": vento, "raiz": raiz, "sagrado": sagrado, "morte": morte, "vida": vida, "mente": mente,
            "portal": portal, "tempo": tempo, "visão": visao, "escudo": escudo, "força": forca}


def pintar(campo, cores):
    passos = np.linspace(0, 1, len(cores))
    return np.stack([np.interp(campo, passos, [c[k] for c in cores]) for k in range(3)], 2)


def deslocar(m, dx, dy):
    """amostra bilinear de m em (x - dx, y - dy); dx e dy podem ser campos"""
    h, w = m.shape
    yy, xx = np.mgrid[:h, :w].astype(float)
    x, y = (xx - dx).clip(0, w - 1.001), (yy - dy).clip(0, h - 1.001)
    x0, y0 = x.astype(int), y.astype(int)
    fx, fy = x - x0, y - y0
    return (m[y0, x0] * (1 - fx) + m[y0, x0 + 1] * fx) * (1 - fy) + (m[y0 + 1, x0] * (1 - fx) + m[y0 + 1, x0 + 1] * fx) * fy


def bafo(luz, i, alto, balanco, sentido=1):
    """a luz do brilho se arrasta para cima (1) ou para baixo (-1) com turbulencia, como o fogo"""
    yy, xx = np.mgrid[:LADO, :LADO]
    L, out = R.shape[0], np.zeros_like(luz)
    corre = i % VOLTA * L // VOLTA
    n = R[(yy * 2 + sentido * corre) % L, (xx + 31) % L] - 0.5
    for s in range(0, alto, 2):
        k = s / alto
        lado = (xx + np.round(n * 2 * balanco * (0.4 + 2 * k)).astype(int)).clip(0, LADO - 1)
        out = np.maximum(out, luz[(yy + sentido * s).clip(0, LADO - 1), lado] * (1 - k) ** 0.8)
    return (out * 1.7 * R[(yy * 2 + sentido * corre) % L, (xx * 2) % L] ** 0.9).clip(0, 1)


def organico(campo, i, balanco=2.2):
    """tira a cara de regua: o traco ondula e a luz falha em manchas que correm; fecha a volta em 12 quadros"""
    yy, xx = np.mgrid[:LADO, :LADO]
    L = R.shape[0]
    c = i % VOLTA * L // VOLTA
    torto = deslocar(campo, (R[(yy + c) % L, xx % L] - 0.5) * 2 * balanco, (R[(yy + 40) % L, (xx + c) % L] - 0.5) * 2 * balanco)
    return torto * (0.55 + 0.75 * R[(2 * yy - c) % L, (2 * xx + 17) % L])


def miragem(luz, f):
    """copias do proprio brilho, uma de cada cor, escorregam para os lados e voltam"""
    out = np.zeros((*luz.shape, 3))
    for k, cor in enumerate(((255, 90, 120), (90, 255, 170), (110, 130, 255))):
        a = TAU * (f + k / 3)
        out += (deslocar(luz, 19 * cos(a), 7 * sin(a)) * 0.62)[..., None] * np.array(cor, float)
    return out


def mudanca(luz, f, cx, cy):
    """o contorno do brilho se desprende em ondas e se deforma ate sumir"""
    yy, xx = np.mgrid[:LADO, :LADO].astype(float)
    a = np.arctan2(yy - cy, xx - cx)
    out = np.zeros_like(luz)
    for k in range(3):
        v = (f + k / 3) % 1
        z = 1.15 + 0.95 * v + 0.13 * v * np.sin(3 * a + TAU * f + k * 2) + 0.1 * v * np.sin(5 * a - TAU * f)
        m = deslocar(luz, (xx - cx) * (1 - 1 / z), (yy - cy) * (1 - 1 / z))
        out = np.maximum(out, np.exp(-((m - 0.42) / 0.07) ** 2) * sin(pi * v) ** 0.7)
    return out * 0.8


def macio(luz):
    return np.asarray(Image.fromarray((luz * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(float) / 255


# quanto o traco ondula, em pontos (o padrao e 1.6); bafo: comprimento, balanco, para onde vai, quanto aparece
BALANCO = {"raio": 0.4, "pedra": 0.5, "vento": 2.5, "morte": 2.6, "sagrado": 1}
BAFO = {"frio": (30, 5, -1, 0.55), "ácido": (40, 2, -1, 0.75), "veneno": (40, 7, 1, 0.6), "morte": (34, 8, -1, 0.45), "pedra": (26, 3, -1, 0.5), "raiz": (18, 4, 1, 0.4)}


def desenhar(brilho, elemento):
    """os quadros por cima, um por quadro do brilho da escola"""
    fs, ciclos = brilho
    A = LADO // 2
    luzes = np.zeros((len(fs), LADO, LADO))
    for i, (q, x, y) in enumerate(fs):
        h, w = q.shape[:2]
        y0, x0 = A - y, A - x
        a, b = max(0, y0), max(0, x0)
        c = q.max(2)[a - y0:, b - x0:][:LADO - a, :LADO - b] / 255
        luzes[i, a:a + c.shape[0], b:b + c.shape[1]] = c
    luzes = np.where(luzes > 0.12, luzes, 0)
    meio = luzes[ciclos[1]].mean(0)
    yy, xx = np.mgrid[:LADO, :LADO]
    cx, cy = (meio * xx).sum() / meio.sum(), (meio * yy).sum() / meio.sum()
    raio_ = float(np.clip(1.5 * ((meio * ((xx - cx) ** 2 + (yy - cy) ** 2)).sum() / meio.sum()) ** 0.5, 20, 34))
    soma = luzes.sum((1, 2))
    forcas = np.clip(soma / np.median(soma[ciclos[1]]), 0, 1) ** 0.5
    forcas[ciclos[1]] = 1  # no ciclo que repete a forca nao treme
    abre, fecha = ciclos[0], ciclos[2]
    for n, k in enumerate(abre):
        forcas[k] = min(forcas[k], (n + 1) / len(abre)) if len(abre) > 1 else forcas[k]
    for n, k in enumerate(fecha):
        forcas[k] = min(forcas[k], 1 - n / len(fecha)) if len(fecha) > 1 else forcas[k]
    out = []
    for i in range(len(fs)):
        f, luz = (i % VOLTA) / VOLTA, luzes[i]
        if elemento == "miragem":
            cor = miragem(luz, f)
        elif elemento == "mudança":
            cor = pintar(organico(mudanca(macio(luz), f, cx, cy), i, 1.2), CORES[elemento])
        else:
            t = Tela(cx, cy)
            DESENHOS[elemento](t, f, raio_ * (0.6 + 0.4 * forcas[i]))
            campo = organico(t.luz(), i, BALANCO.get(elemento, 1.6))
            if elemento in BAFO:
                alto, balanco, sentido, quanto = BAFO[elemento]
                campo = np.maximum(campo, quanto * bafo(luz, i, alto, balanco, sentido))
            cor = pintar(campo.clip(0, 1), CORES[elemento])
        cor = cor * (forcas[i] * (1 - 0.8 * luz.clip(0, 1)))[..., None]
        vivo = np.argwhere(cor.max(2) > 6)
        (a, b), (c, d) = (vivo.min(0), vivo.max(0) + 1) if len(vivo) else ((A, A), (A + 1, A + 1))
        out.append((cor[a:c, b:d], int(A - b), int(A - a)))
    return out, ciclos
