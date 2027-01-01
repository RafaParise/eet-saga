#!/usr/bin/env python3
"""recusas_de_recrutavel.py - P35, P166: quem leva um "nao" no convite some para sempre? (01/01/2027, so le)

O componente 620 trata quem ja estava na equipe e sai. Aqui e o passo antes: nas conversas em que alguem entra na equipe (JoinParty), segue cada resposta que nao leva
a entrada ate o fim da conversa e diz o que a pessoa faz. Nao prova que ela volta a convidar: isso e partida.
Destinos: some (DestroySelf), vai-embora (EscapeArea), inimigo, morre, muda (vai a um lugar que o jogo conhece), fica.
Uso: python3 ferramentas/recusas_de_recrutavel.py JOGO [--todas]      (~3 s)      Saida 0 = ninguem se perde na recusa sem motivo escrito em MOTIVO; 1 = ha quem se perca; 2 = nada lido.
"""
import argparse
import collections
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chave_jogo import K  # noqa: E402
from missoes_exclusivas import ler_dlg  # noqa: E402

ENTRA = re.compile(r"\bJoinParty(?:Override|EX)?\(", re.I)
OUTRO = re.compile(r'ActionOverride\(\s*"?([^",]+)"?\s*,\s*((?:[^()"]|"[^"]*"|\((?:[^()"]|"[^"]*")*\))*)\)', re.I)
PERDE = ("some", "vai-embora")
MOTIVO = {  # (conversa, pessoa): por que esta nao e perda; lido na leva 21 em 01/01/2027
    **dict.fromkeys([("koch", x) for x in ("alora", "safana", "viconi_")], "conversa de teste do jogo, que ninguem abre"),
    ("aerie", "aerie"): "volta ao circo depois do Kalah: provado em partida (provar_aerie_recusada.py)",
    ("edwin_", "edwin_"): "a fala 14 pede False(): desligada pelo jogo",
    ("mincsj", "mincsj"): "nenhuma conversa leva a fala 6",
    ("bdjaheir", "bdjaheir"): "so na masmorra da Korlasz, onde a historia dispensa todos no fim",
    ("bdjaheir", "khalid"): "so na masmorra da Korlasz, onde a historia dispensa todos no fim",
    ("imoen2p", "imoen2p"): "masmorra do Irenicus: a historia a leva de qualquer jeito e a devolve em Spellhold",
    ("keldorp", "keldorp"): "vai ao tribunal e volta em tres horas (KeldornGuild)",
    ("naliap", "naliap"): "reputacao, deixada de proposito ao CDTweaks 3121 (docs/NINGUEM-VAI-EMBORA.md)",
}


def destino(acoes):
    """o que UMA pessoa faz com estas acoes; None = nada que a tire do lugar"""
    a = acoes.lower()
    if re.search(r"\benemy\(\)|\battack\w*\(", a):
        return "inimigo"
    if re.search(r"\bkill\(myself|\bdie\(\)", a):
        return "morre"
    if re.search(r"escapeareamove\(|movebetweenareas\w*\(|moveglobal\w*\(|escapeareaobjectmove\(", a):
        return "muda"
    if "destroyself()" in a:
        return "some"
    if re.search(r"escapearea\w*\(", a):
        return "vai-embora"
    return None


def por_pessoa(acao, dono):
    """{pessoa: acoes}: o que esta em ActionOverride e de quem ele nomeia; o resto e de quem fala"""
    r = collections.defaultdict(str)
    for quem, faz in OUTRO.findall(acao):
        r[quem.strip().lower()] += faz + "\n"
    r[dono] += OUTRO.sub("", acao)
    return r


def recusas(conversas):
    """conversas = {nome: ler_dlg()}. [(conversa, fala, resposta, pessoa, destino)] das respostas fora do caminho da entrada"""
    liga, volta = collections.defaultdict(list), collections.defaultdict(set)
    entra, quem = set(), collections.defaultdict(set)
    for n, (es, rs) in conversas.items():
        for i, (a, q, _) in enumerate(es):
            for j in range(a, min(a + q, len(rs))):
                liga[n, i].append(j)
                if rs[j][4] in conversas:
                    volta[rs[j][4], rs[j][5]].add((n, i))
                for p, faz in por_pessoa(rs[j][3], n).items():
                    if ENTRA.search(faz):
                        entra.add((n, i))
                        quem[n].add(p)
    pode, fila = set(entra), list(entra)  # falas de onde ainda se chega a entrada
    while fila:
        for v in volta[fila.pop()]:
            if v not in pode:
                pode.add(v)
                fila.append(v)
    fora = []
    for k in sorted(pode):
        for j in liga[k]:
            r = conversas[k[0]][1][j]
            if (r[4], r[5]) in pode or any(ENTRA.search(x) for x in por_pessoa(r[3], k[0]).values()):
                continue
            visto, pilha, achado = set(), [(k[0], j)], {}
            while pilha:
                n, x = pilha.pop()
                if (n, x) in visto:
                    continue
                visto.add((n, x))
                s = conversas[n][1][x]
                for p, faz in por_pessoa(s[3], n).items():
                    if (p == n or p in quem[k[0]]) and (d := destino(faz)):
                        achado[p] = d
                if s[4] in conversas:
                    pilha += [(s[4], y) for y in liga[s[4], s[5]]]
            fora += [(k[0], k[1], j - conversas[k[0]][0][k[1]][0] + 1, p, d) for p, d in achado.items()] or [(k[0], k[1], j - conversas[k[0]][0][k[1]][0] + 1, k[0], "fica")]
    return fora


def ler(jogo):
    k = K(jogo)
    nomes = {x for x, t in k.r if t == 0x3F3} | {p.stem.upper() for p in (Path(jogo) / "override").iterdir() if p.suffix.lower() == ".dlg"}
    return {n.lower(): ler_dlg(k.pega(n, 0x3F3)) for n in sorted(nomes)}


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("jogo", type=Path)
    a.add_argument("--todas", action="store_true", help="mostra tambem quem fica, muda de lugar ou vira inimigo")
    o = a.parse_args(argv)
    try:
        r = recusas(ler(o.jogo))
    except (OSError, struct.error) as e:
        print("sem medida:", e)
        return 2
    junto = collections.defaultdict(list)
    for n, i, j, p, d in r:
        junto[n, p, d].append(f"{i}.{j}")
    for (n, p, d), onde in sorted(junto.items()):
        if o.todas or d in PERDE:
            print(f"{n}.dlg {p}: {d} em {len(onde)} resposta(s): {' '.join(onde[:12])}" + (f" (explicado: {MOTIVO[n, p]})" if d in PERDE and (n, p) in MOTIVO else ""))
    c = collections.Counter(d for *_, d in junto)
    print(f"{len({n for n, *_ in r})} conversas com convite;", ", ".join(f"{d}: {v}" for d, v in c.most_common()))
    return 2 if not r else 1 if any(d in PERDE and (n, p) not in MOTIVO for n, _, _, p, d in r) else 0


if __name__ == "__main__":
    sys.exit(main())
