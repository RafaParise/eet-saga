#!/usr/bin/env python3
"""itens_de_usar.py - P338: cada item que se USA (pocao, pergaminho, varinha, comida, objeto, e o poder de botao do que se veste), o que faz e se presta (so le; pc-linux, 30/12/2026)

Decisao de cada um, a primeira que servir:
  QUEBRADO    o poder chama magia ou efeito que nao existe no jogo
  SO VISTA    carta, ou so muda cor, som, desenho ou mostra frase: tinta, enfeite. Nao e defeito se o texto nao promete outra coisa
  SEM EFEITO  gasta o item e nada acontece
  DOMINADO    pocao, comida ou objeto: outro do mesmo tipo faz tudo igual ou melhor (forca E duracao, efeito por efeito), algo melhor, sem prejuizo a mais, serve a todos que usam este, chega no mesmo momento da saga ou antes e custa ate --preco vezes o preco
  LOGRO       o mesmo nome de outro item, e nenhum efeito em comum com ele: a pocao que diz curar e embebeda (as do original). Decisao de regra: manter como armadilha ou consertar
  IGUAL       dois nomes, o mesmo efeito em tudo: um deles esta sobrando
  CERTO       faz algo e ninguem o torna inutil
Varinha e poder de botao tem o DOMINADO no itens_dominados.py; o pergaminho vale o que a magia vale (P336); numero que o texto erra: auditar_itens_texto.py da EET (P138). Aqui, destes, so QUEBRADO, SO VISTA e SEM EFEITO.
Efeito que o programa nao conhece so passa se for igual nos dois: a duvida absolve. O mesmo nome conta uma vez: so e defeito se TODAS as copias dele forem.
NAO entra: item que ninguem alcanca (itens_a_venda.py), quantos existem, peso, desenho.
Uso: python3 itens_de_usar.py JOGO [--preco 1.1] [--tudo] [--json ARQ] [--md ARQ]
Saida 0 = nada a consertar; 1 = ha QUEBRADO, SEM EFEITO, DOMINADO ou IGUAL; 2 = falta dado
"""
import argparse
import json
import re
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

import armas_de_longe as longe
from armas_de_longe import MOMENTOS, Leitor, alcance
from armas_de_mao import ler_eff, ler_efeitos
from itens_a_venda import TIPO
from itens_dominados import MAIS, MENOS, NOMES, RUIM, SO_DESENHO, TEM
from itens_vestidos import FORA

COMPARA = {"pocao", "comida", "diverso", "livro"}
GASTA_SE = {"pocao", "comida", "pergaminho"}
LANCA = {146, 147, 148, 326, 232, 248, 249, 283, 333}  # efeitos que chamam uma magia ou um .eff pelo nome
E_EFF = {177, 248, 249, 283}
CORES = SO_DESENHO | {139, 7, 8, 9, 170, 237, 271, 315, 0x14A}
RUINS = ("QUEBRADO", "SEM EFEITO", "LOGRO", "DOMINADO", "IGUAL")
SEMPRE = 10 ** 9


def usos(d):
    """[(alvo, projetil, cargas, [efeitos])] de cada poder que se usa; ataque de arma nao conta"""
    o, n, oe = struct.unpack_from("<IHI", d, 0x64)
    cat, = struct.unpack_from("<H", d, 0x1C)
    out = []
    for i in range(n):
        p = o + 0x38 * i
        if d[p] == 3 or d[p] and TIPO.get(cat) in COMPARA | GASTA_SE | {"varinha"}:
            q, k, cargas, _ = struct.unpack_from("<4H", d, p + 0x1E)
            efs = [{**e, "tempo": d[oe + 0x30 * (k + j) + 0xC]} for j, e in enumerate(ler_efeitos(d, oe + 0x30 * k, q))]
            out.append((d[p + 0xC], struct.unpack_from("<H", d, p + 0x2A)[0], cargas, efs))
    return out


def falta(usos_, existe):
    """o que os poderes chamam e nao existe"""
    return sorted({e["res"].lower() for *_, efs in usos_ for e in efs if e["op"] in LANCA | E_EFF and e["res"] and not existe(e["res"].lower(), "eff" if e["op"] in E_EFF else "spl")})


def medida(uso):
    """{efeito: (forca, duracao)}; None na forca = tem de ser igual"""
    alvo, projetil, _, efs = uso
    out = {}
    for e in efs:
        op, a, b = e["op"], e["p1"], e["p2"]
        if op in CORES:
            continue
        dura = SEMPRE if e["tempo"] in (1, 9) else e["dur"]
        quem = e["alvo"], e["chance"], e["salva"], e["bs"]
        if op == 17:
            k, forca = (op, b, *quem), a + e["n"] * (e["lados"] + 1) / 2
            dura = 0
        elif op in MAIS and b in (0, 1, 2):
            k, forca = (op, b, *quem), a
        elif op == 0:
            k, forca = (op, b, *quem), a if b != 16 else -a
        elif op in MENOS:
            k, forca = (op, b, *quem), -a
        else:
            k, forca = (op, b, *quem, a, e["res"], e["n"], e["lados"], e["esp"]), 0
        velho = out.get(k)
        out[k] = (forca + velho[0], min(dura, velho[1])) if velho else (forca, dura)
    return out


def ganha(a, b):
    """None se o poder B nao cobre o A; senao [o que tem a mais]"""
    x, y, mais = medida(a), medida(b), []
    if a[:2] != b[:2]:
        return None
    for k, (f, t) in x.items():
        if k not in y or y[k][0] < f or y[k][1] < t:
            return None
        mais += [f"{NOMES.get(k[0], f'efeito {k[0]}')} {f:g} para {y[k][0]:g}"] * (y[k][0] > f) + [f"{NOMES.get(k[0], f'efeito {k[0]}')} dura {t} para {y[k][1] if y[k][1] < SEMPRE else 'sempre'}"] * (y[k][1] > t)
    for k in y.keys() - x.keys():
        # fixar um valor (tipo 1 ou 2) pode baixar o de quem bebe: a Pocao Violeta poe Destreza e Constituicao em 3
        if not (k[0] in TEM or k[0] in MAIS | MENOS | {0, 17} and y[k][0] > 0 and (k[1] == 0 or k[0] in (0, 17))) or k[0] in RUIM:
            return None
        mais.append(f"mais: {NOMES.get(k[0], f'efeito {k[0]}')}")
    return mais


def logros(copias):
    """das copias de um nome, as que nao tem nenhum efeito em comum com a mais comum delas (a de mais efeitos conhecidos como bons)"""
    faz = {a["arq"]: {k[0] for u in a["usos"] for k in medida(u)} for a in copias if a["tipo"] in ("pocao", "comida")}
    boas = {n for n, ops in faz.items() if ops & ((MAIS | {0, 16, 17} | TEM) - {324})}
    return {n for n, ops in faz.items() if boas and n not in boas and ops and not any(ops & faz[b] - {324, 328} for b in boas)}


def julgar(itens, existe, preco=1.1):
    """{nome: {decisao, porque, copias}}. item = {arq, nome, tipo, usos, uso (bits que proibem), momento, preco}"""
    nomes, out = defaultdict(list), {}
    for x in itens:
        nomes[x["nome"].lower()].append(x)
    um = [x for x in itens if x["tipo"] in COMPARA and len(x["usos"]) == 1 and medida(x["usos"][0])]
    for nome, copias in nomes.items():
        res, falso = [], logros(copias)
        for a in copias:
            efs = [e for *_, v in a["usos"] for e in v]
            if f := falta(a["usos"], existe):
                res.append(("QUEBRADO", ", ".join(f)))
            elif not efs:
                res.append(("SO VISTA", "carta: so se le") if a["tipo"] == "pergaminho" else ("SEM EFEITO", "nenhum efeito no poder"))
            elif all(e["op"] in CORES for e in efs):
                res.append(("SO VISTA", ""))
            elif a in um:
                achou = igual = None
                for b in um:
                    if b["tipo"] != a["tipo"] or b["nome"].lower() == nome or b["uso"] & ~a["uso"] or b["momento"] > a["momento"] or b["preco"] > preco * a["preco"] or falta(b["usos"], existe):
                        continue
                    if (m := ganha(a["usos"][0], b["usos"][0])) is None:
                        continue
                    if m or b["uso"] != a["uso"]:
                        achou = achou or (f"{b['nome']} ({b['arq']}, {b['preco']} po)", "; ".join(m[:5]) or "serve a mais gente")
                    elif b["uso"] == a["uso"]:
                        igual = igual or (f"{b['nome']} ({b['arq']}, {b['preco']} po)", "")
                res.append(("DOMINADO", ": ".join(achou)) if achou else ("IGUAL", igual[0]) if igual else ("CERTO", ""))
            else:
                res.append(("CERTO", ""))
        # defeito so se TODAS as copias forem; senao vale a melhor delas
        certa = next((r for r in res if r[0] not in RUINS), None)
        for a in copias:
            if a["arq"] in falso:
                out[f"{nome} ({a['arq']})"] = {"decisao": "LOGRO", "porque": "faz " + ", ".join(sorted({NOMES.get(k[0], f"efeito {k[0]}") for u in a["usos"] for k in medida(u)} - {"efeito 324", "efeito 328"})), "copias": [a["arq"]], "nome": a["nome"],
                                                   "tipo": a["tipo"], "momento": a["momento"], "preco": a["preco"], "misto": False}
        out[nome] = {"decisao": (certa or res[0])[0], "porque": (certa or res[0])[1], "copias": [a["arq"] for a in copias], "nome": copias[0]["nome"], "tipo": copias[0]["tipo"], "momento": min(a["momento"] for a in copias),
                     "preco": copias[0]["preco"], "misto": bool(certa) and any(r[0] == "QUEBRADO" for r in res)}
    return out


def medir(jogo):
    l = Leitor(jogo)
    longe.sem_luth(set(l.nomes("cre")))
    alc = alcance(l)
    tem = {t: set(l.nomes(t)) for t in ("spl", "eff")}
    onde, itens = {}, []
    for nivel, jogos in MOMENTOS.items():
        for n in set().union(*(alc[j]["itm"] for j in jogos)):
            onde.setdefault(n, nivel)
    for n, momento in sorted(onde.items()):
        d = l.ler(n, "itm")
        if d[:4] != b"ITM " or len(d) < 0x72 or n in FORA or n.startswith("uvbau") or not struct.unpack_from("<I", d, 0x18)[0] & 4:
            continue
        nome = l.txt(struct.unpack_from("<i", d, 12)[0]) or l.txt(struct.unpack_from("<i", d, 8)[0])
        tipo = TIPO.get(struct.unpack_from("<H", d, 0x1C)[0], "outro")
        u = usos(d)
        if not nome or not u or tipo not in GASTA_SE and not any(v for *_, v in u):  # objeto e joia com cabecalho vazio: nao se usa, e so mochila
            continue
        itens.append({"arq": n, "nome": nome, "tipo": tipo, "usos": u, "uso": struct.unpack_from("<I", d, 0x1E)[0], "momento": momento, "preco": struct.unpack_from("<I", d, 0x34)[0]})
    if not itens:
        raise SystemExit("SEM PROVA: nenhum item lido")
    return itens, lambda r, t: r in tem[t]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--preco", type=float, default=1.1)
    ap.add_argument("--tudo", action="store_true")
    ap.add_argument("--json", type=Path)
    ap.add_argument("--md", type=Path)
    o = ap.parse_args(argv)
    itens, existe = medir(o.jogo)
    r = julgar(itens, existe, o.preco)
    conta = Counter((z["decisao"], z["tipo"]) for z in r.values())
    print(f"{len(itens)} itens de usar, {len(r)} nomes: {dict(Counter(z['decisao'] for z in r.values()).most_common())}")
    for d in dict.fromkeys(k[0] for k in sorted(conta)):
        print(f"  {d}: " + ", ".join(f"{t} {n}" for (k, t), n in conta.most_common() if k == d))
    ruins = sorted((z for z in r.values() if z["decisao"] in RUINS or z["misto"]), key=lambda z: (z["decisao"], z["tipo"], z["nome"]))
    for z in ruins if not o.tudo else r.values():
        print(f"{z['decisao']:10} {z['tipo']:11} {z['copias'][0]:9} {z['preco']:6} {z['nome'][:36]:36} {z['porque']}{' (uma das copias esta quebrada)' if z['misto'] else ''}")
    if o.json:
        o.json.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    if o.md:
        m = ["# Itens de usar: o que não presta (P338)", "", "Gerado por `itens_de_usar.py JOGO --md`. Não editar à mão.", "", f"{len(itens)} itens, {len(r)} nomes: " + ", ".join(f"{k.lower()} {n}" for k, n in Counter(z["decisao"] for z in r.values()).most_common()) + ".", "",
             "| Achado | Tipo | Item | Arquivo | Preço | Por quê |", "|---|---|---|---|---|---|"]
        dobro = [z for n, z in julgar(itens, existe, 2).items() if z["decisao"] == "DOMINADO" and r[n]["decisao"] != "DOMINADO"]
        m += [f"| {z['decisao'].lower()} | {z['tipo']} | {re.sub(r'[|]', '/', z['nome'])} | {', '.join(z['copias'][:4])} | {z['preco']} | {z['porque']} |" for z in ruins]
        m += ["", f"## Só perdem para um de até o dobro do preço: {len(dobro)}", "", "Escada de preço, não defeito: fica aqui para quem decidir o equilíbrio.", "", "| Tipo | Item | Preço | Perde para |", "|---|---|---|---|"]
        m += [f"| {z['tipo']} | {z['nome']} | {z['preco']} | {z['porque']} |" for z in sorted(dobro, key=lambda z: (z["tipo"], z["preco"]))]
        o.md.write_text("\n".join(m) + "\n", encoding="utf-8")
    return int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main())
