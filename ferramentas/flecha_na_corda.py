#!/usr/bin/env python3
"""flecha_na_corda.py - P117 com P105 da EET: ao mirar com o arco, a flecha aparece na corda? Mede e, com --saida, desenha (nunca escreve no jogo)

O arco dos jogos comprados é só a vara: não há flecha nem corda no desenho. O arquivo do arco (WQLBWSA e irmãos) é o lugar de pôr a flecha.
A mira são as posições 5, 6 e 7 do movimento SA; na 8 a mão já soltou. A flecha vai da mão que puxa (ponto fixo em volta do centro do elmo, medido
nos magos, que só mostram pele na mão e no rosto) até 3 pontos além do punho do arco. De lado e de costas, o que o tronco cobre não é desenhado.
Uso: python3 flecha_na_corda.py JOGO [--ferramentas PASTA] [--so WQL,WOL] [--saida PASTA] [--ver WQL]
  --saida  grava ???BWSA.BAM e ???BSSA.BAM com a flecha (pasta fora do jogo; roda de novo sem dobrar a flecha)
  --ver    desenha em texto a posição 6 das 9 direções, corpo e arco, já com a flecha
Saída 0 = todo quadro de mira tem flecha (ou ela fica atrás do corpo); 1 = falta; 2 = não deu para ler ou pasta proibida.
A posição 4 fica sem flecha de propósito: o arco ainda está 10 a 13 pontos acima da mira e a mão não chegou à corda (medido em 25/12/2026).
NÃO prova: nada em jogo. As cores são as do arco (haste clara, contorno escuro embaixo) e do metal (ponta e penas): quem pinta é o item.
Corpos antigos do BG1 (WPL, WPM, WPS): 8 direções em dois arquivos (SA e SAE), mira da posição 3 à 8, tabela da mão própria (MAO_ANTIGA, medida nos magos de manto em 25/12/2026).
"""
import argparse
import sys
from pathlib import Path

import numpy as np

MIRA = (5, 6, 7)
# da mão que puxa ao centro do elmo, direção a direção (sul, pelo oeste, até o norte), na escala do humano
MAO = ((-5, 6), (-4, 6), (-3, 5), (-1, 4), (1, 4), (2, 3), (4, 3), (4, 3), (6, 3))
# corpos antigos: sul, sudoeste, oeste, noroeste, norte (SA) e nordeste, leste, sudeste (SAE); de costas da 1 à 4
_ALTO = ((-8, 7), (1, 6), (3, 7), (6, 7), (6, 8), (4, 10), (-2, 14), (-7, 10))
MAO_ANTIGA = {"WPL": _ALTO, "WPM": _ALTO, "WPS": ((-3, 5), (1, 4), (3, 5), (4, 5), (3, 5), (2, 9), (-2, 10), (-4, 7))}
CORPO_ANTIGO = {"WPL": "WHM24", "WPM": "WEM24", "WPS": "WDM24"}
MIRA_ANTIGA, FRENTE_ANTIGA, DIRECOES_ANTIGAS = tuple(range(3, 9)), (0, 5, 6, 7), {"": (0, 1, 2, 3, 4), "E": (5, 6, 7)}
CORPO = {"WQL": "CHMB1", "WQN": "CHFB2", "WQM": "CEMB1", "WQS": "CDMB1"}
ALEM, TRONCO, COBRE = 3, 9, 0.6
# tons das faixas que o item pinta: couro 52 (claro) a 63 (escuro), metal 4 (claro) a 15
HASTE, CONTORNO, PONTA, PENA = 52, 63, 4, 5
VELHA = (54,)  # a haste de 1 ponto de 24/12, quase da cor do chão: conta como falta e é trocada


def punho(q):
    """o meio do punho do arco: as cores que não são da vara (couro) nem do metal"""
    m, cx, cy = q
    y, x = np.nonzero(((m > 1) & (m < 4)) | ((m > 63) & (m < 76)) | (m >= 88))
    return (float(x.mean() - cx), float(y.mean() - cy)) if len(x) else None


def centro(q):
    m, cx, cy = q
    y, x = np.nonzero(m > 1)
    return (float((x.min() + x.max()) / 2 - cx), float((y.min() + y.max()) / 2 - cy)) if len(x) else None


def reta(a, b):
    """os pontos inteiros de a até b, na ordem"""
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) + .5)
    return list(dict.fromkeys((round(a[0] + (b[0] - a[0]) * i / max(n, 1)), round(a[1] + (b[1] - a[1]) * i / max(n, 1))) for i in range(n + 1)))


def tem(q, x, y, de):
    m, cx, cy = q
    return 0 <= y + cy < m.shape[0] and 0 <= x + cx < m.shape[1] and m[y + cy, x + cx] >= de


def pontas(arco, elmo, d, mao=MAO):
    """(mão que puxa, ponta da flecha) ou None"""
    g, e = punho(arco), centro(elmo)
    if not g or not e:
        return None
    puxa = e[0] + mao[d][0], e[1] + mao[d][1]
    v = np.subtract(g, puxa)
    if (tam := float(np.hypot(*v))) < 4:
        return None
    return puxa, tuple(np.add(g, v / tam * ALEM))


def trajeto(arco, elmo, corpo, d, sx=1.0, sy=1.0, mao=MAO, frente=(0, 1, 2)):
    """os pontos da flecha que se veem, na escala da raça; [] = toda atrás do corpo, None = não deu para achar as mãos"""
    p = pontas(arco, elmo, d, mao)
    if p is None:
        return None
    a, b = p
    linha = reta((a[0] * sx, a[1] * sy), (b[0] * sx, b[1] * sy))
    if d in frente:  # de frente a flecha passa na frente de tudo
        return linha
    meio = centro(elmo)[0]
    return [(x, y) for x, y in linha if not (abs(x / sx - meio) <= TRONCO and tem(corpo, round(x / sx), round(y / sy), 4))]


def coberto(arco, pts):
    """que parte do trajeto já tem desenho do arco (a flecha antiga não conta)"""
    return sum(tem(arco, x, y, 2) and arco[0][y + arco[2], x + arco[1]] not in VELHA for x, y in pts) / len(pts) if pts else 1.0


def poe(arco, pts, mao=None):
    """o quadro do arco com a flecha por baixo da vara: penas junto da mão (se o corpo não as cobre), haste, 2 pontos de ponta e o contorno embaixo ou à direita"""
    deitada = abs(pts[-1][0] - pts[0][0]) >= abs(pts[-1][1] - pts[0][1])
    ox, oy = (0, 1) if deitada else (1, 0)
    penas = 3 if len(pts) >= 8 and (mao is None or np.hypot(pts[0][0] - mao[0], pts[0][1] - mao[1]) < 2) else 0
    m, cx, cy = arco
    if m.size <= 1:
        m, cx, cy = np.zeros((1, 1), np.uint8), 0, 0
    xs, ys = [x for x, _ in pts] + [x + ox for x, _ in pts], [y for _, y in pts] + [y + oy for _, y in pts]
    x0, y0 = min(-cx, *xs), min(-cy, *ys)
    x1, y1 = max(m.shape[1] - cx, max(xs) + 1), max(m.shape[0] - cy, max(ys) + 1)
    t = np.zeros((y1 - y0, x1 - x0), np.uint8)
    t[-cy - y0:-cy - y0 + m.shape[0], -cx - x0:-cx - x0 + m.shape[1]] = m
    for i, (x, y) in enumerate(pts):
        if t[y - y0, x - x0] < 2 or t[y - y0, x - x0] in VELHA:
            t[y - y0, x - x0] = PONTA if i >= len(pts) - 2 else PENA if i < penas else HASTE
    for x, y in pts:
        if t[y + oy - y0, x + ox - x0] < 2:
            t[y + oy - y0, x + ox - x0] = CONTORNO
    return t, -x0, -y0


def conjunto(arco, base, elmo, corpo, sx=1.0, sy=1.0):
    """(quadros novos, {"com", "sem", "atras", "perdido": n}); arco é o do conjunto, base/elmo/corpo os do conjunto de origem"""
    novos, conta = list(arco[0]), {"com": 0, "sem": 0, "atras": 0, "perdido": 0}
    for d in range(9):
        for k in MIRA:
            pts = trajeto(*(b[0][b[1][d][k]] for b in (base, elmo, corpo)), d, sx, sy)
            i = arco[1][d][k]
            if pts is None:
                conta["perdido"] += 1
            elif len(pts) < 3:
                conta["atras"] += 1
            elif coberto(arco[0][i], pts) >= COBRE:
                conta["com"] += 1
            else:
                conta["sem"] += 1
                a, _ = pontas(base[0][base[1][d][k]], elmo[0][elmo[1][d][k]], d)
                novos[i] = poe(arco[0][i], pts, (a[0] * sx, a[1] * sy))
    return novos, conta


def conjunto_antigo(arco, elmo, corpo, parte, alt):
    """o mesmo para um arquivo dos corpos antigos (parte "" ou "E"); a mira repete um quadro só, então cada quadro é desenhado uma vez"""
    novos, conta, mao = list(arco[0]), {"com": 0, "sem": 0, "atras": 0, "perdido": 0}, MAO_ANTIGA[alt]
    for d in DIRECOES_ANTIGAS[parte]:
        for k in MIRA_ANTIGA:
            qs, i = [b[0][b[1][d][k]] for b in (arco, elmo, corpo)], arco[1][d][k]
            pts = trajeto(*qs, d, mao=mao, frente=FRENTE_ANTIGA)
            if pts is None:
                conta["perdido"] += 1
            elif len(pts) < 3:
                conta["atras"] += 1
            elif coberto(arco[0][i], pts) >= COBRE:
                conta["com"] += 1
            else:
                conta["sem"] += 1
                novos[i] = poe(arco[0][i], pts, pontas(*qs[:2], d, mao)[0])
    return novos, conta


def antigos(pega, tem_nome):
    """[(arquivo, quadros novos, original, contagem)] dos corpos antigos que o jogo tem; pega(nome) devolve os quadros"""
    out = []
    for alt, c in CORPO_ANTIGO.items():
        for parte in DIRECOES_ANTIGAS:
            for arma in ("BW", "BS"):
                if tem_nome(nome := f"{alt}{arma}SA{parte}"):
                    a = pega(nome)
                    out.append((nome, *conjunto_antigo(a, pega(f"{alt}H0SA{parte}"), pega(f"{c}SA{parte}"), parte, alt), a))
    return [(n, q, a, c) for n, q, c, a in out]


def desenho(corpo, arco):
    """corpo e arco em texto: ':' corpo, '#' arco, '=' penas, '-' haste, '_' contorno, '>' ponta"""
    qs = [q for q in (corpo, arco) if q[0].size > 1]
    x0, y0 = min(-q[1] for q in qs), min(-q[2] for q in qs)
    x1, y1 = max(q[0].shape[1] - q[1] for q in qs), max(q[0].shape[0] - q[2] for q in qs)
    t = [[" "] * (x1 - x0) for _ in range(y1 - y0)]
    for (m, cx, cy), cor in ((corpo, lambda v: ":" if v > 3 else " "), (arco, lambda v: {HASTE: "-", PONTA: ">", PENA: "=", CONTORNO: "_"}.get(v, "#"))):
        for y, x in zip(*np.nonzero(m > 1)):
            t[y - cy - y0][x - cx - x0] = cor(int(m[y, x]))
    return "\n".join("".join(x).rstrip() for x in t)


def elmos_de_fabrica(k, jogo):
    """a mao se acha pelo centro do elmo H0 de fabrica; o componente 1130 troca esse desenho por cima do .bif: a regua "perdia" a flecha que estava la (25/12) e,
    com a aparencia refeita depois dele, o gerador punha a flecha fora do lugar (leva 18, 31/12: 68 quadros)"""
    meus = {p.name.upper() for p in (jogo / "univo_eet/elmos").iterdir()} if (jogo / "univo_eet/elmos").is_dir() else set()
    for n in [n for n in k.ov if n.upper().endswith(".BAM") and n[3:5].upper() == "H0"]:
        if n.upper() in meus and (n[:-4].upper(), 0x3E8) in k.r:
            del k.ov[n]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--ferramentas", type=Path, default=Path(__file__).resolve().parent)
    ap.add_argument("--so", default="")
    ap.add_argument("--saida", type=Path)
    ap.add_argument("--ver", default="")
    o = ap.parse_args(argv)
    if o.saida and (o.saida.resolve().is_relative_to(o.jogo.resolve()) or o.saida.name.lower() == "override"):
        print("a saída não pode ser a pasta do jogo: gere fora e confira antes", file=sys.stderr)
        return 2
    sys.dont_write_bytecode = True
    sys.path[:0] = [str(o.ferramentas), str(Path(__file__).resolve().parent)]
    try:
        from cobertura_bonecos import BAM, Jogo
        from gerar_corpos import RACAS, grava_bam, le_quadros
        j = Jogo(o.jogo, o.ferramentas)
        elmos_de_fabrica(j.k, o.jogo)
        nomes = j.nomes(BAM)
        alvos = {**{c: (c, 1.0, 1.0) for c in CORPO}, **{r[4]: (r[3], r[5], r[6]) for r in RACAS.values()}}
        so = [x for x in o.so.split(",") if x] or sorted(alvos)
        total, memo = 0, {}
        for alt in (x for x in so if x not in CORPO_ANTIGO):
            de, sx, sy = alvos[alt]
            if de not in memo:
                memo[de] = [le_quadros(j.pega(n, BAM)) for n in (de + "BWSA", de + "H0SA", CORPO[de] + "SA")]
            base, elmo, corpo = memo[de]
            for arma in ("BW", "BS"):
                nome = f"{alt}{arma}SA"
                if nome not in nomes:
                    print(f"{nome}: falta o arquivo")
                    total += 1
                    continue
                a = le_quadros(j.pega(nome, BAM))
                novos, c = conjunto(a, base, elmo, corpo, sx, sy)
                total += c["sem"] + c["perdido"]
                print(f"{nome}: {c['sem']} quadros de mira sem flecha, {c['com']} com, {c['atras']} com ela atrás do corpo, {c['perdido']} sem mão achada")
                if o.saida and c["sem"]:
                    o.saida.mkdir(parents=True, exist_ok=True)
                    (o.saida / f"{nome}.BAM").write_bytes(grava_bam(novos, a[1], a[2]))
                if o.ver == alt and arma == "BW":
                    from gerar_corpos import escala
                    for d in range(9):
                        q = corpo[0][corpo[1][d][6]]
                        print(f"--- {alt} direção {d}\n" + desenho(escala(*q, sx, sy), novos[a[1][d][6]]))
        for nome, novos, a, c in antigos(lambda n: le_quadros(j.pega(n, BAM)), nomes.__contains__):
            if o.so and nome[:3] not in so:
                continue
            total += c["sem"] + c["perdido"]
            print(f"{nome}: {c['sem']} quadros de mira sem flecha, {c['com']} com, {c['atras']} com ela atrás do corpo, {c['perdido']} sem mão achada")
            if o.saida and c["sem"]:
                o.saida.mkdir(parents=True, exist_ok=True)
                (o.saida / f"{nome}.BAM").write_bytes(grava_bam(novos, a[1], a[2]))
    except (OSError, ImportError, ValueError, KeyError) as e:
        print(f"não deu para ler: {type(e).__name__} {e}", file=sys.stderr)
        return 2
    print(f"Quadros de mira sem flecha: {total}")
    return int(bool(total))


if __name__ == "__main__":
    sys.exit(main())
