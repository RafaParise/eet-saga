#!/usr/bin/env python3
"""figuras.py - P119 do EET: que racas jogaveis tem no INVENTARIO a mesma figura, ou quase? (so le o jogo)

Compara o DESENHO, nunca o nome do arquivo nem os bytes: poe as duas figuras de pe no mesmo chao, iguala a escala (tirada das pernas e da
figura toda) e conta os pontos com a mesma tinta e o mesmo tom. Assim deslocar, esticar um pouco ou trocar so a cabeca nao passa por raca nova.
Os pontos sao os numeros de tinta do jogo, nao a cor: a cor da pele quem escolhe e o jogador, e nao separa raca.
  IGUAL   todos os pontos iguais
  QUASE   desenho igual acima de LIMITE e tamanho a menos de TAMANHO de diferenca (medido: originais entre si ficam bem abaixo)
Tambem reprova raca jogavel SEM corpo no jogo. Le o que esta INSTALADO, nunca a pasta do gerador (~/Jogos/_corpos).
Uso: python3 figuras.py [JOGO] [--conferir] [--md ARQ] [--folha ARQ.png]
  --conferir: saida 1 se houver par IGUAL ou QUASE sem motivo em figuras-motivos.json ({"BG1:anão=gnomo": "motivo"}), ou raca sem corpo.
"""
import argparse
import itertools
import json
import sys
from functools import lru_cache
from pathlib import Path
from unicodedata import normalize

import numpy as np

AQUI = Path(__file__).resolve().parent
FERR = AQUI if (AQUI / "gerar_aparencias.py").exists() else Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"
sys.path.insert(0, str(FERR))
import gerar_aparencias as g  # noqa: E402
from gerar_corpos import le_quadros  # noqa: E402

MOTIVOS = next((p for p in (AQUI / "figuras-motivos.json", AQUI.parent / "docs/figuras-motivos.json") if p.exists()), AQUI / "figuras-motivos.json")
NOMES = [r[0] for r in g.RACAS]
ORIGINAIS = set(NOMES[:4])  # humano, elfo, anao e halfling: corpo e figura do proprio jogo
LIMITE = .7     # no meio do vao medido em 24/12: o maior par de desenhos diferentes tem 0,57 (tunica de maga, humana e elfa do BG1); mesmo corpo com outra cabeca, 0,86 para cima
TAMANHO = .15   # o EET mediu em jogo que 116% de largura ja se le como outra raca
CHAO, MEIO, TELA = 190, 70, (200, 140)


def tela(b):
    """(a figura inteira sem a sombra, tronco e pernas empilhados de 80 em 80; so as pernas), cada uma cortada no desenho"""
    t = np.zeros((400, 400), np.uint8)
    qs, ciclos, _, _ = le_quadros(b)
    for i, n in enumerate(dict.fromkeys(ciclos[0])):
        m, cx, cy = qs[n]
        z = t[100 - cy + 80 * i:, 100 - cx:][:m.shape[0], :m.shape[1]]
        z[m > 3] = m[m > 3]
    return corta(t), corta(t[180:])


def corta(t):
    y, x = np.nonzero(t)
    return t[y.min():y.max() + 1, x.min():x.max() + 1] if len(y) else t[:0, :0]


@lru_cache(maxsize=4096)
def _de_pe(bruto, forma, h, w, fy=.5, fx=.5):
    """a figura com h por w pontos, de pe no chao comum, e quantos pontos ela tem"""
    t = np.frombuffer(bruto, np.uint8).reshape(forma)
    o = np.zeros(TELA, np.uint8)
    y, x = CHAO - h, MEIO - w // 2
    o[y:y + h, x:x + w] = t[((np.arange(h) + fy) * forma[0] / h).astype(int)[:, None], ((np.arange(w) + fx) * forma[1] / w).astype(int)]  # .5 = pelo meio do ponto, como o gerador
    return o, int((o > 0).sum())


def mede(a, b):
    """dict(igual 0 a 1, exato, altura e largura de b sobre a, ate = que parte da figura, do alto, guarda 95% da diferenca)"""
    (a, pa), (b, pb) = a, b
    o, n = _de_pe(b.tobytes(), b.shape, *b.shape)
    # a escala sai da figura toda (falha com chifre) ou so das pernas (mais curtas: o arredondamento erra 1 ponto)
    alturas, larguras = ({n, m, *(round(n * q / p) + e for e in (-1, 0, 1) if p != q)} for n, m, p, q in
                         ((a.shape[i], b.shape[i], pa.shape[i] or 1, pb.shape[i]) for i in (0, 1)))
    melhor, qual, onde = -1., None, None

    def tenta(h, w, fy=.5, fx=.5):
        nonlocal melhor, qual, onde
        if not (.8 < h / a.shape[0] < 1.25 and .8 < w / a.shape[1] < 1.25):
            return
        p, m = _de_pe(a.tobytes(), a.shape, h, w, fy, fx)
        for dy, dx in itertools.product((-1, 0, 1), repeat=2):
            v = o[1 + dy:TELA[0] - 1 + dy, 1 + dx:TELA[1] - 1 + dx]
            q = p[1:-1, 1:-1]
            i = 2 * np.count_nonzero((q == v) & (q > 0)) / (m + n)
            if i > melhor:
                melhor, qual, onde = i, (q, v), (h, w)

    for h, w in itertools.product(alturas, larguras):
        tenta(h, w)
    if .28 < melhor < .85:  # suspeito: o corte da figura muda onde cai cada ponto esticado; procura de perto
        for eixo in (0, 1, 0, 1):
            h, w = onde
            for e, fase in itertools.product((-2, -1, 0, 1, 2), (.1, .3, .5, .7, .9)):
                tenta(h + e, w, fy=fase) if eixo == 0 else tenta(h, w + e, fx=fase)
    ate = 0.
    if qual and melhor < 1:
        q, v = qual
        cheio, linhas = np.nonzero((q > 0) | (v > 0))[0], np.sort(np.nonzero(q != v)[0])
        ate = (linhas[int(len(linhas) * .95)] - cheio.min() + 1) / (cheio.max() - cheio.min() + 1)
    return dict(igual=float(melhor), exato=a.shape == b.shape and bool((a == b).all()), altura=b.shape[0] / a.shape[0], largura=b.shape[1] / a.shape[1], ate=float(ate))


def veredito(m):
    if m["exato"]:
        return "IGUAL"
    perto = all(max(v, 1 / v) < 1 + TAMANHO for v in (m["altura"], m["largura"]))
    return "QUASE" if m["igual"] > LIMITE and perto else ""


def coleta(f):
    """([dict(era, classe, sexo, nivel, raca, nome, tela)], racas jogaveis sem corpo no jogo)"""
    linhas, vistas, feitas = [], set(), {}
    for (r, raca), s, (c, classe) in itertools.product(enumerate(NOMES), (0, 1), enumerate(g.CLASSES)):
        num = g.numero(r, s, c)
        for era, n in (("novo", num), ("BG1", g.BG1.get(num) if r < 6 else None)):
            ini = f.ini(n) if n and era == "novo" else (f.np / "bg1_ini" / f"{n:04x}.ini").read_text(encoding="latin1") if n else None
            if not ini:
                continue
            fig = g.valor(ini, "resref_paperdoll") or g.valor(ini, "resref")
            if era == "BG1" and g.valor(ini, "resref") not in f.bg1:
                fig = fig[:3] + "S"
            for nivel in range(1, 5):
                nome = f"{fig}{nivel}INV"
                if not (nome in f.dolls if era == "BG1" else f.tem(nome, g.BAM)):
                    continue
                chave = era, nome
                if chave not in feitas:
                    feitas[chave] = tela(f.figura(nome) if era == "BG1" else f.pega(nome))
                vistas.add((raca, s))
                linhas.append(dict(era=era, classe=classe[0], sexo="HM"[s], nivel=nivel, raca=raca, nome=nome, tela=feitas[chave]))
    return linhas, [f"{g.RACAS[r][s]}" + (" (mulher)" if s and g.RACAS[r][0] == g.RACAS[r][1] else "") for r, raca in enumerate(NOMES) for s in (0, 1) if (raca, s) not in vistas]


def pares(linhas):
    """todo par de racas da mesma era, classe, sexo e armadura, com a medida e o veredito"""
    grupos, feitos, out = {}, {}, []
    for x in linhas:
        grupos.setdefault((x["era"], x["classe"], x["sexo"], x["nivel"]), []).append(x)
    for k, xs in grupos.items():
        for a, b in itertools.combinations(xs, 2):
            par = k[0], a["nome"], b["nome"]
            if par not in feitos:
                feitos[par] = mede(a["tela"], b["tela"])
            m = feitos[par]
            out.append(dict(m, era=k[0], classe=k[1], sexo=k[2], nivel=k[3], a=a, b=b, par=f"{a['raca']}={b['raca']}", veredito=veredito(m)))
    return out


def familias(ruins):
    """racas ligadas por algum par repetido: [(era, sexo, [racas])]"""
    fam = {}
    for x in ruins:
        gs = fam.setdefault((x["era"], x["sexo"]), [])
        junta = {x["a"]["raca"], x["b"]["raca"]}
        for s in [s for s in gs if s & junta]:
            junta |= s
            gs.remove(s)
        gs.append(junta)
    return [(era, sexo, sorted(s, key=NOMES.index)) for (era, sexo), gs in fam.items() for s in gs]


def relatorio(ps, faltam, motivos):
    ruins = [x for x in ps if x["veredito"]]
    orig = [x for x in ps if x["era"] == "novo" and {x["a"]["raca"], x["b"]["raca"]} <= ORIGINAIS]
    bons = [x["igual"] for x in ps if not x["veredito"]]
    t = ["# P119: figuras do inventário iguais entre raças (gerado por figuras.py, não editar)", "",
         f"- Pares medidos: {len(ps)}; reprovados: {len(ruins)} (IGUAL {sum(x['veredito'] == 'IGUAL' for x in ruins)}, QUASE {sum(x['veredito'] == 'QUASE' for x in ruins)}).",
         f"- Raça jogável sem corpo neste jogo: {', '.join(faltam) or 'nenhuma'}.",
         f"- Régua: entre as raças do jogo original o desenho coincide no máximo {max((x['igual'] for x in orig), default=0):.0%}; o maior par aprovado tem {max(bons, default=0):.0%}, "
         f"o menor reprovado {min((x['igual'] for x in ruins), default=0):.0%}; o corte é {LIMITE:.0%}.", "",
         "## Raças que dividem o mesmo corpo", "", "| Modelo | Sexo | Raças |", "|---|---|---|"]
    t += [f"| {era} | {s} | {', '.join(rs)} |" for era, s, rs in familias(ruins)]
    t += ["", "## Pares", "", "Desenho = quanto coincide. Altura e largura = a segunda raça sobre a primeira. Até onde muda = que parte da figura, contada do alto, guarda 95% da diferença (perto de 25% = só a cabeça).", "",
          "| Modelo | Sexo | Par | Classes e armaduras | Desenho | Altura | Largura | Até onde muda | Veredito | Motivo |", "|---|---|---|---|---|---|---|---|---|---|"]
    juntos = {}
    for x in ruins:
        juntos.setdefault((x["era"], x["sexo"], x["par"]), []).append(x)
    faixa = lambda v: f"{min(v):.0%}" if round(min(v), 2) == round(max(v), 2) else f"{min(v):.0%} a {max(v):.0%}"  # noqa: E731
    for (era, s, par), xs in sorted(juntos.items(), key=lambda i: (i[0][0] != "novo", i[0][1], -max(x["igual"] for x in i[1]))):
        onde = "; ".join(f"{c} {''.join(str(x['nivel']) for x in xs if x['classe'] == c)}" for c in dict.fromkeys(x["classe"] for x in xs))
        t.append(f"| {era} | {s} | {par.replace('=', ' = ')} | {onde} | {faixa([x['igual'] for x in xs])} | {faixa([x['altura'] for x in xs])} | {faixa([x['largura'] for x in xs])} | "
                 f"{faixa([x['ate'] for x in xs])} | {'IGUAL' if any(x['veredito'] == 'IGUAL' for x in xs) else 'QUASE'} | {motivos.get(f'{era}:{par}', '')} |")
    return "\n".join(t) + "\n"


def folha(f, linhas, saida, classe="Guerreiro", nivel=1):
    """as racas lado a lado, pintadas com as MESMAS cores, que e como se ve se o desenho muda"""
    from PIL import Image, ImageDraw
    pal = np.array([c[:3] for c in g.tinge([(0, 0, 0)] * 256, g.degrades(f))], np.uint8)
    pal[0] = (70, 80, 70)
    z, w, h = 2, 80, 165
    im = Image.new("RGB", (w * z * len(NOMES), h * z * 2), (70, 80, 70))
    for x in linhas:
        if (x["era"], x["classe"], x["nivel"]) == ("novo", classe, nivel):
            m = Image.fromarray(pal[x["tela"][0]])
            i, j = NOMES.index(x["raca"]), "HM".index(x["sexo"])
            im.paste(m.resize((m.width * z, m.height * z), 0), ((i * w + (w - m.width) // 2) * z, ((j + 1) * h - 3 - m.height) * z))
            ImageDraw.Draw(im).text((i * w * z + 3, j * h * z + 2), normalize("NFD", g.RACAS[i][j]).encode("ascii", "ignore").decode(), fill="yellow")
    im.save(saida)


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("jogo", nargs="?", default=Path.home() / "Jogos/EET-iwd/eet", help="sem nome: a versao final")
    a.add_argument("--conferir", action="store_true")
    a.add_argument("--md")
    a.add_argument("--folha")
    a = a.parse_args(argv)
    f = g.Fonte(a.jogo, corpos=False)
    linhas, faltam = coleta(f)
    if not linhas:
        print("nenhuma figura lida: o caminho e de um jogo com o univo_aparencia?")
        return 2
    ps = pares(linhas)
    motivos = json.loads(MOTIVOS.read_text(encoding="utf-8")) if MOTIVOS.exists() else {}
    texto = relatorio(ps, faltam, motivos)
    if a.md:
        Path(a.md).write_text(texto, encoding="utf-8")
    if a.folha:
        folha(f, linhas, a.folha)
    soltos = {(x["era"], x["sexo"], x["par"]) for x in ps if x["veredito"] and f"{x['era']}:{x['par']}" not in motivos}
    print(texto.split("## Pares")[0].strip())
    print(f"\n{len(soltos)} par(es) de racas sem motivo escrito (homem e mulher contam separado); {len(faltam)} sem corpo")
    return int(a.conferir and bool(soltos or faltam))


if __name__ == "__main__":
    sys.exit(main())
