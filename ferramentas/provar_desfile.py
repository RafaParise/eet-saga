#!/usr/bin/env python3
"""provar_desfile.py - P168, numa COPIA: os componentes por que nenhuma prova passou entram em cena, um depois do outro, com o que cada um tem de seu

A lista sai de cobertura_componentes.py. De cada componente vao ate MAX coisas de cada tipo: criatura (nasce, vive 2 s e some), item (vai para a mochila), feitico (lancado no chao), loja (abre e fecha),
conversa (com a criatura dona dela, respostas variadas) e area (a equipe entra). Roteiro vale pela area ou pela criatura que o usa. Cada acao se anuncia no log ANTES de acontecer:
se o jogo cair ou prender, a ultima anunciada e a culpada; ela repete sozinha para confirmar, e as outras seguem noutra partida. No fim grava, recarrega e segue andando.
Nao cair nao basta: cada acao tem de DEIXAR MARCA (a area guarda uma variavel dela, lida no save; a criatura obedece uma ordem; a loja abre; a conversa fala). Em 26/12 a loja que o ferreiro
abriu numa conversa ficou na tela, o mundo parou, e 26 areas seguidas "passaram" sem ninguem entrar nelas. Tela que fica aberta agora e fechada antes da acao seguinte. Sem marca, repete uma vez.
Prova que o componente nao derruba nem prende o jogo; o efeito certo de cada um e das outras provas. Com UVABRIU ligado, a cobertura passa a contar estas partidas.
Uso: python3 provar_desfile.py COPIA DESTINO --abertos PASTA [--por-partida 60] [--plano]     --plano: so diz o que iria e o que nao tem como ir, sem jogo
Saida 0 = tudo passou; 1 = alguma acao derrubou ou prendeu o jogo duas vezes; 2 = partida sem prova ou acao que nao aconteceu. Interrompida, continua de DESTINO/resultado.json.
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
import historia_intacta as hi  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_cancoes as can  # noqa: E402
import provar_estresse_recrutas as pe  # noqa: E402
import provar_gatilhos_iwd as gi  # noqa: E402
from lojas_itens import Leitor, res  # noqa: E402
from provar_passagem import ler_sav  # noqa: E402

E = p.r.eval_
CASA, MAX = "AR0300", 2
ORDEM = ("cre", "itm", "spl", "sto", "dlg", "are")  # a area por ultimo: a equipe so sai de casa depois do resto
ABERTURA = "ar0602"  # a masmorra de Irenicus comeca numa cena que toma os itens e para o relogio da prova: vai por ultimo, e o Esc a encurta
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
        if len(n) > 8:  # o motor so le 8 letras: nome maior e marcador de mod (dw#marker_file), que jogo nenhum usa
            continue
        if t in ("cre", "itm", "spl", "sto", "are") and n in tem[t]:
            por[t].append((t, n, nomes.get(n, "") if t == "cre" else ""))
        elif t == "bcs":
            por["are"] += [("are", x, "") for x in areas.get(n, [])[:1]]
            por["cre"] += [("cre", x, nomes[x]) for x in cria.get(a, [])[:1]]
        elif t == "dlg":
            por["dlg"] += [("dlg", n, x) for x in cria.get(a, []) if nomes[x]][:1]
    return [x for t in ORDEM for x in list(dict.fromkeys(por[t]))[:quantos]]


def chave_da_conversa(estados):
    """o que ligar para a conversa abrir: [] = nada; None = nenhum estado abre sozinho, ela so entra pela conversa de outro"""
    serve = []
    for _, cond, _ in estados:
        z = [x.strip() for x in cond.split("\n") if x.strip()]
        if not z:
            continue  # estado sem condicao nunca comeca conversa: so se chega nele por outro
        pede = [re.fullmatch(r'Global\("([^"]+)","GLOBAL",(-?\d+)\)', x, re.I) for x in z]
        abre = [bool(re.fullmatch(r"True\(\)|NumTimesTalkedTo\(0\)", x, re.I)) for x in z]
        serve.append([f'SetGlobal("{m[1]}","GLOBAL",{m[2]})' for m in pede if m] if all(m or a for m, a in zip(pede, abre)) else None)
    if not serve:
        return None
    return min((x for x in serve if x is not None), key=len, default=[])


AJUDA = pe.AJUDA + """
-- loja aberta por conversa ou roteiro: o mundo para atras dela, como para o jogador, ate alguem sair
function uvMundo() if e:GetActiveEngine() ~= worldScreen then uvLog('tela esquecida: fechei') e:SelectEngine(worldScreen) end end
"""


def fase(x, nomes, i=0, chaves={}):  # noqa: B006 (so leitura)
    """[(ms, lua)] de uma acao; a marca de que ela aconteceu e UVD<i>, ou a linha no log"""
    t, n, quem = x
    some = lambda q: (300, E(f'ActionOverride("{q}",DestroySelf())')) if q else (300, "")  # noqa: E731
    if t == "cre":
        marca = [(400, E(f'ActionOverride("{quem}",SetGlobal("UVD{i}","GLOBAL",1))')), (1300, f"uvLog('nasceu {i} ' .. uvLe('UVD{i}'))")] if quem else [(1700, "")]
        return [(400, f"uvC:CreateCreature('{n}')"), *marca, some(quem)]
    if t == "itm":
        return [(400, E(f'ActionOverride(Player1,GiveItemCreate("{n}",Myself,1,0,0))'))]
    if t == "spl":
        return [(2500, E(f'ActionOverride(Player1,ForceSpellPointRES("{n}",[1500.1500]))'))]
    if t == "sto":
        return [(3500, E(f'ActionOverride(Player1,StartStore("{n}",Player1))')), (1500, f"if e:GetActiveEngine() == storeScreen then uvLog('loja {i}') end e:SelectEngine(worldScreen)")]
    if t == "dlg":
        return [(800, " ".join([E(y) for y in chaves.get(n) or []] + [f"uvC:CreateCreature('{quem}')"])), (9000, E(f'ActionOverride("{nomes[quem]}",StartDialogOverride("{n}",Player1))')), some(nomes[quem])]
    aqui = E(f'ActionOverride(Player1,SetGlobal("UVD{i}","MYAREA",1))')  # duas vezes: a area que leva a equipe embora e a que demora a abrir
    onde = "uvLog('tela do mundo ' .. tostring(e:GetActiveEngine() == worldScreen) .. ' conversa ' .. tostring(Infinity_IsMenuOnStack('WORLD_DIALOG')) .. ' parado ' .. tostring(worldScreen:CheckIfPaused()))"
    return [(3000, f"uvC:MoveToArea('{n.upper()}')"), (4000, aqui), (1000, aqui + " " + onde)]


def em_ordem(lote):
    return sorted(lote, key=lambda y: (ORDEM.index(y[1][0]), y[1][1].lower() == ABERTURA))


def fases(lote, nomes, chaves={}):  # noqa: B006 (so leitura)
    """lote = [(numero, acao)]"""
    out = [(9000, f"uvA('SetGlobal(\"UVP168\",\"GLOBAL\",1)') uvC:MoveToArea('{CASA}')"), *gi.IMORTAL]
    for i, x in em_ordem(lote):
        fs = fase(x, nomes, i, chaves)
        out += [(ms, (f"uvMundo() uvLog('vai {i}') " if k == 0 else "") + E("EndCutSceneMode()") + " " + y) for k, (ms, y) in enumerate(fs)]
    salva = E(f'SetGlobal("{pe.MARCA}","GLOBAL",1)') + " " + E("SaveGame(1)")
    out += [(1500, "uvMundo() uvLog('acabou') " + E("EndCutSceneMode()")), (6000, salva), (300, "uvLog('gravou')"), (1000, E('SetGlobal("UVSUJO","GLOBAL",1)')),
            (14000, "uvMundo() loadScreen:LoadGame('000000001-(Abdel)-Gravação-Rápida')"), (1000, "uvLog('voltou ' .. uvLe('UVSUJO') .. ' ' .. uvLe(uvMarcaDoBloco))")]
    return [(ms, "uvSolta() " + y) for ms, y in out] + [(300, "uvLog('fim')")]


def passos(lote):
    # a linha acaba no numero: com [^0-9] depois dele a marca nunca vinha e o jogo era morto aos 80 s, como se tivesse caido (25/12)
    marcas, t = [(f"UVREF.vai.{i}$", x) for i, x in em_ordem(lote)] + [("UVREF.acabou", None)], ""
    for k, (m, _) in enumerate(marcas):
        cena = k and marcas[k - 1][1][1].lower() == ABERTURA
        t += f"espera:6 pula:{m} " if cena else ""
        t += f"log:{m} " * (2 if m != "UVREF.acabou" else 1)
    return t + "log:UVREF.gravou saves:s,1 log:UVREF.voltou log:UVREF.fim"


def julgar(linhas, lote):
    """({numero que passou}, numero culpado ou None, por que). Sem o fim, a ultima acao anunciada e a culpada; com todas anunciadas, a culpa e do conjunto (gravar ou recarregar)"""
    foi = [int(m[1]) for x in linhas if (m := re.match(r"vai (\d+)$", x))]
    if any(re.match(r"voltou 0(\.0)? 1(\.0)?$", x) for x in linhas) and "fim" in linhas:
        return set(foi), None, ""
    if "acabou" in linhas:
        return set(foi), None, "gravar e recarregar nao fechou"
    return set(foi[:-1]), foi[-1] if foi else None, "o jogo caiu ou prendeu" if foi else "a partida nem comecou"


def areas_do_sav(b):
    """{area em minusculas: arquivo} de um BALDUR.SAV"""
    return {n[:-4].lower(): x for n, x in ler_sav(b).items() if n.endswith(".ARE")}


def visitadas(areas):
    """{numero da acao: area onde a marca UVD<numero> ficou}"""
    out = {}
    for nome, b in areas.items():
        o, n = struct.unpack_from("<II", b, 0x88)
        for k in range(n):
            if m := re.fullmatch(r"UVD(\d+)", res(b[o + 84 * k:o + 84 * k + 32]).upper()):
                out.setdefault(int(m[1]), set()).add(nome)
    return out


def onde_parou(gam):
    """a area em que a equipe estava quando gravou"""
    o, n = struct.unpack_from("<II", gam, 0x20)
    return res(gam[o + 0x18:o + 0x20]).lower() if n else ""


def com_o_lugar(onde, lote, lugar):
    """a area de encontro some do save com a marca dentro (26/12: bg5600, bg5601, ar0042, ar0043): da ultima area da partida, vale tambem o lugar da equipe"""
    ultima = next((i for i, x in reversed(em_ordem(lote)) if x[0] == "are"), None)
    return {**onde, ultima: onde.get(ultima, set()) | {lugar}} if ultima is not None and lugar else onde


def aconteceu(linhas, lote, onde):
    """{numero: True, False ou None = sem como saber} pela marca de cada acao. onde = visitadas() do save, ou None se a partida nao gravou"""
    out, vez = {}, None
    trecho = collections.defaultdict(list)
    for x in linhas:
        vez = int(m[1]) if (m := re.match(r"vai (\d+)$", x)) else None if x == "acabou" else vez
        trecho[vez].append(x)
    for i, (t, n, quem) in lote:
        z = trecho.get(i, [])
        if t == "cre":
            out[i] = any(re.match(rf"nasceu {i} 1(\.0)?$", x) for x in z) if quem else None
        elif t == "sto":
            out[i] = f"loja {i}" in z
        elif t == "dlg":
            out[i] = any(x.startswith("fala ") and len(x) > 6 for x in z)
        elif t == "are":
            out[i] = None if onde is None else n.lower() in onde.get(i, ())
        else:
            out[i] = None
    return out


def proximas(abertas, quantas):
    """as areas vao em partidas so delas: em 26/12 as conversas deixavam a equipe presa e nenhuma das 17 areas depois delas abriu"""
    area = abertas[0][1][0] == "are"
    if area and abertas[0][1][3] == "de novo":  # sozinha, a equipe grava dentro dela
        return abertas[:1]
    return [y for y in abertas if (y[1][0] == "are") == area][:quantas]


def julgar_marcas(foi, marca, antes, tipos, caiu):
    """{numero: estado novo}. foi = as acoes que passaram sem queda, na ordem da partida. Sem marca, repete uma vez; a area perdida depois de outra perdida volta para a fila sem culpa: quem prendeu a equipe foi a de tras.
    Partida que caiu nao grava: as areas dela ficam como estavam"""
    out, presa = {}, False
    for i in foi:
        if marca[i] or marca[i] is None and tipos[i] != "are":
            out[i] = "passou"
        elif tipos[i] == "are" and (presa or caiu and marca[i] is None):
            out[i] = antes[i]
        else:
            out[i], presa = "nao aconteceu" if antes[i] == "de novo" else "de novo", presa or tipos[i] == "are"
    return out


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
    chaves = {n: chave_da_conversa(hi.dlg(l.ler(n, "dlg"))) for n in {x[:-4] for x in cria if x.endswith(".dlg")} if n}
    cria = {k: x for k, x in cria.items() if not k.endswith(".dlg") or chaves.get(k[:-4], []) is not None}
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
    while abertas := [(i, z) for i, z in enumerate(todas) if z[3] in ("", "suspeita", "de novo")]:
        suspeita = next(((i, z) for i, z in abertas if z[3] == "suspeita"), None)
        lote = [(i, tuple(z[:3])) for i, z in ([suspeita] if suspeita else proximas(abertas, a.por_partida))]
        nome = f"{'so' if suspeita else 'lote'}{lote[0][0]}"
        try:
            linhas = p.rodar(a.copia, a.destino, {nome: fases(lote, nomes, chaves)}, {nome: passos(lote)}, base=a.base, ganchos={**pe.GANCHOS, **p.CAPITULO}, juntos=1, extra=AJUDA + f"uvMarcaDoBloco = '{pe.MARCA}'\n", prazo=900)[nome]
        except p.subprocess.TimeoutExpired:
            linhas = pe.linhas_de(a.destino / nome)
        foi, culpado, motivo = julgar(linhas, lote)
        sav = next((a.destino / nome / "s").glob("000000001*/BALDUR.SAV"), None)
        marca = aconteceu(linhas, lote, com_o_lugar(visitadas(areas_do_sav(sav.read_bytes())), lote, onde_parou((sav.parent / "BALDUR.gam").read_bytes())) if sav else None)
        for i, x in julgar_marcas([i for i, _ in em_ordem(lote) if i in foi], marca, {i: todas[i][3] for i in foi}, {i: todas[i][0] for i in foi}, culpado is not None).items():
            todas[i][3] = x
        mudas = [i for i in foi if todas[i][3] != "passou"]
        if culpado is not None:
            todas[culpado][3] = "DERRUBOU" if suspeita else "suspeita"
        grava()
        print(f"{nome}: {len(foi) - len(mudas)} de {len(lote)} passaram" + (f"; sem marca: {[todas[i][1] for i in mudas]}" if mudas else "") + (f"; {motivo}: {todas[culpado][:3] if culpado is not None else ''}" if motivo else ""), flush=True)
        if culpado is None and motivo:
            sem_prova += 1
            if not foi:
                print("SEM PROVA: parei para nao repetir a mesma falha")
                return 2
    ruins = [(k, z) for k, x in plano.items() for z in x["acoes"] if z[3] == "DERRUBOU"]
    print(*(f"DERRUBOU: {k} {plano[k]['nome'][:60]}: {z[:3]}" for k, z in ruins), sep="\n")
    mudos = [(k, z) for k, x in plano.items() for z in x["acoes"] if z[3] == "nao aconteceu"]
    print(*(f"NAO ACONTECEU: {k} {plano[k]['nome'][:60]}: {z[:3]}" for k, z in mudos), sep="\n")
    print(f"{sum(z[3] == 'passou' for z in todas)} de {len(todas)} acoes passaram; {len(ruins)} derrubaram ou prenderam; {len(mudos)} nao aconteceram; {sem_prova} partidas sem gravar e recarregar")
    return 1 if ruins else 2 if sem_prova or mudos else 0


if __name__ == "__main__":
    sys.exit(main())
