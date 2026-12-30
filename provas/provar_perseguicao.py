#!/usr/bin/env python3
"""provar_perseguicao.py - P178, numa COPIA: no Icewind Dale 1 o inimigo alertado ia ate o 1o da equipe no mapa inteiro, mesmo invisivel (univo-core, 26/12/2026)

A equipe entra no Vale de Kuldahar (ID2000), o grupo de goblins e posto em alerta e a prova grava duas vezes, com 20 s no meio. Conta quantos goblins do roteiro GNTEAM1M sairam do lugar.
  invisivel-velho / invisivel-novo   o 1o da equipe invisivel: com o roteiro velho vem; com o consertado ficam
  visivel-velho / visivel-novo       sem invisibilidade: os dois perseguem
  vivo, morto, terceiro -velho e terceiro-novo   (so com --casos) o 1o invisivel; o 2o vivo, morto, ou morto com um 3o vivo
So vale a partida com o heroi vivo no fim e o tempo de jogo inteiro: em 26/12 ele morreu aos 12 s, o relogio parou e saiu "ninguem veio" (por isso os 400 de vida).
Uso: python3 provar_perseguicao.py COPIA DESTINO [--jogo iwd1|iwd2] [--casos A,B] [--so-comparar]     4 partidas, ~1 min cada
Saida 0 = certo; 1 = errado; 2 = falta prova.
"""
import argparse
import math
import shutil
import struct
import sys
from pathlib import Path

import provar_cenas_presas as c
import provar_risco as risco
from provar_magias_novas import forte  # noqa: E402

MAIOR, TEMPO = 60, 20
JOGOS = {"iwd1": ("ID2000", "gnteam1m", "MAP_GROUP_HOSTILE1", "consertos_sem_versao.tph"), "iwd2": ("IW2000", "00t04m", "TEAM_4", "consertos_perseguicao_iwd2.tph")}  # area, roteiro, alerta, conserto
AREA, ROTEIRO, ALERTA, TPH = JOGOS["iwd1"]
CASOS = {"invisivel-velho": True, "invisivel-novo": False, "visivel-velho": True, "visivel-novo": True}  # caso: os goblins tem de vir?
# P74, 27/12/2026: o 1o invisivel. "velho" = a copia como esta (com o 1530 e o 1580); "novo" soma o perseguicao_vivos.tph. Partida das 17h50: com o 2o morto e mais ninguem, os goblins
# nao vao ao corpo. Falta saber se ficam parados havendo um 3o vivo. vivo-velho e o controle: com o 2o vivo eles tem de vir, senao "ninguem veio" nao diz nada
MORTO, VIVOS = {"vivo-velho": True, "morto-velho": False, "terceiro-velho": False, "terceiro-novo": True}, "perseguicao_vivos.tph"
QUANTOS = {"vivo": 1, "morto": 1, "terceiro": 2}  # quantos entram na equipe alem do 1o


def fases(caso):
    some = c.E('ActionOverride(Player1,ReallyForceSpellRES("SPWI206",Myself))') if (caso in MORTO or caso.startswith("invisivel")) else "uvLog('a vista')"
    # IW2000: o orc Torak abre conversa na chegada e o relogio para (26/12/2026: 4 casos SEM PROVA, 0 s de jogo). O gancho responde, e ele sai antes de os outros serem alertados
    tira = [(3000, c.E('ActionOverride("Torak1",DestroySelf())'))] if AREA == "IW2000" else []
    mata = [(3000, c.E("ActionOverride(Player2,Kill(Myself))"))] if caso.startswith(("morto", "terceiro")) else []
    return [(1500, "if not uvC then uvC = C or CLUAConsole:new() end uvLog('comeca')"), (500, some), (9000, f"game:SelectAll() uvC:MoveToArea('{AREA}')"), *tira, (300, some + " uvLog('chegou')"), *mata,
            (2500, "game:SelectAll() game:CenterOnGroupLeader() " + c.E("SaveGame(1)")), (500, "uvLog('salvo1.')"), (20000, c.E(f'SetGlobal("{ALERTA}","{AREA}",1)')), (2500, c.E("SaveGame(1)")), (500, "uvLog('salvo2.')"), (500, "uvLog('fim')")]


PASSOS = "log:UVREF.chegou " * 3 + "foto:chegou log:UVREF.salvo1[.] saves:s1,1 log:UVREF.salvo2[.] saves:s2,1 foto:fim log:UVREF.fim"


def morto(g, i):
    o, = struct.unpack_from("<I", g, 0x20)
    cre, = struct.unpack_from("<I", g, o + 0x160 * i + 4)
    return bool(struct.unpack_from("<I", g, cre + 0x20)[0] & 0x800)


def todos_na_area(g):
    """todo VIVO da equipe esta em AREA no save (o morto fica sem area, NO_AREA)? O MoveToArea leva so quem esta selecionado: em 27/12 o 2o ficou para tras em 5 partidas, e "ninguem veio"
    nao dizia nada"""
    o, n = struct.unpack_from("<II", g, 0x20)
    return all(morto(g, i) or g[o + 0x160 * i + 0x18:o + 0x160 * i + 0x20].split(b"\0")[0].decode("latin1").upper() == AREA for i in range(n))


def segundo_morto(g):
    """o 2o da equipe esta no save, ainda na equipe, e morto (estado 0x800)? Morte com desmembramento tira da equipe e daria um 0 falso (aviso do parise-linux)"""
    return struct.unpack_from("<I", g, 0x24)[0] > 1 and morto(g, 1)


def ultimo_gam(pasta):
    s = max((x for x in Path(pasta).glob("000000001*") if (x / "BALDUR.gam").is_file()), key=lambda x: (len(x.name), x.name), default=None)
    return (s / "BALDUR.gam").read_bytes() if s else None


def lugares(pasta):
    """(onde esta o 1o da equipe, [posicao] dos goblins do roteiro, vida dele, tempo de jogo)"""
    # a mais nova pelo NOME ("-2" no fim): as duas chegam copiadas na mesma hora, e pela data saia a primeira (26/12/2026: dei "ninguem veio" com o heroi morto por eles)
    s = max((x for x in Path(pasta).glob("000000001*") if (x / "BALDUR.gam").is_file()), key=lambda x: (len(x.name), x.name), default=None)
    if not s:
        return None
    g = (s / "BALDUR.gam").read_bytes()
    o, = struct.unpack_from("<I", g, 0x20)
    eu = struct.unpack_from("<HH", g, o + 0x20)
    vida, tempo = struct.unpack_from("<h", g, struct.unpack_from("<I", g, o + 4)[0] + 0x24)[0], struct.unpack_from("<I", g, 8)[0]
    sav = next(z for z in s.iterdir() if z.name.lower() == "baldur.sav").read_bytes()
    are = next((a for n, a in risco.pi.area(sav).items() if n.upper() == AREA + ".ARE"), None)
    if are is None:
        return None
    o, n = struct.unpack_from("<IH", are, 0x54)
    out = []
    for z in range(o, o + 0x110 * n, 0x110):
        cre, = struct.unpack_from("<I", are, z + 0x88)
        ks = [are[q:q + 8].split(b"\0")[0].decode("latin1").lower() for q in (*(z + k for k in (0x50, 0x58, 0x60, 0x68, 0x70, 0x78)), *((cre + k for k in (0x248, 0x250, 0x258, 0x260, 0x268)) if cre else ()))]
        if ROTEIRO in ks:
            out.append(struct.unpack_from("<HH", are, z + 0x20))
    return eu, out, vida, tempo


def vieram(antes, depois):
    """(quantos sairam do lugar, quantos sao), ou None se o heroi morreu ou o relogio nao andou o bastante. O save muda a ordem das criaturas: quem saiu e a posicao que nao esta perto de nenhuma de antes"""
    if depois[2] <= 0 or depois[3] - antes[3] < TEMPO:
        return None
    return sum(all(math.dist(a, b) >= MAIOR for a in antes[1]) for b in depois[1]), len(depois[1])


def julgar(m, casos=None):
    for caso, vem in (casos or CASOS).items():
        v = m.get(caso)
        if not v or v[1] < 4:
            yield None, f"{caso}: {v}, heroi morto, tempo curto, goblins de menos ou sem save"
        else:
            yield (v[0] >= 3 if vem else v[0] == 0), f"{caso}: {v[0]} de {v[1]} goblins sairam do lugar"


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path)
    a.add_argument("--casos", default=",".join(CASOS))
    a.add_argument("--jogo", choices=JOGOS, default="iwd1", help="iwd2: orcs do Shaengarne (IW2000), roteiro 00T04M")
    a.add_argument("--so-comparar", action="store_true")
    a = a.parse_args(argv)
    global AREA, ROTEIRO, ALERTA, TPH
    AREA, ROTEIRO, ALERTA, TPH = JOGOS[a.jogo]
    copia = a.copia.resolve()
    if not copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    if not a.so_comparar:
        arq = ROTEIRO + ".bcs"
        de_mortos = set(a.casos.split(",")) <= MORTO.keys()
        if not de_mortos and set(a.casos.split(",")) & MORTO.keys():
            sys.exit("os casos do morto rodam sozinhos: neles o roteiro velho e outro")
        novo = c.consertados(copia, (arq,), VIVOS if de_mortos else TPH)[arq]
        alvo = next((x for x in (copia / "override").iterdir() if x.name.lower() == arq), copia / "override" / arq)
        velho = alvo.read_bytes() if alvo.exists() else None
        base = a.destino / "_base/000000007-Prova"
        shutil.rmtree(base, ignore_errors=True)
        shutil.copytree(c.p.BASE, base)
        gam = c.provar_boo.v.gam_de(base)
        b = gam.read_bytes()
        if de_mortos:  # o 2o da equipe, que vai morrer
            import provar_ida_ao_vale as ida
            v = c.provar_boo.v
            gente = v.criados(v.gam_de(ida.equipe()).read_bytes())
        gam.write_bytes(forte(b))
        try:
            for caso in a.casos.split(","):
                if de_mortos:
                    gam.write_bytes(forte(v.montar(b, gente[:QUANTOS[caso.split("-")[0]]])))
                if caso.endswith("novo"):
                    alvo.write_bytes(novo)
                elif velho is not None:
                    alvo.write_bytes(velho)
                else:
                    alvo.unlink(missing_ok=True)
                print(f"{caso}:", *c.p.rodar(copia, a.destino, {caso: fases(caso)}, {caso: PASSOS}, base=base, juntos=1, ganchos={**c.p.CAPITULO, "name 'WORLD_DIALOG_CONFIRM'": "uvFala()"})[caso], sep="\n   ", flush=True)
        finally:
            alvo.write_bytes(velho) if velho is not None else alvo.unlink(missing_ok=True)
    m, casos = {}, {k: v for k, v in {**CASOS, **MORTO}.items() if k in a.casos.split(",")}
    for caso in casos:
        x, y = lugares(a.destino / caso / "s1"), lugares(a.destino / caso / "s2")
        if x and y:
            print(f"   {caso}: equipe em {x[0]}, vida {y[2]}, {y[3] - x[3]} s de jogo; antes {sorted(x[1])[:5]}; depois {sorted(y[1])[:5]}")
            m[caso] = vieram(x, y)
            if caso in MORTO and not todos_na_area(ultimo_gam(a.destino / caso / "s2")):
                print(f"   {caso}: alguem da equipe ficou fora de {AREA}")
                m[caso] = None
            elif caso in MORTO and not caso.startswith("vivo") and not segundo_morto(ultimo_gam(a.destino / caso / "s2")):
                print(f"   {caso}: o 2o nao esta morto na equipe")
                m[caso] = None
    js = list(julgar(m, casos))
    print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'ERRADO'} {z}" for ok, z in js), sep="\n")
    return 2 if any(ok is None for ok, _ in js) else int(not all(ok for ok, _ in js))


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
