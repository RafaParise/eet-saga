#!/usr/bin/env python3
"""provar_desfile.py - P168, numa COPIA: os componentes por que nenhuma prova passou entram em cena, um depois do outro, com o que cada um tem de seu

A lista sai de cobertura_componentes.py. De cada componente vao ate MAX coisas de cada tipo: criatura (nasce, vive 2 s e some), item (vai para a mochila), feitico (lancado no chao), loja (abre e fecha),
conversa (com a criatura dona dela, respostas variadas) e area (a equipe entra). Roteiro vale pela area ou pela criatura que o usa. Cada acao se anuncia no log ANTES de acontecer:
se o jogo cair ou prender, a ultima anunciada e a culpada; ela repete sozinha para confirmar, e as outras seguem noutra partida. No fim grava, recarrega e segue andando.
Prova que o componente nao derruba nem prende o jogo; o efeito certo de cada um e das outras provas. Com UVABRIU ligado, a cobertura passa a contar estas partidas.
Uso: python3 provar_desfile.py COPIA DESTINO --abertos PASTA [--por-partida 60] [--plano]     --plano: so diz o que iria e o que nao tem como ir, sem jogo
Saida 0 = tudo passou; 1 = alguma acao derrubou ou prendeu o jogo duas vezes; 2 = partida sem prova. Interrompida, continua de DESTINO/resultado.json.
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cobertura_componentes as cc  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_cancoes as can  # noqa: E402
import provar_estresse_recrutas as pe  # noqa: E402
import provar_gatilhos_iwd as gi  # noqa: E402
from lojas_itens import Leitor, res  # noqa: E402

E = p.r.eval_
CASA, MAX = "AR0300", 2
ORDEM = ("cre", "itm", "spl", "sto", "dlg", "are")  # a area por ultimo: a equipe so sai de casa depois do resto
ROTEIROS = (0x248, 0x250, 0x258, 0x260, 0x268)


def donos(l):
    """({roteiro ou conversa: [criatura]}, {roteiro: [area]}, {criatura: nome interno})"""
    cria, areas, nomes = collections.defaultdict(list), collections.defaultdict(list), {}
    for n in l.nomes("cre"):
        b = l.ler(n, "cre")
        if len(b) < 0x2D4:
            continue
        nomes[n] = res(b[0x280:0x2A0])
        for o in ROTEIROS:
            cria[res(b[o:o + 8]).lower() + ".bcs"].append(n)
        cria[res(b[0x2CC:0x2D4]).lower() + ".dlg"].append(n)
    for n in l.nomes("are"):
        b = l.ler(n, "are")
        if len(b) >= 0x9C:
            areas[res(b[0x94:0x9C]).lower()].append(n)
    return cria, areas, nomes


def acoes(arquivos, tem, cria, areas, nomes, quantos=MAX):
    """[(tipo, nome, criatura)] do componente, ate `quantos` por tipo. tem = {tipo: nomes que existem no jogo}"""
    por = collections.defaultdict(list)
    for a in sorted(arquivos):
        n, _, t = a.rpartition(".")
        if t in ("cre", "itm", "spl", "sto", "are") and n in tem[t]:
            por[t].append((t, n, nomes.get(n, "") if t == "cre" else ""))
        elif t == "bcs":
            por["are"] += [("are", x, "") for x in areas.get(n, [])[:1]]
            por["cre"] += [("cre", x, nomes[x]) for x in cria.get(a, [])[:1]]
        elif t == "dlg":
            por["dlg"] += [("dlg", n, x) for x in cria.get(a, []) if nomes[x]][:1]
    return [x for t in ORDEM for x in list(dict.fromkeys(por[t]))[:quantos]]


def fase(x, nomes):
    """[(ms, lua)] de uma acao"""
    t, n, quem = x
    some = lambda q: (300, E(f'ActionOverride("{q}",DestroySelf())')) if q else (300, "")  # noqa: E731
    if t == "cre":
        return [(2000, f"uvC:CreateCreature('{n}')"), some(quem)]
    if t == "itm":
        return [(400, E(f'ActionOverride(Player1,GiveItemCreate("{n}",Myself,1,0,0))'))]
    if t == "spl":
        return [(2500, E(f'ActionOverride(Player1,ForceSpellPointRES("{n}",[1500.1500]))'))]
    if t == "sto":
        return [(3500, E(f'ActionOverride(Player1,StartStore("{n}",Player1))')), (1500, "e:SelectEngine(worldScreen)")]
    if t == "dlg":
        return [(800, f"uvC:CreateCreature('{quem}')"), (9000, E(f'ActionOverride("{nomes[quem]}",StartDialogOverride("{n}",Player1))')), some(nomes[quem])]
    return [(8000, f"uvC:MoveToArea('{n.upper()}')")]


def fases(lote, nomes):
    """lote = [(numero, acao)]"""
    out = [(9000, f"uvA('SetGlobal(\"UVP168\",\"GLOBAL\",1)') uvC:MoveToArea('{CASA}')"), *gi.IMORTAL]
    for i, x in sorted(lote, key=lambda y: ORDEM.index(y[1][0])):
        fs = fase(x, nomes)
        out += [(ms, (f"uvLog('vai {i}') " if k == 0 else "") + E("EndCutSceneMode()") + " " + y) for k, (ms, y) in enumerate(fs)]
    salva = E(f'SetGlobal("{pe.MARCA}","GLOBAL",1)') + " " + E("SaveGame(1)")
    out += [(1500, "uvLog('acabou') " + E("EndCutSceneMode()")), (6000, salva), (300, "uvLog('gravou')"), (1000, E('SetGlobal("UVSUJO","GLOBAL",1)')),
            (14000, "loadScreen:LoadGame('000000001-(Abdel)-Gravação-Rápida')"), (1000, "uvLog('voltou ' .. uvLe('UVSUJO') .. ' ' .. uvLe(uvMarcaDoBloco))")]
    return [(ms, "uvSolta() " + y) for ms, y in out] + [(300, "uvLog('fim')")]


def passos(lote):
    # a linha acaba no numero: com [^0-9] depois dele a marca nunca vinha e o jogo era morto aos 80 s, como se tivesse caido (25/12)
    t = "".join(f"log:UVREF.vai.{i}$ " * 2 for i, _ in sorted(lote, key=lambda y: ORDEM.index(y[1][0])))
    return t + "log:UVREF.acabou log:UVREF.gravou saves:s,1 log:UVREF.voltou log:UVREF.fim"


def julgar(linhas, lote):
    """({numero que passou}, numero culpado ou None, por que). Sem o fim, a ultima acao anunciada e a culpada; com todas anunciadas, a culpa e do conjunto (gravar ou recarregar)"""
    foi = [int(m[1]) for x in linhas if (m := re.match(r"vai (\d+)$", x))]
    if any(re.match(r"voltou 0(\.0)? 1(\.0)?$", x) for x in linhas) and "fim" in linhas:
        return set(foi), None, ""
    if "acabou" in linhas:
        return set(foi), None, "gravar e recarregar nao fechou"
    return set(foi[:-1]), foi[-1] if foi else None, "o jogo caiu ou prendeu" if foi else "a partida nem comecou"


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path)
    a.add_argument("--abertos", type=Path, required=True)
    a.add_argument("--base", type=Path, default=can.BASE)
    a.add_argument("--por-partida", type=int, default=60)
    a.add_argument("--plano", action="store_true")
    a = a.parse_args(argv)
    l, a.destino = Leitor(a.copia), a.destino.resolve()
    cria, areas, nomes = donos(l)
    tem = {t: set(l.nomes(t)) for t in ("cre", "itm", "spl", "sto", "are")}
    guarda = a.destino / "resultado.json"
    if guarda.exists():
        plano = json.loads(guarda.read_text(encoding="utf-8"))
    else:
        comps = cc.componentes(a.copia)
        faltam = {(x["mod"], x["comp"]) for x in cc.cruzar(comps, cc.abertos(a.abertos), {}) if x["estado"] in ("NENHUMA", "GERAL")}
        plano = {f"{m}:{n}": {"nome": nome, "acoes": [[*x, ""] for x in acoes(arq, tem, cria, areas, nomes)]} for m, n, nome, arq in comps if (m, n) in faltam}
    sem = [f"{k} {x['nome'][:70]}" for k, x in plano.items() if not x["acoes"]]
    todas = [z for x in plano.values() for z in x["acoes"]]
    print(f"{len(plano)} componentes sem prova; {len(plano) - len(sem)} desfilam em {len(todas)} acoes {dict(collections.Counter(z[0] for z in todas))}; {len(sem)} nao tem o que por em cena:")
    print(*("  " + x for x in sem), sep="\n")
    if a.plano:
        return 0
    a.destino.mkdir(parents=True, exist_ok=True)
    grava = lambda: guarda.write_text(json.dumps(plano, indent=1, ensure_ascii=False), encoding="utf-8")  # noqa: E731
    grava()
    sem_prova = 0
    while abertas := [(i, z) for i, z in enumerate(todas) if z[3] in ("", "suspeita")]:
        suspeita = next(((i, z) for i, z in abertas if z[3] == "suspeita"), None)
        lote = [(i, tuple(z[:3])) for i, z in ([suspeita] if suspeita else abertas[:a.por_partida])]
        nome = f"{'so' if suspeita else 'lote'}{lote[0][0]}"
        try:
            linhas = p.rodar(a.copia, a.destino, {nome: fases(lote, nomes)}, {nome: passos(lote)}, base=a.base, ganchos={**pe.GANCHOS, **p.CAPITULO}, juntos=1, extra=pe.AJUDA + f"uvMarcaDoBloco = '{pe.MARCA}'\n", prazo=900)[nome]
        except p.subprocess.TimeoutExpired:
            linhas = pe.linhas_de(a.destino / nome)
        foi, culpado, motivo = julgar(linhas, lote)
        for i in foi:
            todas[i][3] = "passou"
        if culpado is not None:
            todas[culpado][3] = "DERRUBOU" if suspeita else "suspeita"
        grava()
        print(f"{nome}: {len(foi)} de {len(lote)} passaram" + (f"; {motivo}: {todas[culpado][:3] if culpado is not None else ''}" if motivo else ""), flush=True)
        if culpado is None and motivo:
            sem_prova += 1
            if not foi:
                print("SEM PROVA: parei para nao repetir a mesma falha")
                return 2
    ruins = [(k, z) for k, x in plano.items() for z in x["acoes"] if z[3] == "DERRUBOU"]
    print(*(f"DERRUBOU: {k} {plano[k]['nome'][:60]}: {z[:3]}" for k, z in ruins), sep="\n")
    print(f"{sum(z[3] == 'passou' for z in todas)} de {len(todas)} acoes passaram; {len(ruins)} derrubaram ou prenderam; {sem_prova} partidas sem gravar e recarregar")
    return 1 if ruins else 2 if sem_prova else 0


if __name__ == "__main__":
    sys.exit(main())
