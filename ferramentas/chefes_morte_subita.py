#!/usr/bin/env python3
"""chefes_morte_subita.py - chefe cuja cena so sai do roteiro DELE, com pouca vida: morto de uma vez, a cena nao vem (P169, P82; 27/12/2026)

O caso que deu a regra: Poquelin, fim do Icewind Dale 1. Conserto: componente 1930. Vida minima 1 segura o DANO; nao segura morte instantanea, pedra, desintegracao nem aprisionamento, que o grupo da saga traz do Baldur's Gate 2.
Lista cada criatura do jogo que tem as tres coisas:
  1. vida minima (efeito 208) e um bloco do roteiro dela que, com pouca vida, comeca uma cena, vira capitulo ou leva a equipe embora, ou marca uma variavel que outro roteiro ou conversa le;
  2. falta de imunidade a um destes: 13 (morte), 55 (morte por tipo), 134 (pedra), 211 (aprisionar), 238 (desintegrar);
  3. ninguem le a morte dela: nem Die() no proprio roteiro, nem Dead/NumDead/SPRITE_IS_DEAD com o nome dela em outro roteiro ou conversa.
So le.  python3 ferramentas/chefes_morte_subita.py JOGO [--json ARQ] [--tudo]     saida 0 = nenhuma; 1 = ha (~30 s)
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

import chefes_presos as cp

FATAIS = {13: "morte", 55: "morte por tipo", 134: "pedra", 211: "aprisionar", 238: "desintegrar"}
# lidas uma a uma em 27/12/2026: a cena que se perde nao segura a historia
MOTIVOS = {"hellslay": "Irenicus do Inferno: desintegrado em partida, sem conserto, o fim do BG2 veio (27/12)", "61bridge": "ponte de cordas: so cai a marretadas; desintegrada, fica de pe e passavel", "cdmark": "a aparicao do Marketh fala e some assim que ve a equipe; a historia dele anda pelo anel"}
# aguentaram oito Desintegrar em partida, sem conserto (27/12): so esse efeito esta aceito, os outros continuam cobrados
ACEITOS = dict.fromkeys(("63isarn", "63isarn2", "63madan", "63madan2"), (238,))
CENA = ("StartCutSceneMode", "StartCutScene", "StartCutSceneEx", "IncrementChapter", "LeaveAreaLUA", "LeaveAreaLUAPanic", "TextScreen")
MORTE = ("Dead", "NumDead", "NumDeadGT", "NumDeadLT")


def ids(l, nome):
    """{nome da funcao em minuscula: numero}"""
    r = {}
    for x in l.ler(nome, "ids").decode("latin1").splitlines():
        if m := re.match(r"\s*(0x[0-9a-fA-F]+|\d+)\s+(\w+)\(", x):
            r.setdefault(m[2].lower(), int(m[1], 0))
    return r


def blocos(d):
    """[(condicoes, acoes)] do roteiro compilado"""
    return [(b.split(b"RS\n", 1)[0], b.split(b"RS\n", 1)[1]) for b in re.findall(rb"(?s)CR\n(CO\n.*?)CR\n", d.replace(b"\r", b"")) if b"RS\n" in b]


def variavel(x):
    """o nome sem o lugar: no compilado "LOCALSDONE" vem junto; as LOCALS sao so dela e nao contam"""
    x = x.decode("latin1").lower()
    return None if x.startswith("locals") else x[6:]


def acoes_de(ac):
    """[(numero, [textos])] das acoes de um bloco compilado: os textos ficam na ultima linha, depois dos tres objetos"""
    r = []
    for n, corpo in re.findall(rb"(?s)AC\n(\d+)OB(.*?)AC\n", ac):
        r.append((int(n), re.findall(rb'"([^"\n]*)"', corpo.rstrip(b"\n").rsplit(b"\n", 1)[-1])))
    return r


def cenas(d, acoes, lidas=(), eu="", de=""):
    """[(N, por cento, o que faz)] dos blocos que, com ELA abaixo de N de vida, comecam cena ou marcam variavel que outro le. de = o nome, quando quem le a vida dela e outro roteiro"""
    r = []
    for cond, ac in blocos(d):
        if le := [(v, p) for q, v, p in cp.limites(cond) if q == de]:
            faz = acoes_de(ac)
            marca = {v for n, x in faz if n in (30, 109) and x and (v := variavel(x[0])) and lidas and lidas.get(v, set()) - {eu}}
            if any(n in acoes for n, _ in faz):
                r.append((*min(le), "cena"))
            elif marca:
                r.append((*min(le), "marca " + "/".join(sorted(marca))))
    return r


def quem_le(bcs, dlg):
    """{variavel: {roteiros e conversas que a testam}}"""
    r = collections.defaultdict(set)
    for n, d in bcs.items():
        for cond, _ in blocos(d):
            for x in re.findall(rb'"([^"\n]{7,})"', cond):
                if v := variavel(x):
                    r[v].add(n)
    for n, d in dlg.items():
        for x in re.findall(rb'(?i)\bGlobal(?:GT|LT)?\("([^"]+)","(?!LOCALS)', d):
            r[x.decode("latin1").lower()].add("conversa " + n)
    return r


def mortes_lidas(textos, gatilhos):
    """nomes, em minuscula, cuja morte alguem le. textos = roteiros compilados e gatilhos de conversa"""
    r = set()
    num = b"|".join(str(n).encode() for n in gatilhos)
    for d in textos:
        r |= {x.lower() for x in re.findall(rb'(?m)^(?:' + num + rb') [-\d ]*"([^"\n]*)"', d.replace(b"\r", b"")) if x}
        r |= {x.lower() for x in re.findall(rb'(?i)SPRITE_IS_DEAD([^"\n]+)"', d)}
        r |= {x.lower() for x in re.findall(rb'(?i)\bNumDead(?:GT|LT)?\("([^"]+)"', d)} | {x.lower() for x in re.findall(rb'(?i)\bDead\("([^"]+)"', d)}
    return {x.decode("latin1") for x in r}


def nomes_na_area(d):
    """{ficha: {nome do ator}}: no Icewind Dale o nome de roteiro vem do ator, e a ficha o tem vazio"""
    r = collections.defaultdict(set)
    if d[:8] == b"AREAV1.0":
        o, n = struct.unpack_from("<I", d, 0x54)[0], struct.unpack_from("<H", d, 0x58)[0]
        for k in range(o, o + 0x110 * n, 0x110):
            if k + 0x110 <= len(d):
                r[cp.res(d[k + 0x80:k + 0x88])].add(d[k:k + 32].split(b"\0")[0].decode("latin1").lower())
    return r


def levantar(l):
    ac, tr = ids(l, "action"), ids(l, "trigger")
    acoes, gat, die = {ac[x.lower()] for x in CENA if x.lower() in ac}, {tr[x.lower()] for x in MORTE if x.lower() in tr}, tr.get("die")
    bcs = {n: l.ler(n, "bcs") for n in l.nomes("bcs")}
    dlg = {n: l.ler(n, "dlg") for n in l.nomes("dlg")}
    leem = quem_le(bcs, dlg)
    de_cena = {n: c for n, d in bcs.items() if (c := cenas(d, acoes, leem, n))}
    por_nome = collections.defaultdict(list)  # a luta final do Icewind Dale 2: quem le a vida dos gemeos e o roteiro da AREA, pelo nome (27/12)
    for n, d in bcs.items():
        for q in {q for q, *_ in cp.limites(d) if q}:
            por_nome[q] += [(n, c) for c in cenas(d, acoes, leem, n, q)]
    lidas = mortes_lidas([*bcs.values(), *dlg.values()], gat)
    da_area, chama = collections.defaultdict(set), collections.defaultdict(set)
    for n in l.nomes("are"):
        d = l.ler(n, "are")
        for c, v in cp.atores(d).items():
            da_area[c] |= v
        for c, v in nomes_na_area(d).items():
            chama[c] |= v
    itens, r = {}, []
    for n in l.nomes("cre"):
        d = l.ler(n, "cre")
        if d[:8] != b"CRE V1.0":
            continue
        rot = {cp.res(d[k:k + 8]) for k in (0x248, 0x250, 0x258, 0x260, 0x268)} | da_area[n]
        com = sorted(rot & set(de_cena))
        nomes = ({cp.res(d[0x280:0x2A0])} | chama[n]) - {"", "none"}
        fora = sorted({x for q in nomes for x in por_nome[q]})
        if not com and not fora:
            continue
        fx = cp.efeitos_cre(d)
        for i in cp.vestidos(d):
            if i not in itens:
                itens[i] = cp.efeitos_itm(l.ler(i, "itm"))
            fx += itens[i]
        if not any(x[0] == cp.MINIMO and x[1] > 0 for x in fx):
            continue
        falta = [e for e in FATAIS if not any(x[0] == 101 and x[2] == e for x in fx) and e not in ACEITOS.get(n, ())]
        propria = [b for b in rot if b in bcs and any(re.search(rb"(?m)^%d 0 0 " % die, c) for c, _ in blocos(bcs[b]))] if die else []
        r.append({"cre": n, "nomes": sorted(nomes), "texto": l.txt(struct.unpack_from("<i", d, 8)[0]), "vida": struct.unpack_from("<H", d, 0x26)[0], "resistencia": d[0x5D] if len(d) > 0x5D else 0,
                  "roteiros": com + sorted({b for b, _ in fora}), "abaixo_de": [de_cena[b] for b in com] + [c for _, c in fora], "passa": [FATAIS[e] for e in falta], "le_a_morte": sorted(nomes & lidas) + propria, "acusada": bool(falta) and not (nomes & lidas) and not propria and n not in MOTIVOS})
    return r


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--tudo", action="store_true", help="mostra tambem as que tem saida")
    a = ap.parse_args(argv)
    from lojas_itens import Leitor
    r = levantar(Leitor(a.jogo))
    ruins = [x for x in r if x["acusada"]]
    for x in r if a.tudo else ruins:
        print(f"{'!!' if x['acusada'] else 'ok'} {x['cre']:9} {x['texto'][:26]:26} vida {x['vida']:4} {','.join(x['roteiros'])} {x['abaixo_de']} passa: {', '.join(x['passa']) or 'nada'}; morte lida: {', '.join(x['le_a_morte']) or 'por ninguem'}")
    if a.json:
        a.json.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(r)} chefes com cena de vida baixa e vida minima; {len(ruins)} sem saida se morrerem de uma vez")
    return bool(ruins)


if __name__ == "__main__":
    sys.exit(main())
