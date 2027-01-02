#!/usr/bin/env python3
"""olhos_dos_seis.py - P369 e P415: os olhos acesos dos seis, da Caelar e do Sarevok recrutavel, no corpo em jogo e no boneco do inventario.

O jogo pinta o corpo por faixas (pele, cabelo, roupa) e escurece com a hora do dia; os numeros 2 e 3 da paleta ficam de fora das duas coisas
(CVidPalette::RealizeRange). O olho pintado com o numero 2 sai sempre na cor dele, tambem a noite: por isso parece aceso.
Cada um ganha um corpo SO dele (copia do que ja usa), entao ninguem mais do mundo tem os olhos.
  olhos_dos_seis.py folha JOGO PASTA      folhas para olhar, nada instalado
  olhos_dos_seis.py contar JOGO           quantos quadros de frente, de pe, ficaram com e sem olho; 0 = menos de 10% sem em cada pessoa (~20 s). Quem cai fecha os olhos
  olhos_dos_seis.py gerar JOGO --mod PASTA   grava PASTA/olhos (corpos, bonecos, .ini e a tabela das maos): o que o componente 2700 instala. Sai dos arquivos do jogo: nunca vai ao git
  olhos_dos_seis.py conferir JOGO         depois de instalar: 0 = as seis fichas e as criaturas do MUNDO com o corpo proprio, os 32 bonecos com olhos, e mais ninguem com esses corpos
Desde 02/01/2027 (P415) o meio do olho e a cor misturada meio a meio com branco, e a cor pura vai em cruz em volta dele: so o ponto da cor ficava apagado ao lado do retrato da Caelar.
A cor chega pela biblioteca olhos/olhos.c, que o lancador poe no jogo com o 2700; sem ela o olho sai preto.
"""
import argparse
import math
import shutil
import struct
import sys
import zlib
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cabecas  # noqa: E402
import gerar_corpos as gc  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

ACESO, HALO = 2, 3  # numeros da paleta que o motor nao repinta: o meio do olho, quase branco, e a cor da pessoa em volta (P415)
# ficha: (quem, corpo 1 a 3, corpo 4, figura, elmos do conjunto, raio da cabeca, cor dos olhos na biografia)
SEIS = {
    "OBBLADE": ("Rafael", "CEMT", "CEMT", "CEMT", "WQM", 4.4, (90, 190, 255)),
    "OCTOTEMI": ("Elowen", "CEFB", "CEFC", "CEFC", "WQM", 4.2, (70, 255, 90)),
    "ODSHADOW": ("Valkyrja", "ZGFT", "ZGFT", "CGFT", "WFS", 5.0, (190, 100, 255)),
    "OEPRIEST": ("Astrid", "CDFB", "CDFC", "CDFC", "WQS", 4.6, (255, 200, 40)),
    "OFSORCER": ("Kaira", "CIFB", "CIFC", "CIFC", "WQS", 4.4, (235, 245, 255)),
    "OGBERSER": ("Bodil", "ZHFB", "ZHFF", "COFF", "WHN", 5.3, (255, 40, 30)),
}
# P415: quem o jogo desenha de olhos acesos no retrato e tem corpo de gente; a cor e a do retrato (CAELARL, SAREVOKL)
MUNDO = {
    "CAELAR": ("Caelar", "CHFB", "CHFF", "CHFF", "WQN", 4.4, (80, 205, 255)),
    "SAREVOK": ("Sarevok", "CHMB", "CHMF", "CHMF", "WQL", 4.6, (255, 170, 40)),
}
CRIATURAS = {"CAELAR": ("bdcaelar", "bdcaela2", "bdcaela3", "bdcccae"), "SAREVOK": ("sarevok", "ohb2sarv")}  # as fichas .cre de cada um; o Sarevok de armadura (0x6404) tem desenho proprio
TODOS = {**SEIS, **MUNDO}
# P415: os outros do mundo com o olho INTEIRO aceso no retrato (iris de cor e olho cego ficam fora), achados nos 1691 retratos diferentes das criaturas de corpo de gente (02/01/2027).
# Ninguem abre a mochila deles: so o corpo no mapa. Um desenho por tipo de corpo; a cor vem do numero, pela biblioteca
TIPOS = {  # molde: como no SEIS, sem figura da mochila; a cor aqui so serve a folha
    0x6200: ("mago humano", "CHMW", "CHMW", None, "WQL", 4.6, (70, 215, 255)), 0x6201: ("mago elfo", "CEMW", "CEMW", None, "WQM", 4.4, (70, 215, 255)),
    0x6204: ("mago gnomo", "ZGMW", "ZGMW", None, "WGS", 5.0, (70, 215, 255)), 0x6211: ("maga elfa", "CEFW", "CEFW", None, "WQM", 4.2, (70, 215, 255)),
    0x6300: ("ladrao humano", "CHMT", "CHMT", None, "WQL", 4.6, (70, 215, 255)), 0x6000: ("clerigo humano", "CHMB", "CHMC", None, "WQL", 4.6, (70, 215, 255)),
}
OUTROS = {  # numero: (quem, molde, cor no retrato, retrato, fichas)
    0x6280: ("Errard", 0x6200, (150, 225, 255), "sarmag01", ("sarmag01",)),
    0x62A0: ("magos de capuz", 0x6200, (70, 215, 255), "s9wizm4", ("amcst04", "bdcruw44", "bdguar58", "elders", "jamage2", "rethug02", "valmag02")),
    0x63E0: ("aprendiz de capuz", 0x6300, (70, 215, 255), "s9wizm4", ("arntra03",)),
    0x62C0: ("Vellin Dahn e Gul Dukim", 0x6200, (70, 225, 205), "tanwiz1 ohngduke", ("tanwiz1", "ohngduke")),
    0x6281: ("Narcillicus", 0x6201, (200, 240, 50), "narcil", ("narcil",)),
    0x62A1: ("Raevilin Strathi", 0x6201, (160, 245, 70), "udtrap02", ("udtrap02",)),
    0x62C1: ("torturadores drow", 0x6201, (255, 70, 35), "s9drwm15", ("dadrow2", "dadrow9")),
    0x6284: ("Elwood", 0x6204, (255, 165, 40), "bdcrus13", ("bdcrus13",)),
    0x62F1: ("Cythandria", 0x6211, (70, 225, 215), "cythan", ("cythan",)),
    0x60E0: ("Guarda Fenix", 0x6000, (255, 95, 30), "pheogurd", ("pheogurd",)),
    0x61B0: ("Xei Win Toh", 0x6110, (255, 60, 45), "s9demm3", ("gorwom06",)),
    0x61A0: ("Piergeiron", 0x6100, (255, 230, 130), "s9impm3", ("sahimp06",)),
}
PURO = {0x60E0}  # o corpo do Guarda Fenix ja brilha em laranja claro: o meio quase branco some no rosto, e nele o olho e todo da cor pura (visto em jogo, 02/01/2027)
DESENHOS = {**TODOS, **TIPOS}
RETRATOS = {r[:-1] if r[-1] in "sml" else r for x in OUTROS.values() for r in x[3].split()} | {"caelar", "sarevok"}
# numero do corpo de cada um: o motor tira dele a classe (0x0f00: 0 clerigo, 1 guerreiro, 2 mago, 3 ladrao), o sexo (0x10) e a raca (0x0f); so o 0xE0 e nosso. Os mesmos em olhos.c
NUMERO = {"OBBLADE": 0x63E1, "OCTOTEMI": 0x60F1, "ODSHADOW": 0x63F4, "OEPRIEST": 0x60F2, "OFSORCER": 0x62F3, "OGBERSER": 0x61F5, "CAELAR": 0x61F0, "SAREVOK": 0x61E0}
MOLDE = {"OBBLADE": 0x6301, "OCTOTEMI": 0x6011, "ODSHADOW": 0x6314, "OEPRIEST": 0x6012, "OFSORCER": 0x6213, "OGBERSER": 0x6115, "CAELAR": 0x6110, "SAREVOK": 0x6100}  # o corpo que cada um usa; o 0x5301 do Rafael e o 0x6301 tem os mesmos desenhos
# os olhos na figura da mochila, marcados a mao: (colunas do olho esquerdo, do direito, linha) a partir do ponto de apoio da figura; [armaduras 1 a 3, armadura 4]
FIGURA = {"OBBLADE": (((58, 59), (63, 64), 34), ((59, 60), (64, 65), 33)), "OCTOTEMI": (((59, 60), (63, 64), 33),) * 2, "ODSHADOW": (((57, 58), (63, 64), 44),) * 2,
          "OEPRIEST": (((57, 58), (63, 64), 44),) * 2, "OFSORCER": (((57, 58), (62, 63), 44),) * 2, "OGBERSER": (((55, 56), (61, 62), 27),) * 2,
          "CAELAR": (((57, 58), (61, 62), 27),) * 2, "SAREVOK": (((57, 58), (61, 62), 27),) * 2}
OLHO = (.38, .86, .12)
PELE = range(4 + 12 * cabecas.PELE, 16 + 12 * cabecas.PELE)


def no_plano(direcao, raio, giro, abre=OLHO[0]):
    """[(x, y)] dos olhos que a camera ve, com o centro da cabeca em (0, 0); a mesma conta de cabecas.desenho"""
    a, g = math.radians(22.5 * direcao), math.radians(giro)
    sa, ca, sc, cc = math.sin(a), math.cos(a), math.sin(cabecas.CAMERA), math.cos(cabecas.CAMERA)
    out = []
    for lado in (-1, 1):
        x, y, z = lado * abre, OLHO[1], OLHO[2]
        if x * sa * cc + y * ca * cc + z * sc < .25:  # do outro lado da cabeca
            continue
        u, v = x * ca - y * sa, -x * sa * sc - y * ca * sc + z * cc
        u, v = u * math.cos(g) + v * math.sin(g), -u * math.sin(g) + v * math.cos(g)
        out.append((u * raio, -v * raio))
    return out


def com_halo(m, postos):
    """a cor em cruz em volta de cada ponto do olho, so por cima do corpo; entre dois olhos juntos nao, que viraria uma viseira"""
    m, olhos = m.copy(), set(postos)
    for x, y in postos:
        for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            a, b = x + dx, y + dy
            junto = dx and any((x + k * dx, y + j) in olhos for k in (2, 3) for j in (-1, 0, 1))
            if not junto and 0 <= b < m.shape[0] and 0 <= a < m.shape[1] and m[b, a] > HALO:
                m[b, a] = HALO
    return m


def na_paleta(pal, cor, puro=False):
    """a paleta com as duas cores do olho, na ordem do arquivo (azul, verde, vermelho, 0). puro: sem clarear o meio (os de PURO)"""
    meio = list(cor) if puro else [(c + 255) // 2 for c in cor]
    return pal[:4 * ACESO] + bytes((*meio[::-1], 0, *cor[::-1], 0)) + pal[4 * HALO + 4:]


def acende(quadro, elmo, direcao, raio):
    """(quadro com os olhos, quantos). O elmo do jogo diz onde a cabeca esta; quem esta caido fica de olho fechado"""
    m, cx, cy = quadro
    onde = gc.lugar_da_cabeca(elmo) if m.size > 4 else None
    if not onde:
        return quadro, 0
    hx, hy, _ = onde
    yy, xx = np.nonzero(m > 3)
    if abs(math.degrees(math.atan2(hx - (xx.mean() - cx), yy.mean() - cy - hy))) >= 50:
        return quadro, 0
    pele = (m >= PELE[0]) & (m <= PELE[-1])
    alvo = [(x + hx + cx, y + hy + cy) for x, y in no_plano(direcao, raio, 0, OLHO[0] if raio >= 5 else .3)]
    postos = []
    py, px = np.nonzero(m == PELE[-1])  # cabeca das racas novas: o olho ja vem desenhado, no tom mais escuro da pele
    for x, y in alvo:
        longe = np.hypot(px - x, (py - y) * .8)
        certo = [i for i in np.argsort(longe) if longe[i] <= 3 and all(abs(px[i] - a) > 1 for a, _ in postos)] if raio >= 5 else []
        if certo:
            postos.append((int(px[certo[0]]), int(py[certo[0]])))
    if not postos:
        for x, y in alvo:
            linhas = []
            for c in sorted(range(round(x) - 1, round(x) + 2), key=lambda c: abs(c - x)):  # noqa: B023
                if not 0 <= c < m.shape[1]:
                    continue
                de, ate = max(0, round(y - raio)), min(m.shape[0], round(y + 1.8 * raio))
                topo = next((k for k in range(de, ate) if pele[k, c] and pele[k:k + 3, c].sum() >= 2), None)
                if topo is not None and all(abs(c - a) > 1 for a, _ in linhas + postos):
                    linhas.append((c, topo + (pele[topo:topo + 4, c].sum() >= 3)))
                    break
            postos += linhas
        if len(postos) == 2:  # os dois na mesma altura
            baixo = max(k for _, k in postos)
            postos = [(c, baixo if m[baixo, c] > 3 else k) for c, k in postos]
    if not postos:
        return quadro, 0
    m = m.copy()
    for x, y in postos:
        m[y, x] = ACESO
    return (com_halo(m, postos), cx, cy), len(postos)


def limpa(m):
    """o original ja usa o 2 (e pode usar o 3) em quadro vazio de um ponto e em raros pontos soltos: sem isto acenderiam"""
    nosso = (m == ACESO) | (m == HALO)
    if m.size <= 4:
        return np.where(nosso, 0, m).astype(np.uint8)
    if not nosso.any():
        return m
    m = m.copy()
    for y, x in zip(*np.nonzero(nosso)):
        perto = [v for v in m[max(0, y - 1):y + 2, max(0, x - 1):x + 2].ravel() if v > 3]
        m[y, x] = max(set(perto), key=perto.count) if perto else 0
    return m


def corpo(l, ficha, nivel, resto):
    """(quadros com olhos, ciclos, paleta com a cor deles, [olhos por quadro], direcoes)"""
    _, base, alto, _, conjunto, raio, cor = DESENHOS[ficha]
    qs, cic, pal, _ = gc.le_quadros(l.ler(f"{alto if nivel == 4 else base}{nivel}{resto}", "bam"))
    es, ce, _, _ = gc.le_quadros(l.ler(f"{conjunto}H0{gc.mov_do_elmo(resto)}", "bam"))
    qs = [(limpa(m), cx, cy) for m, cx, cy in qs]
    dirs, elmo = gc.direcoes(cic), gc.par_do_elmo(cic, ce)
    feitos = [acende(q, es[elmo[i]], dirs[i], raio) if i in elmo else (q, 0) for i, q in enumerate(qs)]
    pal = na_paleta(pal, cor)
    return [q for q, _ in feitos], cic, pal, [n for _, n in feitos], dirs


def movimentos(l, ficha, nivel):
    pre = (DESENHOS[ficha][2] if nivel == 4 else DESENHOS[ficha][1]).lower() + str(nivel)
    return sorted(x[5:].upper() for x in l.nomes("bam") if x.lower().startswith(pre) and not x.lower().endswith("inv"))


def figura(l, ficha, nivel):
    """(quadros, ciclos, paleta) do boneco da mochila com os olhos"""
    qs, cic, pal, _ = gc.le_quadros(l.ler(f"{DESENHOS[ficha][3]}{nivel}INV", "bam"))
    qs = [(limpa(m).copy(), cx, cy) for m, cx, cy in qs]
    esq, dir_, linha = FIGURA[ficha][nivel == 4]
    m, cx, cy = qs[cic[0][0]]  # o ciclo tem o alto e a parte de baixo do corpo; a cabeca esta no primeiro
    for x in esq + dir_:
        if m[linha + cy, x + cx] < 4:
            raise SystemExit(f"{ficha} {nivel}: o olho caiu fora do rosto")
        m[linha + cy, x + cx] = ACESO
    qs[cic[0][0]] = com_halo(m, [(x + cx, linha + cy) for x in esq + dir_]), cx, cy
    return qs, cic, na_paleta(pal, DESENHOS[ficha][6])


def novo_nome(ficha):
    """tres letras; a quarta e a da armadura, e o motor a troca tambem no nome da figura da mochila"""
    return f"UO{"123456789ABCDE"[list(DESENHOS).index(ficha)]}"


def dono(molde):
    """o nome do desenho de olhos acesos do corpo `molde`: o da Caelar e o do Sarevok servem a quem tem o corpo deles"""
    return novo_nome(molde if molde in TIPOS else next(f for f in MUNDO if MOLDE[f] == molde))


def aperta(b):
    return b"BAMCV1  " + struct.pack("<I", len(b)) + zlib.compress(b, 9)


def _corpo_pronto(x):
    jogo, ficha, nivel, saida = x
    l = Leitor(jogo)
    for resto in movimentos(l, ficha, nivel):
        q, c, p, _, _ = corpo(l, ficha, nivel, resto)
        (saida / f"{novo_nome(ficha)}B{nivel}{resto}.bam".lower()).write_bytes(aperta(gc.grava_bam(q, c, p)))
    if not DESENHOS[ficha][3]:
        return
    q, c, p = figura(l, ficha, nivel)
    (saida / f"{novo_nome(ficha)}B{nivel}INV.bam".lower()).write_bytes(aperta(gc.grava_bam(q, c, p)))


def gerar(jogo, mod):
    import gerar_aparencias as g  # noqa: PLC0415
    from concurrent.futures import ProcessPoolExecutor  # noqa: PLC0415
    l, saida = Leitor(jogo), Path(mod) / "olhos"
    shutil.rmtree(saida, ignore_errors=True)
    saida.mkdir(parents=True)
    with ProcessPoolExecutor(4) as p:
        list(p.map(_corpo_pronto, [(jogo, f, n, saida) for f in DESENHOS for n in (1, 2, 3, 4)]))
    f = g.Fonte(jogo, corpos=False)
    for ficha in TODOS:
        n = novo_nome(ficha)
        t = g.troca(f.ini(MOLDE[ficha]), resref=n + "B", resref_paperdoll=n + "B", resref_armor_base="B", resref_armor_specific="B")
        (saida / f"{NUMERO[ficha]:04x}.ini").write_text(f"// {DESENHOS[ficha][0]}, com os olhos acesos (olhos_dos_seis.py)\n" + t.split("\n", 1)[1], encoding="latin1")
    for n, (quem, molde, *_) in OUTROS.items():
        t = g.troca(f.ini(molde), resref=dono(molde) + "B", resref_armor_base="B", resref_armor_specific="B")
        (saida / f"{n:04x}.ini").write_text(f"// {quem}, com os olhos acesos (olhos_dos_seis.py)\n" + t.split("\n", 1)[1], encoding="latin1")
    maos = next((x for x in (Path(jogo) / "override").iterdir() if x.name.lower() == "uvmaos.bin"), None)
    if maos:  # onde fica a mao em cada corpo (gestos.py): o corpo novo tem a do antigo
        b = maos.read_bytes()
        t = {b[i:i + 8].rstrip(b"\0").decode(): b[i + 8:i + 104] for i in range(0, len(b), 104)}
        t = {k: v for k, v in t.items() if not k.startswith("UO")}
        for ficha, x in DESENHOS.items():
            for nivel in (1, 2, 3, 4):
                if v := t.get(f"{x[2] if nivel == 4 else x[1]}{nivel}"):
                    t[f"{novo_nome(ficha)}B{nivel}"] = v
        (saida / "uvmaos.bin").write_bytes(b"".join(k.encode().ljust(8, b"\0") + v for k, v in sorted(t.items())))
    n = sum(1 for _ in saida.glob("*.bam"))
    print(f"{n} desenhos, {sum(x.stat().st_size for x in saida.iterdir()) / 1e6:.1f} MB em {saida}")
    return int(n != sum(len(movimentos(l, x, k)) + bool(DESENHOS[x][3]) for x in DESENHOS for k in (1, 2, 3, 4)))


def retrato(d, onde):
    """o nome do retrato da ficha, sem a letra do tamanho"""
    r = d[onde:onde + 8].split(b"\0")[0].decode("latin1").lower()
    return r[:-1] if r[-1:] in ("s", "m", "l") else r


# outra pessoa com o retrato emprestado: o olho aceso nao e dela. Trocar o retrato e da versao 2 (Rafael, 25/12/2026, P99); aqui so nao conta como falta
EMPRESTADO = {"61mandal": "Mandal Graye, do Icewind Dale 2, aparece com o retrato da Caelar"}


def conferir(jogo):
    """[o que falta]"""
    l, ruim = Leitor(jogo), []
    for ficha in TODOS:
        if ficha in SEIS:
            x = next((x for x in (Path(jogo) / "characters").iterdir() if x.name.upper() == ficha + ".CHR"), None)
            b = x.read_bytes() if x else b""
            fichas = {ficha: struct.unpack_from("<I", b, struct.unpack_from("<I", b, 0x28)[0] + 0x28)[0] if b else 0}
        else:
            fichas = {c: struct.unpack_from("<I", l.ler(c, "cre") or bytes(0x2C), 0x28)[0] for c in CRIATURAS[ficha]}
        ruim += [f"{TODOS[ficha][0]}: a ficha {c} usa o corpo {n:#x}, e nao {NUMERO[ficha]:#x}" for c, n in fichas.items() if n != NUMERO[ficha]]
        for nivel in (1, 2, 3, 4):
            for resto, minimo in (("INV", 4), ("G1", 1), ("A1", 1)):
                d = l.ler(f"{novo_nome(ficha)}B{nivel}{resto}", "bam")
                qs = gc.le_quadros(d)[0] if d else []
                if sum(int((m == ACESO).sum()) for m, _, _ in qs) < minimo:
                    ruim.append(f"{TODOS[ficha][0]}: {resto} da armadura {nivel} sem olhos")
                elif sum(int((m == HALO).sum()) for m, _, _ in qs) < minimo:
                    ruim.append(f"{TODOS[ficha][0]}: {resto} da armadura {nivel} com o olho de antes, sem o halo (P415)")
    for molde, x in TIPOS.items():
        for nivel in (1, 2, 3, 4):
            for resto in ("G1", "A1"):
                d = l.ler(f"{novo_nome(molde)}B{nivel}{resto}", "bam")
                if not d or not any((m == ACESO).any() and (m == HALO).any() for m, _, _ in gc.le_quadros(d)[0]):
                    ruim.append(f"{x[0]}: {resto} da armadura {nivel} sem olhos")
    de_quem = {c: NUMERO[f] for f, x in CRIATURAS.items() for c in x} | {c: n for n, x in OUTROS.items() for c in x[4]}
    nossos = {*NUMERO.values(), *OUTROS}
    for c in l.nomes("cre"):
        d = l.ler(c, "cre")
        if not d or len(d) < 0x44:
            continue
        n, quer = struct.unpack_from("<I", d, 0x28)[0], de_quem.pop(c.lower(), None)
        if quer and n != quer:
            ruim += [f"{c}: usa o corpo {n:#x}, e nao {quer:#x}"] * (quer in OUTROS)
        elif not quer and n in nossos:
            ruim.append(f"{c}: criatura do mundo com o corpo de olhos acesos de outra pessoa")
        elif not quer and c.lower() not in EMPRESTADO and 0x5000 <= n < 0x6400 and {retrato(d, 0x34), retrato(d, 0x3C)} & RETRATOS:
            ruim.append(f"{c}: o retrato tem os olhos acesos, e o corpo {n:#x} nao")
    ruim += [f"{c}: falta a criatura" for c in de_quem]
    return ruim


def pinta(m, pal):
    """cinza em tudo, menos nos olhos: a cor de verdade do corpo so o jogo sabe"""
    p = np.frombuffer(pal, np.uint8).reshape(256, 4)[:, [2, 1, 0]].copy()
    fica = p[[ACESO, HALO]].copy()
    p[:] = (p @ np.array([.3, .59, .11]) * .75)[:, None].astype(np.uint8)
    p[[ACESO, HALO]] = fica
    return Image.fromarray(np.dstack([p[m], np.where(m > 1, 255, 0).astype(np.uint8)]), "RGBA")


def folha(l, pasta):
    """cabeca de perto, cinco direcoes, varios quadros de cada movimento"""
    pasta.mkdir(parents=True, exist_ok=True)
    casos = [("G1", 9, 0), ("G1", 9, 6), ("G11", 0, 0), ("G11", 0, 5), ("G12", 18, 0), ("A1", 0, 2), ("A1", 0, 7), ("CA", 0, 5), ("SA", 0, 3)]
    for ficha in DESENHOS:
        tela = Image.new("RGB", (5 * 130, len(casos) * 104), (60, 70, 80))
        elmos = DESENHOS[ficha][4]
        for y, (resto, c0, q0) in enumerate(casos):
            qs, cic, pal, _, _ = corpo(l, ficha, 2, resto)
            es, ce, _, _ = gc.le_quadros(l.ler(f"{elmos}H0{gc.mov_do_elmo(resto)}", "bam"))
            for d in range(5):
                if c0 + d >= len(cic) or len(cic[c0 + d]) <= q0:
                    continue
                (m, cx, cy), onde = qs[cic[c0 + d][q0]], gc.lugar_da_cabeca(es[ce[c0 + d][q0]])
                if onde and m.size > 4:
                    x, z = round(onde[0] + cx), round(onde[1] + cy)
                    im = pinta(m, pal).crop((x - 8, z - 4, x + 8, z + 9)).resize((128, 104), 0)
                    tela.paste(im, (d * 130, y * 104), im)
        tela.save(pasta / f"{DESENHOS[ficha][0]}.png")


def caido(quadro, resto):
    """deitado: mais largo que alto (morto, dormindo, levantando)"""
    yy, xx = np.nonzero(quadro[0] > 3)
    return resto.startswith("G1") and (len(xx) < 60 or np.ptp(xx) > .85 * np.ptp(yy))


def contar(l):
    ruim = 0
    for ficha, x in DESENHOS.items():
        com, sem, onde = 0, 0, {}
        for nivel in (1, 2, 3, 4):
            for resto in movimentos(l, ficha, nivel):
                qs, cic, _, n, dirs = corpo(l, ficha, nivel, resto)
                for q in {q for c in cic for q in c}:
                    if dirs.get(q, 9) <= 2 and qs[q][0].size > 4 and not caido(qs[q], resto):
                        com, sem = com + (n[q] > 0), sem + (n[q] == 0)
                        if not n[q]:
                            onde[resto] = onde.get(resto, 0) + 1
        print(f"{x[0]}: {com} quadros de frente com olho, {sem} sem ({100 * sem / max(1, com + sem):.1f}%) {onde}", flush=True)
        ruim += sem * 10 > com + sem
    return int(ruim > 0)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("modo", choices=("folha", "contar", "gerar", "conferir"))
    ap.add_argument("jogo", type=Path)
    ap.add_argument("pasta", type=Path, nargs="?")
    ap.add_argument("--mod", type=Path)
    a = ap.parse_args(argv)
    if a.modo == "gerar":
        return gerar(a.jogo, a.mod)
    if a.modo == "conferir":
        ruim = conferir(a.jogo)
        print(*ruim, f"{len(ruim)} falta(s)", sep="\n")
        return int(bool(ruim))
    l = Leitor(a.jogo)
    return folha(l, a.pasta) if a.modo == "folha" else contar(l)


if __name__ == "__main__":
    sys.exit(main())
