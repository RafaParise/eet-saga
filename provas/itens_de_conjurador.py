#!/usr/bin/env python3
"""itens_de_conjurador.py - P340: quanto cada item que se veste ou se segura muda a luta de quem conjura, por classe, lugar do corpo e momento da saga, e quais ficam muito acima dos outros do mesmo lugar (so le; pc-linux, 29/12/2026)

Complemento do itens_vestidos.py, que mede tudo num guerreiro. Heroi da conta: mago, bardo, clerigo ou druida do nivel do momento, Sabedoria 18, Destreza 16, armadura (e escudo, se a classe usa) do meio entre os 5 melhores QUE DEIXAM CONJURAR. Poe-se UM item e mede-se o que muda:
  MAGIAS   = magia por dia a mais, em %, cada espaco pesando o nivel dele (um do 7o vale sete do 1o); a chance de falhar do item desconta. Tabelas do jogo dado (mxsplwiz, mxsplbrd, mxsplprs, mxspldru, mxsplwis)
  RAPIDO   = % do tempo de conjurar que some, na media das magias que ele tem no dia. Nao da mais magias por rodada (a aura segue uma por rodada): tira a chance de ser interrompido, e so rende mais com a aura limpa
  NIVEL    = niveis de conjurador a mais (dano, duracao, alcance)
  AGUENTA, ESCAPA, ELEMENTO, IMUNE = as do itens_vestidos.py, com a vida e as salvaguardas da classe
Referencia do lugar = mediana dos 5 melhores de nome diferente, por classe. ACIMA = passa dela em mais de --limite % (MAGIAS, AGUENTA), --pontos-limite pontos (RAPIDO, ESCAPA, ELEMENTO), --niveis (NIVEL) ou --imunes estados.
NAO entra: poder de usar (botao, varinha, carga), kit, multiclasse, Inteligencia (nesta tabela nao da magia a mais), magia que o item barra pelo nome, dois itens juntos.
Uso: python3 itens_de_conjurador.py JOGO [--classe mago] [--lugar anel] [--limite 40] [--pontos-limite 25] [--niveis 2] [--imunes 4] [--json ARQ]
Saida 0 = nenhum acima; 1 = ha item acima; 2 = falta dado
"""
import argparse
import json
import re
import statistics
import struct
import sys
from pathlib import Path

import armas_de_longe as longe
import itens_vestidos as iv
from armas_de_longe import MOMENTOS, Leitor, alcance, tabela, tabelas
from armas_de_mao import ler_eff, ler_efeitos

# classe: (tabela de magias, 0 mago ou 1 clerigo nos efeitos, arquivo das magias, salvaguardas, (vida por nivel com Constituicao 16, ate que nivel, depois), numero em class.ids)
CLASSES = {"mago": ("mxsplwiz", 0, "spwi", "savewiz", (4.5, 10, 1), 1), "bardo": ("mxsplbrd", 0, "spwi", "saverog", (5.5, 10, 2), 5),
           "clerigo": ("mxsplprs", 1, "sppr", "saveprs", (6.5, 9, 2), 3), "druida": ("mxspldru", 1, "sppr", "saveprs", (6.5, 9, 2), 11)}
MEDIDAS = ("MAGIAS", "RAPIDO", "NIVEL", "AGUENTA", "ESCAPA", "ELEMENTO", "IMUNE")
PORCENTO = ("MAGIAS", "AGUENTA")
DOBRA_SO_O_NIVEL = 0x200


def abrir(efs, ler, classe, fundo=0):
    """efeitos que valem para a classe, com o que esta dentro dos arquivos .eff (177)"""
    for e in efs:
        if e["op"] != 177:
            yield e
        elif e["res"] and fundo < 2 and (e["p1"] == 0 or e["p2"] == 2 or (e["p2"], e["p1"]) in ((5, CLASSES[classe][5]), (3, 1))) and (y := ler_eff(ler(e["res"], "eff"))):
            yield from abrir([y], ler, classe, fundo + 1)


def conjurar(efs, classe):
    """o que os efeitos fazem com a magia: espacos a mais por nivel, niveis dobrados, sabedoria, tempo, nivel de conjurador, falha"""
    div = CLASSES[classe][1]
    x = {"mais": [0] * 9, "dobra": set(), "sab": None, "sab_mais": 0, "tempo": [], "nivel": 0, "falha": 0, "impede": False, "aura": False}
    for e in efs:
        op, a, b = e["op"], e["p1"], e["p2"]
        if op == (62 if div else 42):
            if b == 0:
                x["dobra"] |= set(range(1, a + 1))
            elif b & DOBRA_SO_O_NIVEL:
                x["dobra"].add(a)
            else:
                x["mais"] = [v + a * (b >> i & 1) for i, v in enumerate(x["mais"])]
        elif op == 49 and b == 0:
            x["sab_mais"] += a
        elif op == 49 and b == 1:
            x["sab"] = a
        elif op == 189 and b in (0, 1, 2):
            x["tempo"].append((b, a))
        elif op == 191 and b == div:
            x["nivel"] += a
        elif op == 60 and b in (div, div + 3):
            x["falha"] = min(100, x["falha"] + a)
        elif op == 145 and b in (div, 3):  # 3 = toda magia (IESDP)
            x["impede"] = True
        elif op == 188 and b:
            x["aura"] = True
    return x


def espacos(x, base, sabedoria, sab=18):
    """magias por dia de cada nivel. O item so soma onde ja ha espaco; a sabedoria tambem"""
    s = min(25, max(0, (sab if x["sab"] is None else x["sab"]) + x["sab_mais"]))
    extra = sabedoria.get(s, []) if sabedoria else []
    v = [n + (extra[i] if i < len(extra) else 0) if n else 0 for i, n in enumerate(base)]
    return [max(0, n * (2 if i + 1 in x["dobra"] else 1) + x["mais"][i]) if n else 0 for i, n in enumerate(v)]


def peso(v):
    return sum(n * (i + 1) for i, n in enumerate(v))


def tempo(x, t):
    """tempo de conjurar com o item: 0 tira, 1 fixa, 2 e teto"""
    for modo, a in x["tempo"]:
        t = t - a if modo == 0 else max(0, a) if modo == 1 else min(t, a)
    return min(10, max(0, t))


def medir_magia(x, base, tempos, sabedoria):
    """(MAGIAS %, RAPIDO %, NIVEL)"""
    vazio = conjurar([], "mago")
    antes, depois = espacos(vazio, base, sabedoria), espacos(x, base, sabedoria)
    if not peso(antes):
        return 0, 0, 0  # ainda nao tem magia (bardo do nivel 1)
    t0 = sum(n * statistics.mean(tempos[i]) for i, n in enumerate(antes) if n)
    t1 = sum(n * statistics.mean(tempo(x, t) for t in tempos[i]) for i, n in enumerate(antes) if n)
    return round(100 * (peso(depois) * (1 - x["falha"] / 100) / peso(antes) - 1)), round(100 * (1 - t1 / t0)) if t0 else 0, x["nivel"]


def tempos_das_magias(l, prefixo, nivel):
    """tempo de conjurar das magias de verdade (com nome e descricao), por nivel de magia, na forma que o heroi do NIVEL lanca"""
    v = [[] for _ in range(9)]
    for n in l.nomes("spl"):
        if not re.fullmatch(prefixo + r"[1-9]\d\d", n) or (d := l.ler(n, "spl"))[:4] != b"SPL " or len(d) < 0x72:
            continue
        if not l.txt(struct.unpack_from("<i", d, 8)[0]) or not l.txt(struct.unpack_from("<i", d, 0x50)[0]):
            continue
        o, q = struct.unpack_from("<IH", d, 0x64)
        formas = [struct.unpack_from("<HH", d, o + 0x28 * i + 0x10) for i in range(q) if o + 0x28 * (i + 1) <= len(d)]
        serve = [t for lv, t in formas if lv <= max(nivel, 1)] or [t for _, t in formas[:1]]
        circulo = struct.unpack_from("<I", d, 0x34)[0]
        if serve and 1 <= circulo <= 9:
            v[circulo - 1].append(min(10, serve[-1]))
    return v


def medir(jogo, classes=tuple(CLASSES)):
    l = Leitor(jogo)
    longe.sem_luth(set(l.nomes("cre")))
    alc, t = alcance(l), tabelas(l)
    sab = {int(k): [int(n) for n in v] for k, v in tabela(l, "mxsplwis")[1].items()}
    brutos = {}
    for n in l.nomes("itm"):
        if x := iv.ler_item(l, n, d := l.ler(n, "itm")):
            oe, ini, nv = struct.unpack_from("<IHH", d, 0x6A)
            brutos[n] = x, list(ler_efeitos(d, oe + 0x30 * ini, nv))
    linhas, base = [], {}
    alv = longe.alvos(l, alc)
    for classe in classes:
        tab, div, prefixo, salva, vida, _ = CLASSES[classe]
        dia = {int(k): [int(n) for n in v] + [0] * (9 - len(v)) for k, v in tabela(l, tab)[1].items()}
        s = tabela(l, salva)[1]
        tc = {**t, "salva": [[int(v) for v in s[k]] for k in ("DEATH", "WANDS", "POLY", "BREATH", "SPELL")]}
        itens = {}
        for n, (x, efs) in brutos.items():
            if classe in x["quem"]:
                fs = list(abrir(efs, l.ler, classe))
                itens[n] = {**iv.juntar_efeitos({**iv.nada(), "arq": n, "nome": x["nome"], "lugar": x["lugar"], "nivel": x["nivel"]}, fs, l.ler), "conj": conjurar(fs, classe)}
        for nivel, jogos in MOMENTOS.items():
            ult = jogos[-2:] if nivel > 1 else jogos
            alvo, inimigo = longe.juntar(alv, ult), iv.inimigo_do_momento(l, alc, ult)
            aqui = [itens[n] for n in sorted(set().union(*(alc[j]["itm"] for j in jogos)) & set(itens)) if itens[n]["nivel"] <= nivel and not itens[n]["conj"]["impede"]]
            m = lambda *x: iv.medidas(iv.somar(*x), nivel, tc, 10, alvo, inimigo, pontos=0, vida=vida)  # noqa: E731
            arm = [iv.do_meio([(m(x)[1], x) for x in aqui if x["lugar"] == "armadura"])]
            esc = [(m(*arm, x)[1], x) for x in aqui if x["lugar"] == "escudo"]
            arm += [iv.do_meio(esc)] if esc else []
            tempos, espaco = tempos_das_magias(l, prefixo, nivel), dia.get(nivel, [0] * 9)
            if falta := [i + 1 for i, n in enumerate(espaco) if n and not tempos[i]]:
                raise SystemExit(f"SEM PROVA: nenhuma magia {prefixo} lida nos niveis {falta}")
            base[f"{classe} {nivel}"] = {"veste": [x["arq"] for x in arm], "por_dia": espacos(conjurar([], classe), espaco, sab if div else None), "acerto_inimigo": inimigo}
            for x in aqui:
                resto = [y for y in arm if y["lugar"] != x["lugar"] and not (y["lugar"] == "escudo" and x["lugar"] == "arma de duas maos")]
                r = iv.comparar(m(*resto), m(*resto, x))
                magias, rapido, mais = medir_magia(x["conj"], espaco, tempos, sab if div else None)
                linhas.append({"classe": classe, "nivel": nivel, "arq": x["arq"], "nome": x["nome"], "lugar": x["lugar"], "MAGIAS": magias, "RAPIDO": rapido, "NIVEL": mais, **{k: r[k] for k in ("AGUENTA", "ESCAPA", "ELEMENTO")},
                               "IMUNE": sorted(x["imune"]), "aura": x["conj"]["aura"], "especial": sorted(x["especial"])})
    return {"linhas": linhas, "base": base}


def referencias(linhas, quantos=5):
    """{(classe, nivel, lugar): {medida: mediana dos QUANTOS melhores de nome diferente}}"""
    d = {}
    for x in linhas:
        for k in MEDIDAS:
            v = d.setdefault((x["classe"], x["nivel"], x["lugar"]), {}).setdefault(k, {})
            v[x["nome"]] = max(v.get(x["nome"], 0), iv.valor(x, k))
    return {c: {k: statistics.median(sorted(v.values())[-quantos:]) for k, v in m.items()} for c, m in d.items()}


def acima(linhas, ref, limites):
    out = {}
    for x in linhas:
        r, por = ref[x["classe"], x["nivel"], x["lugar"]], {}
        for k in MEDIDAS:
            v = iv.valor(x, k)
            mais = 100 * ((100 + v) / (100 + r[k]) - 1) if k in PORCENTO else v - r[k]
            if mais > limites[k]:
                por[k] = round(mais)
        if por:
            c = x["classe"], x["nivel"], x["lugar"], x["nome"]
            if c not in out or sum(por.values()) > sum(out[c]["por"].values()):
                out[c] = {**x, "por": por}
    return sorted(out.values(), key=lambda x: (list(CLASSES).index(x["classe"]), x["nivel"], iv.LUGARES.index(x["lugar"]), -sum(x["por"].values())))


def linha(x):
    return (f"  {x['lugar'][:17]:18}{x['arq']:9}{x['nome'][:34]:35}" + " ".join(f"{k.lower()} {iv.valor(x, k):+d}" for k in MEDIDAS) + ("  AURA LIMPA" if x["aura"] else "")
            + (f"  ACIMA: {', '.join(f'{k} +{v}' for k, v in x['por'].items())}" if x.get("por") else ""))


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("jogo", type=Path)
    a.add_argument("--classe", choices=CLASSES)
    a.add_argument("--lugar", choices=iv.LUGARES, help="os 12 que mais dao magia, tempo ou nivel, por momento")
    a.add_argument("--limite", type=float, default=40)
    a.add_argument("--pontos-limite", type=float, default=25)
    a.add_argument("--niveis", type=float, default=2)
    a.add_argument("--imunes", type=float, default=4)
    a.add_argument("--json", type=Path)
    a = a.parse_args(argv)
    m = medir(a.jogo.expanduser(), (a.classe,) if a.classe else tuple(CLASSES))
    if a.json:
        a.json.write_text(json.dumps(m, ensure_ascii=False))
    ref = referencias(m["linhas"])
    fora = acima(m["linhas"], ref, {**dict.fromkeys(PORCENTO, a.limite), **dict.fromkeys(("RAPIDO", "ESCAPA", "ELEMENTO"), a.pontos_limite), "NIVEL": a.niveis, "IMUNE": a.imunes})
    for c, b in m["base"].items():
        classe, nivel = c.split()
        meus = [x for x in m["linhas"] if (x["classe"], x["nivel"]) == (classe, int(nivel))]
        print(f"\n== {classe} nivel {nivel}: {len(meus)} itens que deixam conjurar; {b}")
        if a.lugar:
            ver = sorted((x for x in meus if x["lugar"] == a.lugar), key=lambda x: -(x["MAGIAS"] + x["RAPIDO"] + 5 * x["NIVEL"]))[:12]
        else:
            ver = [x for x in fora if (x["classe"], x["nivel"]) == (classe, int(nivel))]
        for x in ver:
            print(linha(x))
    print(f"\n{len(fora)} acima do limite")
    return int(bool(fora))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit as e:
        if isinstance(e.code, str):
            print(e.code, file=sys.stderr)
            sys.exit(2)
        raise
