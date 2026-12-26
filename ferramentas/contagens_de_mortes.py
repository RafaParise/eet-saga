#!/usr/bin/env python3
"""contagens_de_mortes.py - P169/P174: todo roteiro que espera N mortes, contra quantas criaturas o jogo tem para morrer (so le o jogo)

O relato que motivou: a defesa de Kuldahar (IWD2) nao acaba, porque sete grupos precisam bater a conta exata. O mesmo desenho esta na ponte de Shaengarne, nos zumbis de Wenric e em outros.
Conta duas formas: SPRITE_IS_DEADx (o motor soma 1 por morto de nome x) e contador proprio, somado por roteiro da criatura (IncrementGlobal).
  FALTA   pede mais mortes do que ha criaturas nas areas, e nenhum roteiro ou conversa cria mais: nunca fecha
  JUSTO   pede exatamente todas: uma que suma sem morrer (fuga, prisao, petrificada e quebrada) prende a cena. Nao e defeito: e a lista do que vale jogar
Uso: python3 contagens_de_mortes.py [JOGO] [--json ARQ] [--justos] [--conferir]    --conferir: saida 1 se houver FALTA sem linha em docs/contagens-motivos.json ("variavel": "motivo")
"""
import argparse
import collections
import concurrent.futures
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import historia_intacta as h  # noqa: E402
from gatilhos_chefes import CRIA, ids  # noqa: E402
from lojas_itens import Leitor, res  # noqa: E402

MOTIVOS = Path(__file__).resolve().parent.parent / "docs/contagens-motivos.json"
MORTO = "sprite_is_dead"
VIVO = "(sem morte)"  # contador que alguem soma sem morrer: fase, fala, rodada
NOME_DO_MAPA = 0x8  # bandeira do ator: o nome do mapa vale no lugar do nome interno da ficha
limpo = lambda s: s.lower().replace(" ", "")  # noqa: E731  (o motor tira o espaco ao gravar e ao ler)


def ler(args):
    """dos roteiros: pedidos [(variavel, area, quantas, roteiro)], quem soma {variavel: {roteiro}}, quem poe valor {variavel: maior}, quem e criado {ficha: {roteiro}}"""
    jogo, nomes = args
    l = Leitor(jogo)
    trig, act = ids(l, "trigger"), ids(l, "action")
    pede, soma, poe, cria = [], collections.defaultdict(set), {}, collections.defaultdict(set)
    for n in nomes:
        for trs, resp in h.bcs(l.ler(n, "bcs")):
            for x in trs:
                m = re.match(r'(\d+) (-?\d+) (\d+) .*?"([^"]*)" "([^"]*)"', x)
                if m and (k := pedido(trig.get(int(m[1]), ""), int(m[2]), m[3] == "1")):
                    pede.append((limpo(m[4][6:]), m[4][:6].lower(), k, n))
            morre = any((m := re.match(r"(\d+) (-?\d+) (\d+)", x)) and m[3] == "0" and trig.get(int(m[1]), "") in ("die", "died", "statecheck", "dead") for x in trs)
            for x in (a for _, z in resp for a in z):
                m, textos = re.match(r"(\d+)OB", x), re.findall(r'"([^"]*)"', x)
                nome, alvo = act.get(int(m[1]), "") if m else "", next((t for t in textos if t), "")
                if nome == "incrementglobal":
                    soma[limpo(alvo[6:])].add(n if morre else VIVO)
                elif nome == "setglobal":
                    q = int(re.split(r"OB ", x)[-1].split('"')[0].split()[0])
                    poe[limpo(alvo[6:])] = max(q, poe.get(limpo(alvo[6:]), 0))
                elif CRIA.search(nome):
                    for t in textos:
                        cria[t.lower()].add(n)
    return pede, dict(soma), poe, dict(cria)


def pedido(nome, n, nao):
    """quantas mortes o gatilho exige, ou 0 se ele nao exige um minimo de duas"""
    if nao:
        return n if nome == "globallt" and n > 1 else 0
    return {"global": n, "globalgt": n + 1}.get(nome, 0) if n > 0 and (nome == "globalgt" or n > 1) else 0


def gente(l):
    """({nome interno: quantos atores}, {roteiro: quantos atores}, {nome interno: {fichas}}, {roteiro: {fichas}})"""
    nome, roteiros = {}, {}
    fichas, usa = collections.defaultdict(set), collections.defaultdict(set)
    for n in l.nomes("cre"):
        d = l.ler(n, "cre")
        if len(d) < 0x2D4:
            continue
        nome[n.lower()], roteiros[n.lower()] = limpo(res(d[0x280:0x2A0])), {res(d[o:o + 8]).lower() for o in range(0x248, 0x270, 8)} - {"", "none"}
        fichas[nome[n.lower()]].add(n.lower())
        for r in roteiros[n.lower()]:
            usa[r].add(n.lower())
    por_nome, por_roteiro = collections.Counter(), collections.Counter()
    for a in l.nomes("are"):
        d = l.ler(a, "are")
        if len(d) < 0x9C:
            continue
        o, n = struct.unpack_from("<IH", d, 0x54)
        for i in range(n):
            r = d[o + 272 * i:o + 272 * (i + 1)]
            if len(r) < 272:
                break
            f = res(r[0x80:0x88]).lower()
            mapa = limpo(r[:32].split(b"\0")[0].decode("latin-1"))
            por_nome[mapa if struct.unpack_from("<I", r, 0x28)[0] & NOME_DO_MAPA else nome.get(f, "")] += 1
            do_mapa = {res(r[q:q + 8]).lower() for q in range(0x50, 0x80, 8)} - {"", "none"}
            for x in do_mapa | roteiros.get(f, set()):
                por_roteiro[x] += 1
    return por_nome, por_roteiro, fichas, usa


def medir(pede, soma, poe, cria, por_nome, por_roteiro, fichas, usa):
    """[(FALTA|JUSTO|folga, variavel, pede, ha, roteiros que pedem)]; contador que nao e de criatura fica fora"""
    out = {}
    for v, _, k, rot in pede:
        if v.startswith(MORTO):
            q = v[len(MORTO):]
            ha, criados = por_nome[q], any(f in cria for f in fichas.get(q, ())) or v in poe and poe[v] > 0 or v in soma
        else:
            donos = soma.get(v, set())
            if not donos or VIVO in donos or not any(por_roteiro[r] or usa.get(r) for r in donos) or poe.get(v, 0) > 1:
                continue
            ha, criados = sum(por_roteiro[r] for r in donos), any(f in cria for r in donos for f in usa.get(r, ())) or any(not por_roteiro[r] and not usa.get(r) for r in donos)
        z = "FALTA" if k > ha and not criados else "JUSTO" if k == ha and not criados else "folga"
        a = out.setdefault((v, k), [z, ha, set()])
        a[2].add(rot)
    return sorted((z, v, k, ha, sorted(r)) for (v, k), (z, ha, r) in out.items())


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path, nargs="?", default=Path.home() / "Jogos/EET-iwd/eet")
    ap.add_argument("--json", type=Path)
    ap.add_argument("--justos", action="store_true")
    ap.add_argument("--conferir", action="store_true")
    a = ap.parse_args(argv)
    l = Leitor(a.jogo)
    nomes = l.nomes("bcs")
    pede, soma, poe, cria = [], collections.defaultdict(set), {}, collections.defaultdict(set)
    with concurrent.futures.ProcessPoolExecutor(4) as ex:
        for p, s, q, c in ex.map(ler, [(a.jogo, nomes[i::16]) for i in range(16)]):
            pede += p
            for k, v in s.items():
                soma[k] |= v
            for k, v in c.items():
                cria[k] |= v
            for k, v in q.items():
                poe[k] = max(v, poe.get(k, 0))
    for n in l.nomes("dlg"):
        d = l.ler(n, "dlg")
        for x in re.findall(rb'(?i)(?:creat|spawn)\w*\s*\(\s*"([^"]+)"', d):
            cria[x.decode("latin-1").lower()].add(f"{n}.dlg")
        for x in re.findall(rb'(?i)incrementglobal\s*\(\s*"([^"]+)"', d):
            soma[limpo(x.decode("latin-1"))].add(f"{n}.dlg")
    z = medir(pede, soma, poe, cria, *gente(l))
    mot = json.loads(MOTIVOS.read_text(encoding="utf-8")) if MOTIVOS.exists() else {}
    falta = [x for x in z if x[0] == "FALTA"]
    sem = [x for x in falta if x[1] not in mot]
    print(f"{len(z)} contagens; {len(falta)} pedem mais mortes do que ha criaturas ({len(falta) - len(sem)} com motivo); {sum(x[0] == 'JUSTO' for x in z)} pedem todas")
    for t, v, k, ha, r in sem + ([x for x in z if x[0] == "JUSTO"] if a.justos else []):
        print(f"  {t}: {v} pede {k}, ha {ha} <- {', '.join(r[:4])}")
    if a.json:
        a.json.write_text(json.dumps(z, ensure_ascii=False, indent=1), encoding="utf-8")
    return 2 if not z else int(a.conferir and bool(sem))


if __name__ == "__main__":
    sys.exit(main())
