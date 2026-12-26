#!/usr/bin/env python3
"""provar_devolvidos.py - P87, numa COPIA: o que os componentes 1410, 1420 e 1430 devolvem, visto EM JOGO e lido no save (26/12/2026).

  baus     entra na masmorra de Irenicus e grava: os tres baus tem o item do mod E o original
  Kaishas  com tres anotacoes da Ilha Misteriosa abertas, a conversa vai pelas primeiras respostas ate a luta: nenhuma das tres fica
  liga     na Liga dos Mercadores, o protagonista ataca o Zorl (2o andar) sem ter falado com o Brandilar; no 3o, um doppelganger cai: as variaveis do original ficam gravadas e a morte conta (1430)
  Bodhi    com AsylumPlot em 40, a conversa vai ate o comeco da cacada: a 96655 vira feita e a 96656 abre
Uso: python3 provar_devolvidos.py COPIA DESTINO [--casos A,B] [--so-comparar]      4 partidas, ~4 min. Num jogo SEM os componentes tem de sair 1.
Saida 0 = como tem de ser; 1 = diferente; 2 = falta prova.
"""
import argparse
import struct
import sys
import zlib
from pathlib import Path

import prova_rapida as p
import provar_convite as cv
import provar_reforma as r
from baus_originais import baus
from provar_familiar import variaveis

E = r.eval_
VOLTAM = {"Table 1": ["BOW03", "BOW05"], "Crate 3": ["BOW03", "BOW05"], "Chest 4": ["BOW05", "SCRL3G"]}
ABERTA, FEITA = 1, 2  # secao da anotacao no .gam
NOTAS = (226940, 227196, 227438)
LIGA = {"HELPBRANDILAR": 2, "HELPALDETH": 1, "ZORLIRELENTHOSTILE": 1}


def do_sav(b, nome):
    """o arquivo NOME de dentro de um BALDUR.SAV"""
    o = 8
    while o + 12 < len(b):
        n = struct.unpack_from("<I", b, o)[0]
        quem = b[o + 4:o + 4 + n].split(b"\0")[0].decode("latin1")
        _tam, z = struct.unpack_from("<II", b, o + 4 + n)
        o += 12 + n
        if quem.upper() == nome:
            return zlib.decompress(b[o:o + z])
        o += z
    return None


def diario(g):
    """{texto: secao} das anotacoes de um BALDUR.gam"""
    n, o = struct.unpack_from("<II", g, 0x4C)
    return {struct.unpack_from("<I", g, o + 12 * k)[0]: g[o + 12 * k + 10] for k in range(n)}


def fases():
    olha = "game:SelectAll() game:CenterOnGroupLeader() "
    comeca = (1500, "if not uvC then uvC = C or CLUAConsole:new() end")
    baus_ = [comeca, (9000, "game:SelectAll() uvC:MoveToArea('AR0602')"), (4000, olha + E("SaveGame(1)")), (500, "uvLog('fim')")]

    def fala(quem, antes, espera):
        return [comeca, (2500, " ".join(E(x) for x in antes)), (4000, olha + E("SaveGame(1)")), (500, "uvLog('antes')"),
                (2500, E(f'CreateCreatureObjectOffset("{quem}",Player1,[60.40])')), (espera, E(f'ActionOverride("{quem}",StartDialogNoSet(Player1))')),
                (1500, "uvLog('falou') " + E(f'ActionOverride("{quem}",DestroySelf())')), (4000, olha + E("SaveGame(1)")), (500, "uvLog('fim')")]
    liga = [comeca, (9000, E('SetGlobal("Chapter","GLOBAL",5)') + " uvC:MoveToArea('BG0128')"),
            (2500, E('ActionOverride(Player1,GiveItemCreate("MINHP1",Myself,1,0,0))') + " " + E('ActionOverride(Player1,XEquipItem("MINHP1",Myself,SLOT_RING_LEFT,EQUIP))')),
            (4000, olha + E("SaveGame(1)")), (500, "uvLog('antes')"),
            (12000, E('ActionOverride(Player1,JumpToObject("Zorl"))') + " " + E('ActionOverride(Player1,Attack("Zorl"))')),
            (9000, "uvLog('falou') uvC:MoveToArea('BG0129')"), (5000, E('ActionOverride(Player1,Kill("dopzorl"))')), (4000, olha + E("SaveGame(1)")), (500, "uvLog('fim')")]
    return {"liga": liga, "baus": baus_, "kaishas": fala("KAISH2", [f"AddJournalEntry({n},QUEST)" for n in NOTAS], 14000),
            "bodhi": fala("ppbodhi4", ['SetGlobal("AsylumPlot","GLOBAL",40)', "AddJournalEntry(96655,QUEST)"], 26000)}


def julgar(destino):
    """[(ok ou None, texto)]"""
    def ultimo(caso, nome, onde=""):
        return next(iter(sorted((x for x in (destino / caso / onde).rglob("*") if x.name.lower() == nome), key=lambda x: -x.stat().st_mtime)), None)
    js, sav = [], ultimo("baus", "baldur.sav")
    area = do_sav(sav.read_bytes(), "AR0602.ARE") if sav else None
    if not area:
        js.append((None, "a masmorra nao esta no save"))
    for nome, itens in VOLTAM.items() if area else ():
        ha = next((x[2] for x in baus(area) if x[0] == nome), [])
        js.append((all(i in ha for i in itens), f"{nome}: {ha}"))
    a, d = ultimo("liga", "baldur.gam", "antes"), ultimo("liga", "baldur.gam", "depois")
    if a and d:
        a, d = ({k.upper(): v for k, v in variaveis(x.read_bytes()).items()} for x in (a, d))
        js.append((None if d.get("ZORLDOPPLE") != 1 or any(a.get(k) == v for k, v in LIGA.items()) else all(d.get(k) == v for k, v in LIGA.items()),
                   f"Liga, Zorl atacado (ZorlDopple {d.get('ZORLDOPPLE')}): {({k: (a.get(k, 0), d.get(k, 0)) for k in LIGA})}"))
        js.append((None if d.get("ZORLDOPPLE") != 1 else d.get("ALDETHDOPPLE", 0) > a.get("ALDETHDOPPLE", 0) and not d.get("SPRITE_IS_DEADDOPZORL"),
                   f"Liga, morte no 3o andar: AldethDopple {a.get('ALDETHDOPPLE', 0)} -> {d.get('ALDETHDOPPLE', 0)}, por somar {d.get('SPRITE_IS_DEADDOPZORL', 0)}"))
    else:
        js.append((None, "liga: falta save"))
    for caso in ("kaishas", "bodhi"):
        a, d = ultimo(caso, "baldur.gam", "antes"), ultimo(caso, "baldur.gam", "depois")
        if not a or not d:
            js.append((None, f"{caso}: falta save"))
            continue
        a, d = diario(a.read_bytes()), diario(d.read_bytes())
        novas = {k: v for k, v in d.items() if k not in a}
        if caso == "kaishas":
            tem = [n for n in NOTAS if a.get(n) == ABERTA]
            js.append((None if len(tem) != 3 or not novas else not [n for n in NOTAS if n in d], f"Kaishas: abertas antes {tem}, depois {[n for n in NOTAS if n in d]}; notas novas {novas}"))
        else:
            js.append((None if a.get(96655) != ABERTA or not novas else d.get(96655) == FEITA and d.get(96656) == ABERTA,
                       f"Bodhi: 96655 {a.get(96655)} -> {d.get(96655)}, 96656 {a.get(96656)} -> {d.get(96656)}; notas novas {novas}"))
    return js


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--casos", help="so estas partidas (baus,kaishas,bodhi,liga); as outras valem do DESTINO")
    o = ap.parse_args(argv)
    if not o.so_comparar:
        conversa = "log:UVREF.antes saves:antes,0 log:UVREF.falou foto:falou log:UVREF.fim saves:depois,0"
        for linhas in p.rodar(o.copia.resolve(), o.destino, {k: x for k, x in fases().items() if not o.casos or k in o.casos.split(',')}, {"baus": "log:UVREF.fase.2[.] espera:14 " + "tecla:Escape espera:4 " * 4 + "log:UVREF.fim " * 3 + "foto:masmorra saves:s0,0", "kaishas": conversa, "bodhi": conversa, "liga": conversa},
                              ganchos={"name 'WORLD_DIALOG_CONFIRM'": "uvFala()"}, extra="local uvDito = 0 uvAcha = {}\n" + cv.FALA.replace("uvAcha = {'como convidada', 'bito d'}", "").replace("uvD", "uvDito"), juntos=1).values():
            print(*(x for x in linhas if x.startswith(("responde", "ERRO", "nao"))), sep="\n")
    js = julgar(o.destino)
    print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'ERRO':9} {z}" for ok, z in js), sep="\n")
    return 2 if any(ok is None for ok, _ in js) else int(not all(ok for ok, _ in js))


if __name__ == "__main__":
    sys.exit(main())
