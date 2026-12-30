#!/usr/bin/env python3
"""animacoes_originais.py - P351 da EET: todo movimento de todo corpo de personagem, quadro a quadro, a procura de defeito de desenho.

Le os arquivos de cada corpo (G1x parado, andar, dano e queda; A1 a A9 golpes; CA conjurar; SA, SX e SS tiro) e, por movimento e direcao, procura:
  FALTA    o arquivo ou o ciclo que os corpos irmaos tem e este nao
  SOME     quadro sem figura no meio de um movimento que tem figura antes e depois
  PULA     a figura salta e volta: o meio dela fica longe do quadro de antes e do de depois, que estao perto um do outro
  (arma e escudo: so vale o que o corpo daquele quadro nao esconde)
  ENCOLHE  por um quadro a figura tem menos de metade, ou mais do dobro, dos pontos dos vizinhos
Um defeito que aparece igual na maioria dos corpos do mesmo tipo e do desenho do movimento, nao do corpo: sai na linha do movimento.
Uso: python3 ferramentas/animacoes_originais.py JOGO [--documento SAIDA.md] [--corpos CHMB1,CHFW2]      (~2 min, dois processos)
Saida 0 = nenhum defeito sem decisao em docs/animacoes-motivos.json; 1 = ha
"""
import argparse
import collections
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guardadas as g  # noqa: E402

DOCS = Path(__file__).resolve().parents[1] / "docs"
ARQUIVOS = re.compile(r"(G1\d?|A\d|CA|SA|SX|SS|W2)$")
FOLGA = 6  # a que distancia do corpo a arma ainda pode estar escondida por ele
LONGE, PERTO = 10, 4  # pontos da tela: salta mais que LONGE dos dois vizinhos, que estao a menos de PERTO um do outro
NOME = {"CA": "conjurar", "SA": "arco", "SX": "besta", "SS": "funda", "W2": "andar, direcoes do meio"}


def medida(q):
    """(pontos, meio x, meio y) da figura, sem a sombra (cor 1)"""
    m, cx, cy = q
    y, x = np.nonzero(m > 1)
    return (0, 0., 0.) if len(x) < 4 else (len(x), float(x.mean()) - cx, float(y.mean()) - cy)


def ciclo(ms):
    """[(quadro, defeito)] de um ciclo ja medido"""
    out = []
    if not ms or not any(n for n, _, _ in ms):
        return [(0, "FALTA")] if not ms else [(0, "SOME")]
    for i in range(1, len(ms) - 1):
        (a, ax, ay), (b, bx, by), (c, cx, cy) = ms[i - 1:i + 2]
        if a and c and not b:
            out.append((i, "SOME"))
        elif a and b and c:
            volta = max(abs(ax - cx), abs(ay - cy))
            foi = min(max(abs(bx - ax), abs(by - ay)), max(abs(bx - cx), abs(by - cy)))
            if volta < PERTO and foi > LONGE:
                out.append((i, "PULA"))
            if (b * 2 < min(a, c) or b > 2 * max(a, c)) and max(a, c) < 1.4 * min(a, c):
                out.append((i, "ENCOLHE"))
    return out


_f = None


def _abre(jogo):
    global _f
    _f = g.Fonte(jogo)


def corpo(c):
    """{(arquivo, grupo, direcao): [(quadro, defeito)]} e a forma {arquivo: ciclos}"""
    ruim, forma = {}, {}
    velho = c + "SAE" in _f.nomes
    por = 8 if velho else 9
    for n in sorted(x for x in _f.nomes if x.startswith(c) and (x[len(c):-1] if x.endswith("E") else x[len(c):]) and ARQUIVOS.match(x[len(c):].rstrip("E"))):
        x = _f.le(n)
        if not x:
            continue
        qs, cic = x[:2]
        arq = n[len(c):]
        forma[arq] = [len(k) for k in cic]
        memo = {}
        for i, k in enumerate(cic):
            if not k:
                continue
            ms = [memo.get(q) or memo.setdefault(q, medida(qs[q]) if q < len(qs) else (0, 0., 0.)) for q in k]
            if not any(m[0] for m in ms):
                continue  # ciclo inteiro vazio: a parte do movimento que mora noutro arquivo; quem compara com os irmaos e a FALTA
            if r := [(q, x) for q, x in ciclo(ms) if x == "SOME" or k.count(k[q]) == 1]:  # quadro repetido no ciclo e balanco de proposito (o braco que treme antes do golpe)
                ruim[arq, i // por, i % por] = r
    return c, atras(c, ruim) if segura(c) else ruim, forma


def tipo(c, forma):
    """o que ele segura (W...) e comparado com o que se segura; bicho que tem arquivo de nome parecido (M...) nao e corpo de personagem"""
    return ("arma " if segura(c) else "bicho " if c[0] == "M" else "corpo ") + ("antigo" if "SAE" in forma else "novo")


def segura(c):
    """verdadeiro se o desenho e de arma, escudo ou elmo; ha corpos que tambem comecam com W (WEF21)"""
    return c[0] == "W" and c[:-1] not in {x for v in (_f.corpos("X"), _f.dono)[1].values() for x in v}


def atras(c, ruim):
    """tira o que o corpo explica: a arma e desenhada ja recortada pelo corpo, entao some, encolhe e "salta" quando passa por tras dele.
    So fica o defeito em que o lugar onde a arma devia estar (entre o quadro de antes e o de depois) esta longe do corpo daquele quadro"""
    donos = [d + a for d in sorted(_f.corpos(c[:3])) for a in ("1", "2", "3", "4") if d + a + "G1" in _f.nomes or d + a + "CA" in _f.nomes]
    fica = {}
    _corpos.clear()
    for (a, gr, d), xs in ruim.items():
        qs, cic = _f.le(c + a)[:2]
        por = 8 if c + "SAE" in _f.nomes else 9
        k = cic[gr * por + d]
        dono = next((x for n in donos for y in ((a, *(f"G1{z}" for z in range(1, 10))) if a == "G1" else (a,)) if (x := _corpo(n + y)) and len(x[1]) > gr * por + d
                     and len(x[1][gr * por + d]) == len(k) and all(q < len(x[0]) and (x[0][q][0] > 1).sum() > 20 for q in x[1][gr * por + d])), None)
        for i, x in xs:
            if dono is None:
                fica.setdefault((a, gr, d), []).append((i, x + " (sem corpo para comparar)"))
                continue
            viz = [medida(qs[k[j]]) for j in (i - 1, i + 1) if 0 <= j < len(k) and k[j] < len(qs)]
            viz = [v for v in viz if v[0]]
            m, cx, cy = dono[0][dono[1][gr * por + d][i]]
            y, xx = np.nonzero(m > 1)
            if not viz or not len(y):
                continue
            px, py = np.mean([v[1] for v in viz]), np.mean([v[2] for v in viz])
            if np.min(np.hypot(xx - cx - px, y - cy - py)) > FOLGA:
                fica.setdefault((a, gr, d), []).append((i, x))
    return fica


_corpos = {}


def _corpo(n):
    if n not in _corpos:
        _corpos[n] = _f.le(n)
    return _corpos[n]


def auditar(jogo, so=None):
    _abre(jogo)
    f = _f
    corpos = so or sorted({n[:-2] for n in f.nomes if n.endswith("CA") and n[:-2] + "G1" in f.nomes and n[:-2] + "A1" in f.nomes})
    with ProcessPoolExecutor(2, initializer=_abre, initargs=(jogo,)) as e:
        r = list(e.map(corpo, corpos, chunksize=8))
    formas = collections.defaultdict(collections.Counter)
    for c, _, fo in r:
        for a, v in fo.items():
            formas[tipo(c, fo), a][tuple(v)] += 1
    quantos = collections.Counter(tipo(c, fo) for c, _, fo in r)
    por_mov, soltos = collections.Counter(), []
    for c, ruim, fo in r:
        for (a, gr, d), xs in ruim.items():
            for q, x in xs:
                por_mov[tipo(c, fo), a, gr, d, q, x] += 1
    for c, ruim, fo in r:
        t = tipo(c, fo)
        for (tt, a), v in formas.items():
            if tt == t and sum(v.values()) > quantos[t] / 2:
                comum = v.most_common(1)[0][0]
                if a not in fo:
                    soltos.append((c, a, "-", "-", "FALTA o arquivo"))
                elif len(fo[a]) != len(comum):
                    soltos.append((c, a, "-", "-", f"FALTA: {len(fo[a])} ciclos, e os irmaos tem {len(comum)}"))
        for (a, gr, d), xs in ruim.items():
            soltos += [(c, a, gr, d, f"{x} no quadro {q}") for q, x in xs if por_mov[t, a, gr, d, q, x] * 2 <= quantos[t]]
    comuns = [(k, n) for k, n in sorted(por_mov.items()) if n * 2 > quantos[k[0]]]
    return corpos, quantos, comuns, soltos


MOVIMENTOS = (("G1.*", "parado, andar, levar golpe, cair, deitar e levantar"), ("A[1-6]E?", "golpes com arma na mão"), ("A[789]E?", "golpes com duas armas e de mão vazia"), ("CAE?", "conjurar"),
              ("SAE?", "atirar com arco"), ("SXE?", "atirar com besta"), ("SSE?", "atirar com funda"), ("W2E?", "andar nas direções do meio"))


def documento(saida, jogo, corpos, soltos, motivos):
    """uma linha por corpo de personagem, com o que cada movimento dele deu; armas e elmos contados por conjunto"""
    _abre(jogo)
    ruins = collections.defaultdict(set)
    usados = collections.Counter()
    for c, a, gr, d, x in soltos:
        m = next((k for k in motivos if re.fullmatch(k, f"{c}/{a}/{gr}/{d}")), None)
        usados[m] += 1
        ruins[c].add((a, x if m is None else "certo, com nota " + str(list(motivos).index(m) + 1)))
    gente = [c for c in corpos if not segura(c) and c[0] != "M"]
    l = ["# As animações originais dos personagens, uma por uma (P351)", "", "Gerado por `ferramentas/animacoes_originais.py JOGO --ler MEDIDA.json --documento docs/ANIMACOES-ORIGINAIS.md`. Cada quadro de cada direção foi "
         "medido por programa: arquivo ou ciclo que falta, quadro em que a figura some, salta ou encolhe. Arma e elmo são comparados com o corpo do mesmo quadro, que pode escondê-los.", "",
         f"**{len(gente)} corpos de personagem, {sum(segura(c) for c in corpos)} desenhos de arma, escudo e elmo, {usados[None]} caso(s) sem explicação.** Nenhuma animação original foi trocada ou removida.", "",
         "## Notas", "", *(f"{i}. {t} ({usados[k]} casos)" for i, (k, t) in enumerate(motivos.items(), 1)), "",
         "## Movimentos somados", "", "O motor só tem estes movimentos; os novos são sequências montadas com quadros do próprio corpo, sem tocar nos arquivos originais:", "",
         "- 15 ofícios (abrir fechadura, desarmar, furtar, esconder-se, cantar, soprar, expulsar mortos-vivos e os demais): `docs/ACOES-E-MOVIMENTOS.md`;",
         "- gestos de conjurar por escola e o uso de poção, pergaminho e varinha: `docs/GESTOS.md`;", "- arma guardada nas costas e na cintura: componente 2380.", "",
         "## Corpo por corpo", "", "| Corpo | " + " | ".join(t for _, t in MOVIMENTOS) + " |", "|---|" + "---|" * len(MOVIMENTOS)]
    for c in gente:
        tem = {n[len(c):] for n in _f.nomes if n.startswith(c)}
        cel = []
        for r, _ in MOVIMENTOS:
            meus = [x for x in tem if re.fullmatch(r, x)]
            notas = sorted({x for a, x in ruins[c] if re.fullmatch(r, a)})
            cel.append("; ".join(notas) if notas else "certo" if meus else "não tem")
        l.append(f"| {c} | " + " | ".join(cel) + " |")
    saida.write_text("\n".join(l) + "\n", encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo")
    ap.add_argument("--documento", type=Path, help=".json com a medida inteira, ou .md com a tabela de cada corpo")
    ap.add_argument("--ler", type=Path, help="usa a medida guardada num .json, sem medir de novo")
    ap.add_argument("--corpos", type=lambda x: x.split(","))
    ap.add_argument("--gesto", action="store_true", help="so confere o conserto do 2480: nenhum desenho de conjurar dos corpos antigos sem os dois ciclos (~5 s)")
    a = ap.parse_args(argv)
    if a.gesto:
        f = g.Fonte(a.jogo)
        vistos = [n for n in sorted(f.nomes) if re.match(r"(WP[LMST]..|CMNK1|MSKL1)CA$", n)]
        curtos = [n for n in vistos if len(f.le(n)[1]) != 64]
        print(len(vistos), "desenhos;", len(curtos), "sem os dois ciclos", curtos[:6])
        return int(bool(curtos) or not vistos)
    if a.ler:
        x = json.loads(a.ler.read_text(encoding="utf-8"))
        corpos, quantos, comuns, soltos = x["corpos"], x["quantos"], x["comuns"], x["soltos"]
    else:
        corpos, quantos, comuns, soltos = auditar(a.jogo, a.corpos)
    p = DOCS / "animacoes-motivos.json"
    motivos = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}
    abertos = [s for s in soltos if not any(re.fullmatch(k, "/".join(map(str, s[:4]))) for k in motivos)]
    print(len(corpos), "corpos;", dict(quantos), ";", len(comuns), "do desenho do movimento;", len(soltos), "so de um corpo;", len(abertos), "sem decisao")
    print(collections.Counter(re.sub(r"\d+", "N", s[4]) for s in soltos).most_common(8))
    print(collections.Counter((s[0][:4], s[1]) for s in abertos).most_common(15))
    if a.documento and a.documento.suffix == ".md":
        documento(a.documento, a.jogo, corpos, soltos, motivos)
    elif a.documento:
        a.documento.write_text(json.dumps({"corpos": corpos, "quantos": quantos, "comuns": [[list(k), n] for k, n in comuns], "soltos": soltos}, ensure_ascii=False), encoding="utf-8")
    return int(bool(abertos))


if __name__ == "__main__":
    sys.exit(main())
