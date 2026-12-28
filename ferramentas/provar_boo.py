#!/usr/bin/env python3
"""provar_boo.py - P35, numa COPIA com o univo_eet 1440: no Sequestro do Boo o Minsc nunca some, visto EM JOGO e lido no save (26/12/2026).

  premio     recebeu o Boo de volta (acoes da fala 78 da Eleanya) e e dispensado: despede-se como no original e fica a espera, sem o "Restos de Boo"
  busca      dispensado no meio da busca e aceito na mesma conversa: a missao continua (WWBooGone 1); dispensado de novo e mandado embora, espera na Coroa de Cobre com o Boo e volta
  magoa      a terceira queixa (MINSCJ 366): sai sozinho, espera na Coroa com o Boo e volta
  ferido     quase morto (minsc.bcs e MINSCJ 374): foge, espera na Coroa com o Boo e volta, sem fugir outra vez
  confissao  o Boo era falso e o protagonista confessa, com a Aerie na equipe (MINSCJ 318): os dois saem; ele espera na Coroa, ela no circo
  korgan     a mesma confissao com o Korgan no lugar da Aerie (MINSCJ 319 e KORGANJ 252): quem manda o Minsc embora e o outro
Uso: python3 provar_boo.py COPIA DESTINO [--casos A,B] [--so-comparar]      6 partidas, ate 3 juntas. Num jogo SEM o 1440 tem de sair 1.
Saida 0 = como tem de ser; 1 = diferente; 2 = falta prova.
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

import comparar_personagem as c
import prova_rapida as p
import provar_convite as cv
import provar_reforma as r
import provar_volta as v
from provar_familiar import variaveis

E = r.eval_
MEIO, FIM_ = "meio", "fim"
TEM = {"premio": "MISC84", "busca": "WWEBOO", "magoa": "WWEBOO", "ferido": "WWEBOO", "confissao": "WWNBOO", "korgan": "WWNBOO"}
RESPOSTAS = ["acho que você devia ir", "Espere aqui. Voltaremos", "Adoraríamos ter você", "tenho uma confissão a fazer", "Eu te enganei antes"]


# cada fala que aparece, para se ver quem abriu a conversa
DIZ = """
local uvDisse = ''
function uvDiz()
  local t = tostring(worldNPCDialogText):gsub('%s+', ' ')
  if t ~= uvDisse then uvDisse = t uvLog('diz ' .. t:sub(1, 160)) end
  return ''
end
"""


def eu(quem, *acoes):
    return " ".join(E(f'ActionOverride("{quem}",{a})') for a in acoes)


def fases():
    grava = "game:SelectAll() game:CenterOnGroupLeader() " + E("SaveGame(1)")
    comeca = [(1500, "if not uvC then uvC = C or CLUAConsole:new() end"),
              (9000, E('SetGlobal("Chapter","GLOBAL",14)') + " uvC:MoveToArea('AR0500')"),
              (3000, "uvC:CreateCreature('minsc7') " + eu("Minsc", "SetNumTimesTalkedTo(1)", "JoinParty()"))]
    perde = [(4000, E('SetGlobal("WWBooGone","GLOBAL",1)') + " " + eu("Minsc", 'DestroyItem("misc84")', 'ReallyForceSpellRES("wwnoboo",Myself)'))]
    larga = eu("Minsc", "LeaveParty()", "SetLeavePartyDialogFile()")
    fala = eu("Minsc", "StartDialogNoSet(Player1)")

    def meio(ms=4000):
        return [(ms, grava), (500, "uvLog('meio')")]
    coroa = [(9000, "game:SelectAll() uvC:MoveToArea('AR0406')"), (4000, grava), (500, "uvLog('coroa')"), (11000, fala), (4000, grava), (500, "uvLog('fim')")]

    def confessa(cre, quem):
        return (comeca + [(3000, f"uvC:CreateCreature('{cre}') " + eu(quem, "SetNumTimesTalkedTo(1)", "JoinParty()"))] + perde
                + [(4000, eu("Minsc", 'ReallyForceSpellRES("wwfboo",Myself)') + " " + E('SetGlobal("WWBooGone","GLOBAL",3)') + " " + E('SetGlobal("MinscWitch","GLOBAL",1)'))] + meio()
                + [(45000, E('SetGlobalTimer("WWFakeBooTimer","GLOBAL",1)'))] + coroa)
    return {
        "premio": comeca + perde + [(9000, eu("Minsc", 'SetGlobal("WWBooVictory","LOCALS",9)') + " " + eu("Minsc", 'ReallyForceSpellRES("wwboo",Myself)') + " " + E('SetGlobal("WWBooGone","GLOBAL",2)') + " " + eu("Minsc", 'ChangeAIScript("wwbant",OVERRIDE)'))]
        + meio() + [(9000, larga), (4000, grava), (500, "uvLog('coroa')"), (8000, fala), (4000, grava), (500, "uvLog('fim')")],
        "busca": comeca + perde + [(9000, "uvAcha = {'Junte-se a mim novamente'} " + larga)] + meio()
        + [(26000, "uvAcha = {'Vá esperar na Coroa de Cobre', 'Adoraríamos ter você'} " + larga)] + coroa,
        "magoa": comeca + perde + meio() + [(26000, E('SetGlobal("WWHelpFindBoo","GLOBAL",7)') + " " + fala)] + coroa,
        "ferido": comeca + perde + meio() + [(26000, eu("Minsc", "ApplyDamagePercent(Myself,97,CRUSHING)"))] + coroa,
        "confissao": confessa("aerie7", "Aerie"),
        "korgan": confessa("korgan8", "Korgan"),
    }


def base_bg2(pasta):
    """a partida-base na campanha do BG2. No BG1 a despedida dele e outra (MINSCP_), e MoveToCampaign comecaria o BG2 com a cena do Irenicus"""
    shutil.rmtree(pasta, ignore_errors=True)
    shutil.copytree(p.BASE, pasta)
    g = v.gam_de(pasta)
    b = bytearray(g.read_bytes())
    assert b[0x8C:0x94] == b"WORLDMAP" and b[0x94:0x9C].rstrip(b"\0") == b"BG1", "o .gam mudou de forma"
    b[0x94:0x9C] = b"SOA".ljust(8, b"\0")
    g.write_bytes(b)
    return pasta


def local(cre, nome):
    """variavel LOCALS de um .cre (efeito 187)"""
    o, n = struct.unpack_from("<II", cre, 0x2C4)
    for i in range(n):
        e = cre[o + 264 * i:o + 264 * (i + 1)]
        if struct.unpack_from("<I", e, 8)[0] == 187 and nome.lower().encode() + b"\0" in e.lower():
            return struct.unpack_from("<i", e, 0x14)[0]
    return 0


def tristeza(cre):
    """efeitos das magias da missao que ainda estao nele"""
    o, n = struct.unpack_from("<II", cre, 0x2C4)
    ef = [cre[o + 264 * i:o + 264 * (i + 1)] for i in range(n)]
    return [struct.unpack_from("<I", e, 8)[0] for e in ef if c.txt(e[0x8C:0x94]).lower() in ("wwnoboo", "wwfboo")]


def pessoas(g, nome):
    """[(na equipe?, area, {itens}, cre)] de quem tem esta variavel de morte, num BALDUR.gam"""
    for ini, dentro in ((0x20, True), (0x30, False)):
        o, n = struct.unpack_from("<II", g, ini)
        for i in range(n):
            b = g[o + 352 * i:o + 352 * (i + 1)]
            co, ct = struct.unpack_from("<II", b, 4)
            cre = g[co:co + ct]
            if ct and c.txt(cre[0x280:0x2A0]).lower() == nome.lower():
                io, k = struct.unpack_from("<II", cre, 0x2BC)
                yield dentro, c.txt(b[0x18:0x20]).upper(), {c.txt(cre[io + 20 * j:io + 20 * j + 8]).upper() for j in range(k)}, cre


def ler(destino, caso, parada):
    g = next(iter(sorted((x for x in (destino / caso / parada).rglob("*") if x.name.lower() == "baldur.gam"), key=lambda x: -x.stat().st_mtime)), None)
    if not g:
        return None
    b = g.read_bytes()
    s = {"var": {k.lower(): v for k, v in variaveis(b).items()}}
    for quem in ("Minsc", "Aerie"):
        s[quem] = next(iter(pessoas(b, quem)), None)
    return s


def resumo(s, quem="Minsc"):
    if not s[quem]:
        return f"{quem} NAO EXISTE"
    d, a, it, cre = s[quem]
    return f"{quem} {'na equipe' if d else 'fora'} em {a}, espera {local(cre, 'KickedOut')}, itens do Boo {sorted(it & {'MISC84', 'WWEBOO', 'WWNBOO'})}, WWBooGone {s['var'].get('wwboogone')}"


def espera(s, quem, area):
    return bool(s[quem]) and not s[quem][0] and s[quem][1] == area and local(s[quem][3], "KickedOut") == 1


def julgar(destino, casos):
    js = []
    for caso in casos:
        m, k, f = (ler(destino, caso, x) for x in ("meio", "coroa", "fim"))
        if not (m and k and f) or not m["Minsc"]:
            js.append((None, f"{caso}: falta save ou o Minsc"))
            continue
        for nome, s in (("meio", m), ("coroa", k), ("fim", f)):
            print(f"   {caso} {nome}: {resumo(s)}" + (f" | {resumo(s, 'Aerie')}" if caso == "confissao" else ""))
        # sem o item que a magia da missao cria, o Minsc fala a despedida comum e nada aqui vale
        if TEM[caso] not in m["Minsc"][2]:
            js.append((None, f"{caso}: no meio falta o {TEM[caso]}, a missao nao comecou como no jogo"))
            continue
        com_boo = bool(k["Minsc"]) and "MISC84" in k["Minsc"][2] and not k["Minsc"][2] & {"WWEBOO", "WWNBOO"}
        voltou = bool(f["Minsc"]) and f["Minsc"][0] and "MISC84" in f["Minsc"][2] and f["var"].get("wwboogone") == 2
        if caso == "premio":
            js.append((None if m["var"].get("wwboogone") != 2 else "WWEBOO" not in m["Minsc"][2], "premio: o 'Restos de Boo' saiu com a recompensa"))
            js.append((com_boo and espera(k, "Minsc", k["Minsc"][1]), "premio: dispensado, fica a espera"))
        else:
            if caso == "busca":
                js.append((m["Minsc"][0] and m["var"].get("wwboogone") == 1 and not local(m["Minsc"][3], "WWMinscLeavesForevar"), "busca: aceito de volta, a missao continua"))
            js.append((com_boo and espera(k, "Minsc", "AR0406"), f"{caso}: espera na Coroa de Cobre com o Boo"))
        js.append((bool(f["Minsc"]) and not tristeza(f["Minsc"][3]), f"{caso}: com o Boo, a tristeza foi embora"))
        js.append((voltou, f"{caso}: chamado, volta a equipe com o Boo"))
        if caso == "confissao":
            js.append((None if not m["Aerie"] or not m["Aerie"][0] else espera(k, "Aerie", "AR0607"), "confissao: a Aerie espera no circo"))
    return js


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--casos", default="premio,busca,magoa,ferido,confissao,korgan")
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--juntos", type=int, default=3)
    o = ap.parse_args(argv)
    if set(o.casos.split(",")) - set(fases()):
        ap.error(f"caso que nao existe: {o.casos}. Existem: {','.join(fases())}")
    casos = {k: x for k, x in fases().items() if k in o.casos.split(",")}
    if not o.so_comparar:
        passos = "log:UVREF.meio saves:meio,0 log:UVREF.coroa log:UVREF.coroa log:UVREF.coroa log:UVREF.coroa foto:coroa saves:coroa,0 log:UVREF.fim foto:fim saves:fim,0"
        acha = "uvAcha = {" + ", ".join(f"'{x}'" for x in RESPOSTAS) + "}"
        for nome, linhas in p.rodar(o.copia.resolve(), o.destino, casos, {k: passos for k in casos}, base=base_bg2(o.destino / "000000007-Base"),
                                    ganchos={"name 'WORLD_DIALOG_CONFIRM'": "uvDiz() .. uvFala()"}, juntos=o.juntos,
                                    extra="local uvDito = 0\n" + DIZ + cv.FALA.replace("uvAcha = {'como convidada', 'bito d'}", acha).replace("uvD", "uvDito")).items():
            print(f"== {nome}", *(x for x in linhas if x.startswith(("diz", "responde", "ERRO", "nao"))), sep="\n   ")
    js = julgar(o.destino, casos)
    print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'ERRO':9} {z}" for ok, z in js), sep="\n")
    return 2 if any(ok is None for ok, _ in js) else int(not all(ok for ok, _ in js))


if __name__ == "__main__":
    sys.exit(main())
