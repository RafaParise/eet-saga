#!/usr/bin/env python3
"""provar_gestos.py - P125, numa COPIA com os desenhos do guardadas.py: a arma guardada no corpo, vista em partida.

Um guerreiro equipa cada arma e olha para as oito direcoes em paz; depois anda, conjura, luta e volta a paz. Folha em DESTINO/folha.png: uma linha por arma.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_gestos.py COPIA DESTINO --base SAVE --equipe SAVE [--corpo 0x6100,0x61C4] [--so-folha]
Varios corpos = uma partida por corpo, duas de cada vez, e uma folha para cada um (folha-CORPO.png).
Saida 0 = a partida acabou e todas as fotos sairam; 2 = nao. Quem diz se esta certo e o olho, na folha; o diario da biblioteca (gestos.log) diz quando guardou e sacou.
"""
import argparse
import collections
import os
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crash_eet  # noqa: E402
import gestos  # noqa: E402
import provar_golpes as g  # noqa: E402
import provar_virtude  # noqa: E402

E, EU, p, pn, v = g.E, g.EU, g.p, g.pn, g.v
ARMAS = {"sw1h04": "longa", "sw2h01": "duas maos", "blun04": "maca", "ax1h01": "machado", "halb01": "alabarda", "staf01": "cajado", "bow01": "arco", "dagg01": "adaga"}
TIRO = {"bow01": "arow01", "xbow01": "bolt01"}
X, Y = map(int, g.CAMPO.split("."))
VE = E(f"MoveViewPoint([{g.CAMPO}],INSTANT)")
LUTA = 8  # fotos da luta


def eu(acao):
    return E(f'ActionOverride("{EU}",{acao})')


def fases():
    out = [(800, "uvLog('comeca')"), (900, E(f'ActionOverride(Player1,JumpToPoint([{X}.{Y + 400}]))')), (900, eu(f"JumpToPoint([{g.CAMPO}])") + VE)]
    for i, a in enumerate(ARMAS):
        if a in TIRO:  # sem flecha o motor nem mostra o arco na mao
            out += [(400, eu(f'GiveItemCreate("{TIRO[a]}",Myself,20,0,0)')), (400, eu(f'XEquipItem("{TIRO[a]}",Myself,SLOT_AMMO,EQUIP)'))]
        for x, lugar in zip(a.split("+"), ("SLOT_WEAPON", "SLOT_SHIELD")):
            out += [(500, eu(f'GiveItemCreate("{x}",Myself,1,0,0)')), (700, eu(f'XEquipItem("{x}",Myself,{lugar},EQUIP)') + VE)]
        for d in range(8):
            out += [(500, eu(f"Face({2 * d})")), (450, f"uvLog('pose {i}_{d}.')")]
    out += [(700, eu(f'XEquipItem("{a}",Myself,SLOT_WEAPON,EQUIP)')) for a in ("sw2h01",) if a in ARMAS]
    out += [(300, eu(f"MoveToPoint([{X + 260}.{Y}])")), (1500, "uvLog('anda 0.')"), (900, eu(f"JumpToPoint([{g.CAMPO}])") + VE),
            (300, eu("Face(4)")), (300, eu("ForceSpell(Myself,WIZARD_HOLD_PERSON)")), (3000, "uvLog('conjura 0.')"), (900, eu("ClearActions()")),
            (900, E(f'ActionOverride(Player1,CreateCreature("uvmalvc",[{X - 40}.{Y}],0))')), (300, eu("AttackReevaluate(NearestEnemyOf(Myself),3000)") + VE), (5000, "uvLog('luta 0.')"),
            (300, E(f'ActionOverride("{g.ALVO}",DestroySelf())')), (6500, eu("ClearActions()")), (1500, "uvLog('paz 0.')")]
    return out + [(3000, E("SaveGame(1)")), (500, "uvLog('fim')")]


def equipa(a):
    out = []
    if a in TIRO:
        out += [(400, eu(f'GiveItemCreate("{TIRO[a]}",Myself,20,0,0)')), (400, eu(f'XEquipItem("{TIRO[a]}",Myself,SLOT_AMMO,EQUIP)'))]
    for x, lugar in zip(a.split("+"), ("SLOT_WEAPON", "SLOT_SHIELD")):
        out += [(500, eu(f'GiveItemCreate("{x}",Myself,1,0,0)')), (700, eu(f'XEquipItem("{x}",Myself,{lugar},EQUIP)') + VE)]
    return out


CONJURA = eu("ForceSpell(Myself,WIZARD_HOLD_PERSON)")  # o SpellNoDec so deixa um feitico por rodada
SALVO = "000000001-(Abdel)-Gravação-Rápida"
SEQ = {"golpe": "golpeado no meio", "volta": "carregado no meio", "luta": "luta", "morre": "morto no meio"}
COMECO = [(800, "uvLog('comeca')"), (900, E(f'ActionOverride(Player1,JumpToPoint([{X}.{Y + 400}]))')), (900, eu(f"JumpToPoint([{g.CAMPO}])") + VE)]


def feitico_armas():
    """P356: cada arma, conjurando em quatro direcoes e depois em paz, de costas. (fases, passos, linhas da folha)"""
    out, ps, ns = list(COMECO), [], []
    for i, a in enumerate(ARMAS):
        out += equipa(a)
        for d in range(4):
            out += [(500, eu(f"Face({4 * d})")), (900, CONJURA), (500, f"uvLog('f {i}_{d}.')"), (600, eu("ClearActions()"))]
        out += [(900, eu("Face(8)")), (500, f"uvLog('d {i}.')")]
        ns.append([f"f{i}_{d}" for d in range(4)] + [f"d{i}"])
        ps += [f"log:UVREF.f.{i}_{d}[.] foto:f{i}_{d}" for d in range(4)] + [f"log:UVREF.d.{i}[.] foto:d{i}"]
    return out + [(500, "uvLog('fim')")], " ".join(ps) + " log:UVREF.fim", ns


def feitico_meio():
    """P356, com a ultima arma: golpeado no meio (feitico que se perde), gravado e carregado no meio, luta depois de carregar, morto no meio"""
    a = list(ARMAS)[-1]
    out = COMECO + equipa(a) + [
        (600, eu("Face(4)")), (900, eu("SpellNoDec(Myself,WIZARD_HOLD_PERSON)")), (2000, eu("ApplyDamage(Myself,9,CRUSHING)") + "uvLog('golpe 0.')"), (600, eu("ClearActions()")),
        (900, CONJURA), (3000, E("SaveGame(1)")), (9000, f"loadScreen:LoadGame('{SALVO}')"), (2000, VE + "uvLog('volta 0.')"),
        (900, E(f'ActionOverride(Player1,CreateCreature("uvmalvc",[{X - 40}.{Y}],0))')), (300, eu("AttackReevaluate(NearestEnemyOf(Myself),3000)") + VE), (4000, "uvLog('luta 0.')"),
        (300, E(f'ActionOverride("{g.ALVO}",DestroySelf())')), (900, eu("ClearActions()")), (900, CONJURA), (3000, eu("Kill(Myself)") + "uvLog('morre 0.')"), (500, "uvLog('fim')")]
    ps = " ".join(f"log:UVREF.{k}.0[.] " + " ".join(f"foto:{k}{j} espera:.25" for j in range(5)) for k in SEQ)
    return out, ps + " log:UVREF.fim", [[f"{k}{n}" for n in range(5)] for k in SEQ]


COISAS = {"potn99": "beber", "scrl03": "ler", "wand03": "varinha"}


def usar(c):
    """P185 e P186: uma coisa usada em si mesmo nas oito direcoes, com a espada e o escudo no corpo. Uma por partida: o motor so deixa usar um item por rodada, e depois de uns 60 s uma
    conversa da area rouba a camera"""
    out = COMECO + equipa("sw1h04+shld03") + [(500, eu(f'GiveItemCreate("{c}",Myself,20,20,20)'))]
    for d in range(8):
        out += [(300, eu(f"Face({2 * d})") + VE), (300, eu(f'UseItem("{c}",Myself)')), (6100, f"uvLog('u {d}.')"), (300, eu("ClearActions()"))]
    return out + [(500, "uvLog('fim')")], " ".join(f"log:UVREF.u.{d}[.] foto:u{d}" for d in range(8)) + " log:UVREF.fim", [[f"u{d}" for d in range(8)]]


def no_alvo():
    """a varinha num inimigo, foto a foto; depois outra vez, com ordem de andar no meio: a pose tem de sumir na hora"""
    w = list(COISAS)[-1]
    out = COMECO + equipa("sw1h04+shld03") + [(500, eu(f'GiveItemCreate("{w}",Myself,20,20,20)')), (900, E(f'ActionOverride(Player1,CreateCreature("uvmalvc",[{X - 90}.{Y + 60}],0))')),
                                            (100, eu(f'UseItem("{w}",NearestEnemyOf(Myself))') + VE), (300, "uvLog('alvo 0.')"), (7500, VE), (600, eu(f'UseItem("{w}",NearestEnemyOf(Myself))')),
                                            (400, "uvLog('foge 0.')"), (300, eu("ClearActions()")), (100, eu(f"MoveToPoint([{X + 200}.{Y}])")), (2500, "uvLog('fim')")]
    ls = [[f"alvo{j}" for j in range(8)], [f"foge{j}" for j in range(8)]]
    return out, " ".join(f"log:UVREF.{l[0][:-1]}.0[.] " + " ".join(f"foto:{n} espera:.15" for n in l) for l in ls) + " log:UVREF.fim", ls


def pergaminho():
    """Cada numero e a espera DEPOIS do comando. O uso leva 20 tiques (1333 ms): ClearActions antes disso o desfaz, e a prova dizia que o pergaminho nao funcionava (29/12).
    P357: a mesma magia (Armadura) lida do pergaminho em quatro direcoes e, por fim, da memoria, que nao pode mostrar pergaminho nenhum"""
    out, ls = COMECO + equipa("staf01") + [(500, eu('GiveItemCreate("scrl67",Myself,9,1,1)'))], []
    for d in range(4):
        out += [(300, eu(f"Face({4 * d})") + VE), (1300, eu('UseItem("scrl67",Myself)')), (5900, f"uvLog('perg{d} 0.')"), (300, eu("ClearActions()"))]
        ls.append([f"perg{d}{j}" for j in range(8)])
    out += [(300, eu("Face(0)")), (300, eu("ForceSpell(Myself,WIZARD_ARMOR)")), (3500, "uvLog('mem 0.')"), (500, "uvLog('fim')")]
    ls.append([f"mem{j}" for j in range(8)])
    return out, " ".join(f"log:UVREF.{l[0][:-1]}.0[.] " + " ".join(f"foto:{n} espera:.3" for n in l) for l in ls) + " log:UVREF.fim", ls


ESCOLAS = ("sem escola", "abjuracao", "conjuracao", "adivinhacao", "encantamento", "ilusao", "evocacao", "necromancia", "transmutacao")
MAGIAS = {"mago": (1, 1), "sacerdote": (3, 2), "druida": (11, 2)}  # classe da ficha, tipo da magia


def magias_da_prova():
    """{arquivo: bytes}: uma magia por familia e escola, em si mesmo, 5 de tempo de conjurar, sem efeito e sem brilho, que taparia o corpo (29/12: as do jogo o deixavam todo branco)"""
    out = {}
    for f, (_, tipo) in MAGIAS.items():
        for e in range(9):
            b = bytearray(0x72 + 0x28)
            b[:8] = b"SPL V1  "
            struct.pack_into("<ii", b, 8, -1, -1)
            struct.pack_into("<H", b, 0x1C, tipo)
            b[0x25] = e
            struct.pack_into("<I", b, 0x34, 1)
            struct.pack_into("<ii", b, 0x50, -1, -1)
            struct.pack_into("<IHIHH", b, 0x64, 0x72, 1, 0x72 + 0x28, 0, 0)
            h = 0x72
            b[h], b[h + 2], b[h + 0xC], b[h + 0xD] = 1, 2, 5, 0
            struct.pack_into("<HHH", b, h + 0xE, 30, 1, 5)
            struct.pack_into("<H", b, h + 0x26, 1)
            out[f"uvg{f[0]}{e}.spl"] = bytes(b)
    return out


MOMENTOS = 10


def conjurar(familia):
    """P348 a P350: uma magia de cada escola, foto a foto, do comeco ao lancamento. A classe da ficha e a da familia"""
    out, ls = COMECO + equipa("staf01"), []
    for i in range(9):
        out += [(300, eu(f"Face({4 if i % 2 else 0})") + VE), (150, eu(f'ForceSpellRES("uvg{familia[0]}{i}",Myself)')), (5000, f"uvLog('m{i} 0.')"), (300, eu("ClearActions()"))]
        ls.append([f"m{i}{j}" for j in range(MOMENTOS)])
    return out + [(500, "uvLog('fim')")], " ".join(f"log:UVREF.{l[0][:-1]}.0[.] " + " ".join(f"foto:{n} espera:.15" for n in l) for l in ls) + " log:UVREF.fim", ls


# P352 a P355: quem faz o que. {partida: (classe da ficha, [(foto, nome no diario, acao, espera antes da 1a foto em ms)])}. Os que duram comecam na batida do motor, ate 100 tiques (6,7 s) depois
PESSOA, BICHO = "uvofpes", "uvofbic"
BATIDA = 7600
OFICIOS = {
    "ladrao": (4, [("pes", "furta", f'PickPockets("{PESSOA}")', 300), ("bic", "furta animal", f'PickPockets("{BICHO}")', 300), ("fec", "abre fechadura", 'PickLock("Container 1")', 300),
                   ("arm", "desarma", 'RemoveTraps("Container 1")', 300), ("pro", "procura armadilha", "FindTraps()", 0)]),
    "furtivo": (4, [("esc", "esconde-se", "Hide()", 300), ("por", "abre porta", "", 300), ("bau", "mexe no bau", "", 300)]),
    "bruto": (2, [("arr", "arromba", 'BashDoor("Door2616")', 300), ("ent", "entrega", f'GiveItem("potn08","{PESSOA}")', 300)]),
    "xama": (21, [("dan", "danca", "", 0)]),  # nenhuma acao de roteiro comeca a danca, e a que o save traz ligada acaba no primeiro passo ("Fim da Danca Xamanica", 30/12): so o botao
    "ilusionista": (4, [("ilu", "acha ilusao", "FindTraps()", 0)]),
    "bardo": (5, [("can", "canta", "BattleSong()", 0)]),
    "clerigo": (3, [("exp", "expulsa mortos-vivos", "Turn()", 0)]),
    "discipulo": (19, [("so0", "sopro", 'SpellNoDecRES("uvds04g","%s")' % g.ALVO, 0), ("so1", "sopro", 'ForceSpellRES("spin596","%s")' % g.ALVO, 0), ("so2", "sopro", 'ForceSpellRES("uvds04i","%s")' % g.ALVO, 0)]),
}


# o que so o mouse faz (o ClickLButtonObject de roteiro mandou o Player1, o selecionado, andar ate la): seleciona a pessoa pelo retrato e clica. A camera esta nela: os pes ficam em 640,357
DANCAR = 3  # o botao da danca na barra da xama
LONGE = "aponta:300,120"  # o ponteiro parado em cima dela abre a etiqueta com o nome, que tapa a foto
RETRATO, BARRA = "clique:850,553", [f"clique:{190 + 49 * i},555" for i in range(12)]
CLIQUES = {"por": f"{RETRATO} espera:.7 clique:575,294 {LONGE}", "bau": f"{RETRATO} espera:.7 clique:608,341 {LONGE}", "dan": f"{RETRATO} espera:.7 foto:barra {BARRA[DANCAR]} {LONGE}"}
LENTO = 8  # quadros por segundo da prova dos oficios (o normal e 30): no notebook uma foto leva 2 s, e o gesto inteiro 1 a 6; a 30, a fila de fotos de um oficio acabava no meio do seguinte (30/12)
FOTO = 2300  # ms por foto, com folga
# as outras bibliotecas que trocam as mesmas funcoes: {variavel do diario: {partida: comeco da linha que tem de estar la}}
VIZINHAS = {"UVVIRTUDE_LOG": {"ladrao": "carteira -1"}, "UVDESARME_LOG": {"ladrao": "entrou "}, "UVPERICIAS_LOG": {"furtivo": "esconde "}}
ENCADEADAS = ("445340", "4464a0", "444d10")  # furto (virtude.c), armadilha (desarme.c), esconder-se (pericias.c)


def vizinhas_mudas(destino, partidas):
    """o que falta nos diarios: funcao nossa que nao encadeou, ou biblioteca de baixo que parou de anotar (o desarme por magia inteiro e a provar_desarme_magia.py)"""
    ruim = []
    for d in sorted(destino.glob("gestos.log.*")):
        t = d.read_text()
        ruim += [f"{d.name}: funcao {f} nao encadeou" for f in ENCADEADAS if f"funcao {f} encadeada" not in t]
    for var, quer in VIZINHAS.items():
        f = destino / f"{var}.txt"
        t = f.read_text(errors="replace").splitlines() if f.is_file() else []
        ruim += [f"{var}: falta '{x}' (partida {q})" for q, x in quer.items() if q in partidas and not any(y.startswith(x) for y in t)]
    return ruim


def pericias(ficha, quem):
    """a ficha com 150 em tudo; o ladrao comum nao sabe achar ilusao, o ilusionista so sabe isso"""
    b = bytearray(ficha)
    b[0x64:0x6B] = bytes([150 * (quem == "ilusionista"), 150, 150, 200, 150, 150 * (quem != "ilusionista"), 200])  # ilusao, armar, saber, fechadura, silencio, armadilha, punga
    return bytes(b)


def gente(l):
    """a pessoa e o bicho de quem se furta: neutros, sem roteiro, sem defesa contra punga, com um objeto cada (de bolso vazio nao ha furto, e a virtude nao conta: 30/12)"""
    out = {}
    for n, geral, corpo in ((PESSOA, 1, 0x6100), (BICHO, 2, 0xC100)):
        b = bytearray(pn.alvo(l, "b"))
        struct.pack_into("<I", b, 0x28, corpo)
        b[0x270], b[0x271], b[0x6A] = 128, geral, 0
        b[0x280:0x2A0] = n.encode().ljust(32, b"\0")
        out[n + ".cre"] = provar_virtude.com_objeto(bytes(b), "RING01")
    return out


def oficio(quem):
    out, ls, c = COMECO + equipa("staf01" if quem != "ladrao" else "sw1h04"), [], f"[{X - 34}.{Y + 12}]"
    if quem == "discipulo":
        out += [(900, E(f'ActionOverride(Player1,CreateCreature("uvmalvc",[{X - 110}.{Y + 60}],0))'))]
    for n, _, acao, espera in OFICIOS[quem][1]:
        if n in ("pes", "bic"):
            out += [(900, E(f'ActionOverride(Player1,CreateCreature("{PESSOA if n == "pes" else BICHO}",{c},0))'))]
        if n in ("fec", "bau"):  # o bau de verdade da area: longe dali, e a camera vai junto
            out += [(900, eu("JumpToPoint([1445.2700])")), (500, E("MoveViewPoint([1445.2700],INSTANT)")), (400, E('ActionOverride(Player1,%s("Container 1"))' % ("Lock" if n == "fec" else "Unlock")))]
        if n == "por":
            out += [(900, eu("JumpToPoint([1130.590])")), (500, E("MoveViewPoint([1130.590],INSTANT)"))]
        if n == "pro":
            out += [(900, eu(f"JumpToPoint([{g.CAMPO}])") + VE)]
        if n == "bic":
            out += [(700, eu(f"JumpToPoint([{g.CAMPO}])") + VE)]
        if n == "arr":  # porta fechada e trancada
            out += [(900, eu("JumpToPoint([1092.580])")), (500, E("MoveViewPoint([1092.580],INSTANT)")), (400, E('ActionOverride(Player1,CloseDoor("Door2616"))') + E('ActionOverride(Player1,Lock("Door2616"))'))]
        if n == "ent":
            out += [(900, eu(f"JumpToPoint([{g.CAMPO}])") + VE), (700, E(f'ActionOverride(Player1,CreateCreature("{PESSOA}",{c},0))') + eu('GiveItemCreate("potn08",Myself,1,0,0)'))]
        if n[:2] != "so":
            out += [(300, eu("Face(4)"))] if n in ("pes", "bic") else [(300, eu("Face(0)"))] if n not in ("fec", "arm", "por", "bau", "arr", "ent") else []
        out += [(400, eu("MoveViewObject(Myself,INSTANT)"))]  # a pessoa anda ate o alvo e o bau, e saia da foto (p352/a)
        out += [(espera + 50, eu(acao) if acao else ""), (FOTO * (MOMENTOS if espera or n[:2] == "so" else 24) + 3000 * (n in CLIQUES), f"uvLog('{n} 0.')")]
        if n in ("pes", "bic", "ent"):
            out += [(400, E(f'ActionOverride("{BICHO if n == "bic" else PESSOA}",DestroySelf())'))] if n == "ent" else [(400, E(f'ActionOverride("{PESSOA if n == "pes" else BICHO}",DestroySelf())'))]
        ls.append([f"{n}{j}" for j in range(MOMENTOS if n[:2] == "so" or espera else 24)])
    out = [(ms if "0.')" in x else 3 * ms, x) for ms, x in out]  # a acao tambem anda mais devagar
    return out + [(500, "uvLog('fim')")], " ".join(f"log:UVREF.{l[0][:-1]}.0[.] {CLIQUES.get(l[0][:-1], '')} " + " ".join(f"foto:{n} espera:{.12 if len(l) == MOMENTOS else .3}" for n in l) for l in ls) + " log:UVREF.fim", ls


def gestos_vistos(diario):
    """{magia: gesto} do diario de uma partida"""
    return {x[4].lower(): " ".join(x[7:]) for x in (l.split() for l in diario.read_text().splitlines()) if len(x) > 6 and x[2] == "gesto"}


def tempos(diario):
    """[tiques do pedido ao gasto] de cada uso anotado no diario de UMA partida (em duas o numero do personagem e o mesmo)"""
    out, pede = [], {}
    for l in diario.read_text().splitlines():
        x = l.split()
        if len(x) == 3 and x[2] == "pede":
            pede[x[1]] = int(x[0])
        elif len(x) == 3 and x[2] == "gasta" and x[1] in pede:
            out.append(int(x[0]) - pede.pop(x[1]))
    return out


def nomes():
    return [[f"p{i}_{d}" for d in range(8)] for i in range(len(ARMAS))] + [[f"{k}{n}" for n in range(8)] for k in ("anda", "conjura", "luta")] + [["paz0"]]


def passos():
    out = [f"log:UVREF.pose.{i}_{d}[.] foto:p{i}_{d}" for i in range(len(ARMAS)) for d in range(8)]
    for k, n, t in (("anda", 8, .1), ("conjura", 8, .3), ("luta", 8, .4), ("paz", 1, .1)):
        out.append(f"log:UVREF.{k}.0[.] " + " ".join(f"foto:{k}{j} espera:{t}" for j in range(n)))
    return " ".join(out) + " log:UVREF.fim saves:s0,0"


def folha(pasta, destino, lado=120, esc=2, ls=None):
    from PIL import Image, ImageDraw
    ls = ls or nomes()
    dos_oficios = {n: o for _, (_, xs) in OFICIOS.items() for n, o, _, _ in xs}
    titulos = [dos_oficios[l[0][:-1]] for l in ls] if ls[0][0][:-1] in dos_oficios else [ESCOLAS[int(l[0][1])] for l in ls] if len(ls[0]) == MOMENTOS else ["pergaminho"] * 4 + ["da memoria"] if ls[0][0] == "perg00" else [""] if ls[0][0] == "u0" else ["varinha num alvo", "andar no meio"] if ls[0][0] == "alvo0" else list(SEQ.values()) if ls[0][0] == "golpe0" else list(ARMAS.values()) + ["andar", "conjurar", "luta", "paz de novo"]
    o = Image.new("RGB", (max(8, *map(len, ls)) * lado * esc, len(ls) * lado * esc))
    falta = 0
    for y, l in enumerate(ls):
        for x, n in enumerate(l):
            f = pasta / f"{n}.png"
            if not f.is_file():
                falta += 1
                continue
            m = 640, 345
            largo = lado if not n.startswith("anda") else lado * 2
            q = Image.open(f).convert("RGB").crop((m[0] - lado // 2, m[1] - lado // 2, m[0] - lado // 2 + largo, m[1] + lado // 2))
            o.paste(q.resize((lado * esc, lado * esc * lado // largo), 0), (x * lado * esc, y * lado * esc))
        ImageDraw.Draw(o).text((4, y * lado * esc + 2), titulos[y], fill="yellow")
    o.save(destino)
    return falta


def junta(destino, casos):
    """as folhas de --usar numa so, cada linha com o nome da partida"""
    from PIL import Image, ImageDraw
    l = [(c, Image.open(destino / f"folha-{c}.png")) for c in casos]
    o, y = Image.new("RGB", (max(i.width for _, i in l), sum(i.height for _, i in l))), 0
    for c, i in l:
        o.paste(i, (0, y))
        ImageDraw.Draw(o).text((60, y + 2), c, fill="yellow")
        y += i.height
    o.save(destino / "folha.png")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=p.BASE)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--corpo", type=lambda x: [int(y, 0) for y in x.split(",")], default=[None])
    ap.add_argument("--juntos", type=int, default=2, help="partidas ao mesmo tempo; tres com um WeiDU rodando enchem a memoria")
    ap.add_argument("--so-folha", action="store_true")
    ap.add_argument("--armas", type=lambda x: x.split(","), help="so estas (codigos dos itens; ARMA+ESCUDO ou ARMA+ARMA poe a segunda na outra mao); tres por vez, 80 s. Andar, conjurar e lutar sao com a ultima")
    ap.add_argument("--feitico", action="store_true", help="P356: so conjurar, com cada arma, em quatro direcoes; depois golpeado, carregado e morto no meio do feitico")
    ap.add_argument("--usar", action="store_true", help="P185 e P186: pocao, pergaminho e varinha nas oito direcoes, e o tempo de cada uso")
    ap.add_argument("--pergaminho", action="store_true", help="P357: o pergaminho flutua enquanto se conjura a magia dele; a da memoria nao tem pergaminho (use --corpo de mago, 0x6200)")
    ap.add_argument("--conjurar", action="store_true", help="P348 a P350: mago, clerigo e druida, uma magia de cada escola; tres partidas por corpo")
    ap.add_argument("--oficios", type=lambda x: x.split(",") if x != "todos" else list(OFICIOS), help="P352 a P355: todos, ou as partidas: " + ", ".join(OFICIOS))
    ap.add_argument("--cega", action="store_true", help="a mesma partida com a biblioteca so anotando os tempos, sem mudar desenho")
    ap.add_argument("--sem-biblioteca", action="store_true", help="a mesma partida como o motor faz, para comparar")
    a = ap.parse_args(argv)
    if a.armas:
        velhas = dict(ARMAS)
        ARMAS.clear()
        ARMAS.update({k: " + ".join(velhas.get(x, x) for x in k.split("+")) for k in a.armas})
    a.copia = a.copia.resolve()
    a.destino.mkdir(parents=True, exist_ok=True)
    casos = {f"{c:04X}" if c and len(a.corpo) > 1 else "gestos": c for c in a.corpo}
    roteiro = {c: (fases(), passos(), nomes()) for c in casos}
    if a.usar:
        roteiro = {f"{c}-{n}": usar(x) for c in casos for x, n in COISAS.items()} | {f"{c}-alvo": no_alvo() for c in casos}
        casos = {k: casos[k.rsplit("-", 1)[0]] for k in roteiro}
    if a.pergaminho:
        roteiro = {c: pergaminho() for c in casos}
    if a.feitico:  # duas partidas curtas por corpo: depois de uns 80 s uma conversa da area rouba a camera
        roteiro = {f"{c}{n}": f() for c in casos for n, f in (("-armas", feitico_armas), ("-meio", feitico_meio))}
        casos = {k: casos[k.rsplit("-", 1)[0]] for k in roteiro}
    classe = {}
    if a.conjurar:
        roteiro = {f"{c}-{n}": conjurar(n) for c in casos for n in MAGIAS}
        casos = {k: casos[k.rsplit("-", 1)[0]] for k in roteiro}
        classe = {k: MAGIAS[k.rsplit("-", 1)[1]][0] for k in roteiro}
    if a.oficios:
        roteiro = {f"{c}-{n}": oficio(n) for c in casos for n in a.oficios}
        casos = {k: casos[k.rsplit("-", 1)[0]] for k in roteiro}
        classe = {k: OFICIOS[k.rsplit("-", 1)[1]][0] for k in roteiro}
    if not a.so_folha:
        l = g.gm.Leitor(a.copia)
        reg, molde = next(z for z in v.criados(v.gam_de(a.equipe).read_bytes()) if z[1][0x273] == 2)
        bases = {}
        for caso, corpo in casos.items():
            base = bases[caso] = a.destino / "base" / caso
            shutil.rmtree(base, ignore_errors=True)
            shutil.copytree(a.base, base)
            gam, lutador = v.gam_de(base), bytearray(pn.ficha(molde, classe.get(caso, 1 if a.pergaminho else 2), (20, 0)))
            if corpo:
                struct.pack_into("<I", lutador, 0x28, corpo)
            if a.oficios:
                quem = caso.rsplit("-", 1)[1]
                lutador = bytearray(pericias(lutador, quem))
            gam.write_bytes(pn.forte(v.montar(gam.read_bytes(), [(reg, lutador)])))
        alvo = a.copia / "override/uvmalvc.cre"
        os.environ["UVABRIU_SO"] = "" if a.sem_biblioteca else crash_eet.com_convidados(a.copia)["LD_PRELOAD"]  # o gamescope apaga o LD_PRELOAD: o foto_jogo o repoe a partir daqui
        diario = (a.destino / "gestos.log").resolve()  # a biblioteca poe o numero do processo no fim: um por partida
        os.environ["UVGESTOS_LOG"] = str(diario)
        for x in a.destino.glob("gestos.log*"):
            x.unlink()
        if a.oficios:
            for var in VIZINHAS:
                (a.destino / f"{var}.txt").unlink(missing_ok=True)
                os.environ[var] = str((a.destino / f"{var}.txt").resolve())
        os.environ.pop("UVGESTOS_CEGA", None)
        if a.cega:
            os.environ["UVGESTOS_CEGA"] = "1"
        for caso, linhas in p.rodar(a.copia, a.destino, {c: r[0] for c, r in roteiro.items()}, {c: r[1] for c, r in roteiro.items()}, base=bases, juntos=a.juntos, ini=(f"Maximum Frame Rate={LENTO}",) if a.oficios else (), prazo=600 if a.oficios else 400, postos=p.quieto(a.copia) | {alvo: g.com_nome(pn.alvo(l, "a"))} | ({a.copia / "override" / n: b for n, b in magias_da_prova().items()} if a.conjurar else {}) | ({a.copia / "override" / n: b for n, b in (gente(l) | {"uvsopro.txt": "\n".join(gestos.sopros(a.copia)).encode()}).items()} if a.oficios else {})).items():
            for x in linhas:
                if x.startswith(("ERRO", "nao")):
                    print(caso, x)
    falta = 0
    for caso in casos:
        f = a.destino / ("folha.png" if len(casos) == 1 else f"folha-{caso}.png")
        n = folha(a.destino / caso, f, ls=roteiro[caso][2])
        falta += n
        print("folha em", f, f"fotos que faltam: {n}")
    if a.usar:
        junta(a.destino, casos)
    if not a.so_folha and not a.sem_biblioteca and sum("entrou" in x.read_text() for x in a.destino.glob("gestos.log.*")) < len(casos):
        print("SEM PROVA: a biblioteca nao entrou em todas as partidas")
        return 2
    if a.conjurar and not a.so_folha:
        vistos = {k: x for d in a.destino.glob("gestos.log.*") for k, x in gestos_vistos(d).items()}
        espera = {f"uvg{n[0]}{e}": ("do motor",) if n == "mago" and not e else (n,) if not e else (f"mago {x}", f"original {x}") if n == "mago" else (f"{n} {x}",) for n in MAGIAS for e, x in enumerate(ESCOLAS)}
        ruim = [f"{m}: {vistos.get(m)}" for m, x in espera.items() if vistos.get(m) not in x]
        print("gestos do diario fora do esperado:", ruim or 0)
        falta += len(ruim)
    if a.oficios and not a.so_folha:
        conta = collections.Counter(o for d in a.destino.glob("gestos.log.*") for l in d.read_text().splitlines() if len(x := l.split()) > 3 and x[2] == "oficio" for o in [" ".join(x[3:])])
        pede = collections.Counter(o for c in roteiro for _, o, _, _ in OFICIOS[c.rsplit("-", 1)[1]][1])
        ruim = [f"{o}: {conta[o]} de {n}" for o, n in pede.items() if conta[o] < n]  # os tres sopros contavam por um (30/12)
        print("oficios que o diario nao viu:", ruim or 0)
        falta += len(ruim)
        if not a.sem_biblioteca:
            mudas = vizinhas_mudas(a.destino, {c.rsplit("-", 1)[1] for c in roteiro})
            print("bibliotecas de baixo:", mudas or "todas encadeadas e anotando")
            falta += len(mudas)
    if a.usar and not a.so_folha:
        for x in sorted(a.destino.glob("gestos.log.*")):
            t = x.read_text()
            print("tiques do pedido ao gasto,", next((c for c in COISAS if f"usa {c.upper()}" in t), "?"), tempos(x))
    return 0 if not falta and (a.feitico or a.usar or a.pergaminho or a.conjurar or a.oficios or all(pn.lidos(a.destino / c) for c in casos)) else 2


if __name__ == "__main__":
    sys.exit(main())
