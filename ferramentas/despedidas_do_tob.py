#!/usr/bin/env python3
"""despedidas_do_tob.py - no ToB, todo recrutavel tirado da equipe consegue mesmo ir embora? So le (01/01/2027, pedido da sessao da EET).

Na campanha do ToB o motor usa o 25dialog.2da no lugar do pdialog.2da. Para cada linha dele, le o dialogo de despedida e faz a conta nos capitulos do ToB (20 a 22), em tres lugares:
fora do plano de bolso, no plano de bolso (AR4500) e nas duas areas em que o jogo original ja nao deixa ninguem ficar (AR4000 e AR6200, so informadas).
Uma despedida PRENDE quando toda resposta que vale ali termina em JoinParty(): a pessoa volta sempre. Foi o que a Mazzy fez 38 vezes com a despedida do BG2 (MAZZYP), numa prova sem troca de campanha.
Condicao que so a partida sabe (morte, reputacao) entra dos dois jeitos: SAI = ha saida em todos; DEPENDE = so em alguns, e diz quais condicoes.

Uso: python3 despedidas_do_tob.py COPIA [--tabela 25dialog] [--tudo]
Saida 0 = ninguem preso; 1 = ha quem nao saia, ou dialogo que falta a quem o pdialog tem.
"""
import argparse
import itertools
import re
import struct
import sys
from pathlib import Path

CAPITULOS = (20, 21, 22)
LUGARES = {"fora": "AR5500", "plano de bolso": "AR4500"}
SEM_VOLTA = {"comeco": "AR4000", "trono": "AR6200"}
SABIDOS = {("party_in_icewind_dale", "global"): 0, ("kickedout", "locals"): 0, ("idkickedout", "locals"): 0,
           ("bd_joined", "locals"): 1, ("ohh_hexxatjoined", "locals"): 1}  # os de SoD e a Hexxat guardam ao contrario: 1 = estava na equipe
DESPEDIDA = re.compile(r'KickedOut"\s*,\s*"LOCALS"\s*,\s*0|GlobalGT\("bd_joined"\s*,\s*"locals"\s*,\s*0|OHH_hexxatjoined"\s*,\s*"LOCALS"\s*,\s*1', re.I)
ATOMO = re.compile(r'(!?)\s*(\w+)\(((?:"[^"]*"|[^()"])*)\)')
VOLTA = re.compile(r'(?<![\w",])JoinParty(?:Override)?\(\)', re.I)
LIMITE = 12  # condicoes desconhecidas por estado: 4096 jeitos


def dialogo(b):
    """[(gatilho, texto, [(gatilho, acao, destino ou None, texto)])]"""
    ns, oe, _, ot, oge, _, ogt, _, oa, _ = struct.unpack_from("<10I", b, 8)

    def s(o, i):
        a, n = struct.unpack_from("<2I", b, o + 8 * i)
        return b[a:a + n].decode("latin-1")
    estados = []
    for i in range(ns):
        ref, f, c, g = struct.unpack_from("<4i", b, oe + 16 * i)
        saidas = []
        for k in range(f, f + c):
            fl, texto, _, gt, ac = struct.unpack_from("<I4i", b, ot + 32 * k)
            alvo = b[ot + 32 * k + 20:ot + 32 * k + 28].split(b"\0")[0].decode("latin-1").lower()
            saidas.append((s(ogt, gt) if fl & 2 else "", s(oa, ac) if fl & 4 else "", None if fl & 8 else (alvo, struct.unpack_from("<i", b, ot + 32 * k + 28)[0]), texto if fl & 1 else -1))
        estados.append((s(oge, g) if g >= 0 else "", ref, saidas))
    return estados


def conta(nome, args, capitulo, area, sabidos=SABIDOS):
    """True, False, ou None quando so a partida sabe"""
    p = [x.strip().strip('"').lower() for x in args.split(",")]
    n = nome.lower()
    if n in ("true", "false"):
        return n == "true"
    if n == "areacheck":
        return p[0] == area.lower()
    if n in ("global", "globalgt", "globallt") and len(p) == 3:
        v = capitulo if (p[0], p[1]) == ("chapter", "global") else sabidos.get((p[0], p[1]))
        if v is not None:
            x = int(p[2], 0)
            return v == x if n == "global" else v > x if n == "globalgt" else v < x
    return None


def vale(gatilho, capitulo, area, chute=None, sabidos=SABIDOS):
    """o gatilho inteiro, com OR(n). Devolve (valor, {condicoes desconhecidas}); com `chute` {condicao: bool} nada fica desconhecido"""
    itens, duvidas = [], set()
    for nao, nome, args in ATOMO.findall(gatilho):
        if nome.upper() == "OR":
            itens.append(int(args))
            continue
        v = conta(nome, args, capitulo, area, sabidos)
        if v is None:
            chave = f"{nome}({args})"
            duvidas.add(chave)
            v = None if chute is None else chute[chave]
        itens.append((v if not nao else None if v is None else not v,))
    grupos, i = [], 0
    while i < len(itens):
        if isinstance(itens[i], int):
            n = itens[i]
            grupos.append([x[0] for x in itens[i + 1:i + 1 + n]])
            i += 1 + n
        else:
            grupos.append([itens[i][0]])
            i += 1
    r = [True if True in g else None if None in g else False for g in grupos]
    return (False if False in r else None if None in r else True), duvidas


def sai(ler, arq, i, capitulo, area, visto=()):
    """(True = sempre ha como ir embora, None = depende, False = preso, condicoes)"""
    if (arq, i) in visto:
        return False, set()
    estados = ler(arq)
    if not estados or i >= len(estados):
        return True, set()
    possiveis, duvidas = [], set()
    for g, acao, alvo, _ in estados[i][2]:
        v, d = vale(g, capitulo, area)
        if v is False:
            continue
        if VOLTA.search(acao):
            fim, dd = False, set()
        elif alvo is None:
            fim, dd = True, set()
        else:
            fim, dd = sai(ler, alvo[0], alvo[1], capitulo, area, (*visto, (arq, i)))
        if fim is not False:
            possiveis.append((g, fim))
            duvidas |= d | dd
    if not possiveis:
        return False, set()
    nesta = sorted(set().union(*(vale(g, capitulo, area)[1] for g, _ in possiveis)))
    if len(nesta) > LIMITE:
        return None, duvidas
    for jeito in itertools.product((False, True), repeat=len(nesta)):
        chute = dict(zip(nesta, jeito))
        if not any(fim is True and vale(g, capitulo, area, chute)[0] for g, fim in possiveis):
            return None, duvidas
    return True, set()


def despedidas(ler, arq, capitulo, area):
    """[(estado, resultado, condicoes)] dos comecos de conversa que podem abrir e em que a pessoa pode ser chamada de volta"""
    r = []
    for i, (g, _, _) in enumerate(ler(arq) or ()):
        if g and vale(g, capitulo, area)[0] is not False and DESPEDIDA.search(g):
            r.append((i, *sai(ler, arq, i, capitulo, area)))
    return r


def tabela(l, nome):
    t = l.ler(nome, "2da").decode("latin-1").splitlines()
    return {x.split()[0].upper(): x.split()[1].lower() for x in t[3:] if len(x.split()) > 1}


def leitor_de(l):
    guardado = {}

    def ler(n):
        if n not in guardado:
            b = l.ler(n, "dlg")
            guardado[n] = dialogo(b) if b else None
        return guardado[n]
    return ler


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("--tabela", default="25dialog")
    a.add_argument("--tudo", action="store_true", help="mostra tambem quem sai sempre")
    a = a.parse_args()
    from lojas_itens import Leitor
    l = Leitor(a.copia)
    ler, t, antes = leitor_de(l), tabela(l, a.tabela), tabela(l, "pdialog")
    ruim, conta_ = 0, {"SAI": 0, "DEPENDE": 0, "PRENDE": 0, "sem despedida": 0, "sem dialogo": 0}
    for q, arq in t.items():
        if not ler(arq):
            conta_["sem dialogo"] += 1
            perdeu = bool(arq.strip("*")) and bool(ler(antes.get(q, "")))  # "****" = a tabela diz que nao ha
            ruim += perdeu
            print(f"{q}: o dialogo {arq} nao existe" + (", e o do pdialog existe: FALTA" if perdeu else " (a tabela diz que nao ha)" if not arq.strip("*") else " (nem o do pdialog)"))
            continue
        pior, linhas = "sem despedida", []
        for onde, area in {**LUGARES, **SEM_VOLTA}.items():
            for c in CAPITULOS:
                for i, v, d in despedidas(ler, arq, c, area):
                    nome = {True: "SAI", None: "DEPENDE", False: "PRENDE"}[v]
                    if onde in LUGARES:
                        pior = max(pior, nome, key=("sem despedida", "SAI", "DEPENDE", "PRENDE").index)
                    if v is not True:
                        linhas.append(f"   {nome} {onde} ({area}), capitulo {c}, estado {i}" + (f": {'; '.join(sorted(d))}" if d else ""))
        conta_[pior] += 1
        ruim += pior == "PRENDE"
        if a.tudo or pior != "SAI":
            print(f"{q} ({arq}): {pior}", *linhas, sep="\n")
    print(f"{len(t)} linhas no {a.tabela}: " + ", ".join(f"{k} {v}" for k, v in conta_.items()))
    sys.exit(bool(ruim))


if __name__ == "__main__":
    main()
