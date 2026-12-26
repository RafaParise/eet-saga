#!/usr/bin/env python3
"""conversas_pericia.py JOGO [--lista] - P90: devolve a pericia as respostas do Icewind Dale 2 que a pediam (univo-core, 26/12/2026).

A conversao do Icewind Dale 2 trocou cada CheckSkill por um atributo ou uma classe. Aqui a pericia volta como ALTERNATIVA: quem passava continua passando, e quem tem os pontos passa tambem.
  teste de sucesso (CheckSkillGT 5):   CheckStatGT(...)            ->  OR(2) CheckStatGT(...) e a pericia maior que 5
  teste de fracasso (CheckSkillLT 6):  CheckStatLT(...)            ->  CheckStatLT(...) E a pericia menor que 6, para as duas respostas nao aparecerem juntas
NextTriggerObject dentro de um OR nao conta como termo: lido no executavel (CAICondition::Hold). Cada conversa se casa com a do original pela fala (estado e resposta), nao pela ordem dos gatilhos.
O gerar_talentos.py mod chama arquivos(). Saida 0 = toda resposta com pericia casada ou com motivo escrito; 1 = sobrou alguma.
"""
import argparse
import re
import struct
import sys
from pathlib import Path

import gerar_talentos as g

DLG = 0x3F3
NUMERO = {"ALCHEMY": 0, "ANIMAL_EMPATHY": 1, "BLUFF": 2, "DIPLOMACY": 4, "INTIMIDATE": 7, "KNOWLEDGE_ARCANA": 8, "KNOWLEDGE": 8, "WILDERNESS_LORE": 15, "6": 2}  # duas falas do original escrevem a pericia de outro jeito
SKILL = re.compile(r"(!?)CheckSkill(GT|LT)?\(([^,]*),([^,]*),\s*([^)]*?)\s*\)", re.I)
CHAMADA = re.compile(r"!?\w+\s*\((?:[^()\"]|\"[^\"]*\")*\)")
# (conversa, estado, resposta): por que fica como esta
JUNTOU = "a conversao do Icewind Dale 2 juntou esta conversa a outra: na saga ela nao existe"
FICA = {("40GBLKA", -1, -1): JUNTOU, ("53LABX", -1, -1): JUNTOU,
        ("61PYROS", 13, 0): "resposta de quem falha OU e paladino OU e monge: num OU nao cabe o 'e nao tem a pericia'; ela so continua aparecendo ao lado da de quem passa"}


def respostas(b):
    """{(estado, posicao): (indice do gatilho ou None, texto da fala)}, [gatilhos]"""
    ns, oe, _, ot, _, _, og, ng = struct.unpack_from("<8I", b, 8)
    gat = [b[p:p + n].decode("latin1") for p, n in (struct.unpack_from("<II", b, og + 8 * i) for i in range(ng))]
    r = {}
    for s in range(ns):
        _, pri, quantas, _ = struct.unpack_from("<4i", b, oe + 16 * s)
        for i in range(quantas):
            fl, _, _, t = struct.unpack_from("<4I", b, ot + 32 * (pri + i))
            r[s, i] = t if fl & 2 else None
    return r, gat


def termos(t):
    """a condicao em termos: [chamada] ou [OR(n), chamada...]; NextTriggerObject vai junto da seguinte"""
    ls, junto = [], ""
    for x in CHAMADA.findall(t.replace("\0", "")):
        if x.lower().startswith("nexttriggerobject"):
            junto = x + "\n"
        else:
            ls.append(junto + x)
            junto = ""
    out, i = [], 0
    while i < len(ls):
        m = re.fullmatch(r"OR\s*\(\s*(\d+)\s*\)", ls[i], re.I)
        n = int(m[1]) if m else 0
        out.append(ls[i:i + 1 + n])
        i += 1 + n
    return out


def testes(t):
    """[(numero da pericia, 'GT' ou 'LT', valor)] de um gatilho do original; a negacao vira o contrario"""
    out = []
    for nao, qual, _, valor, p in SKILL.findall(t):
        if p.isdigit():
            valor, p = p, valor.strip()
        v, qual = int(valor), (qual or "GT").upper()
        if nao:
            qual, v = ("LT", v + 1) if qual == "GT" else ("GT", v - 1)
        if qual == "GT" and v < 0:
            continue  # "maior que -6": na saga ninguem tem pericia negativa, e sempre verdade
        out.append((NUMERO[p.upper()], qual, v))
    return out


def sentido(x):
    """'GT' se o termo e um atributo que tem de ser alto (ou a classe que sabe), 'LT' se baixo, None se nao fala disso"""
    m = re.match(r"(!?)CheckStat(GT|LT)\s*\(\s*(?:LastTalkedToBy|Protagonist)", x, re.I)
    if m:
        return m[2].upper() if not m[1] else {"GT": "LT", "LT": "GT"}[m[2].upper()]
    return None


def conserta(novo, pedidos):
    """o gatilho instalado com a pericia de volta, ou None se nao ha termo para cada teste"""
    ts, usados = termos(novo), set()
    if "UVP" in novo:
        return novo
    for n, qual, v in pedidos:
        var = f'NextTriggerObject(LastTalkedToBy)\nGlobal{qual}("UVP{n:02d}","LOCALS",{v})'
        # primeiro um termo so dele; se a conversao fez dois testes virarem um atributo, o mesmo termo serve aos dois
        for i in [*(z for z in range(len(ts)) if z not in usados), *sorted(usados)]:
            x = ts[i]
            em_or = x[0].upper().startswith("OR")
            if em_or and qual == "GT" and (any(sentido(z) == "GT" for z in x[1:]) or n == 15 and any(re.match(r"Class\(LastTalkedToBy,(RANGER|DRUID)", z.replace(" ", ""), re.I) for z in x[1:])):
                ts[i] = [f"OR({len(x)})", *x[1:], var]
            elif not em_or and sentido(x[0]) == qual:
                ts[i] = ["OR(2)", *x, var] if qual == "GT" else [*x, var]
            else:
                continue
            usados.add(i)
            break
        else:
            return None
    return "\n".join("\n".join(x) for x in ts) + "\n"


def casar(velho, novo):
    """[(estado, resposta, testes, indice do gatilho no novo ou None, texto dele)]"""
    (rv, gv), (rn, gn) = respostas(velho), respostas(novo)
    for (s, i), t in sorted(rv.items()):
        if t is None or "checkskill" not in gv[t].lower():
            continue
        # mods poem respostas no meio: a do original anda para a frente dentro do mesmo estado, na mesma ordem
        antes = sum(1 for x, y in rv if x == s and y < i)
        total_v, total_n = sum(1 for x, _ in rv if x == s), sum(1 for x, _ in rn if x == s)
        onde = [(s, i)] if total_v == total_n else [(s, y) for y in range(antes, total_n)]
        yield s, i, testes(gv[t]), [(rn.get(x), gn[rn[x]] if rn.get(x) is not None else "") for x in onde]


def remendar(b, troca):
    """o .dlg com os gatilhos trocados: {indice: texto}; o texto novo vai para o fim do arquivo"""
    b = bytearray(b)
    og, = struct.unpack_from("<I", b, 8 + 24)
    for i, t in troca.items():
        x = t.encode("latin1")
        struct.pack_into("<II", b, og + 8 * i, len(b), len(x))
        b += x
    return bytes(b)


def tudo(jogo):
    """({arquivo: bytes}, [(conversa, estado, resposta, antes, depois)], [sem par])"""
    saga, velho = g.abrir(jogo)
    arq, feitos, sobra = {}, [], []
    nomes = sorted(n for n, t in nomes_do(velho) if t == DLG)
    for n in nomes:
        a = velho.conteudo(n, DLG)
        if not a or b"checkskill" not in a.lower():
            continue
        try:
            b = saga.pega(n.upper(), DLG)
        except KeyError:
            b = None
        if not b:
            sobra.append((n, -1, -1, "a saga nao tem esta conversa"))
            continue
        troca = {}
        for s, i, pede, onde in casar(a, b):
            for t, texto in onde:
                novo = conserta(texto, pede) if t is not None else None
                if novo and t not in troca:
                    troca[t] = novo
                    feitos.append((n, s, i, texto, novo))
                    break
                if novo and troca.get(t) == novo:
                    feitos.append((n, s, i, texto, novo))
                    break
            else:
                sobra.append((n, s, i, onde[0][1].strip() if onde else "estado sumiu"))
        if troca:
            arq[f"{n.lower()}.dlg"] = remendar(b, troca)
    return arq, feitos, [x for x in sobra if (x[0].upper(), x[1], x[2]) not in FICA]


def nomes_do(j):
    for attr in ("recursos", "r", "tudo"):
        v = getattr(j, attr, None)
        if isinstance(v, dict):
            return list(v)
    raise SystemExit(f"nao sei listar o Icewind Dale 2: {[x for x in dir(j) if x[0] != '_']}")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("jogo", type=Path)
    p.add_argument("--lista", action="store_true")
    a = p.parse_args(argv)
    arq, feitos, sobra = tudo(a.jogo)
    for x in feitos if a.lista else ():
        print(f"{x[0]} {x[1]}.{x[2]}\n    {' '.join(x[3].split())}\n    {' '.join(x[4].split())}")
    for n, s, i, t in sobra:
        print(f"SEM PAR {n} {s}.{i}: {' '.join(t.split())[:200]}")
    print(f"{len(feitos)} respostas em {len(arq)} conversas com a pericia de volta; {len(sobra)} sem par")
    return int(bool(sobra))


if __name__ == "__main__":
    sys.exit(main())
