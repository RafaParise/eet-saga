#!/usr/bin/env python3
"""provar_saidas.py - P35, numa COPIA: quem sai da equipe por estas falas some mesmo, e com o conserto espera e volta? Visto EM JOGO e lido no save (pc-linux, 26/12/2026).

A pessoa entra na equipe e diz a fala DE VERDADE (texto e acoes lidos do dialogo da copia); so a porta de entrada e nossa, para nao jogar a missao inteira.
Depois o grupo vai ao lugar onde ela deveria estar e chama. "antes" = as acoes do jogo; "depois" = as mesmas com o conserto do saidas_p35.json.
  jaheira 527, corpo do Khalid   nalia 5, entrada da fortaleza   hexxat 350, Cabrina   aerie 290, Saradush (Throne of Bhaal)   edwin 282, troca pela Neera (BG1)
  keldorn  sai pela 7, volta, e sai de novo pela 42 (suspeita: a volta so roda uma vez)
           (a Aerie entra na equipe no Plano de Bolso, antes de Saradush, como no jogo: MoveBetweenAreas so leva a area ja visitada, e aerie.bcs apaga quem nao veio com o grupo)
  anomen   ANOMENP 5 e  familia  KELDORP 20 (Keldorn): fala de quem JA saiu da equipe. O jogo abre o dialogo de espera sozinho quando a pessoa sai, entao aqui
           quem roda e o dialogo inteiro da copia com so aquela acao trocada (e devolvido no fim); fala postica por cima dele trava as duas (visto em 26/12)
  prazo    BANOMEN 542 (Anomen vai atras de Saerk): vencidos os quatro dias, ar0505.bcs o apaga; o "depois" roda com o consertos_p35.tph
  mkhiin   BDMKHIIN 25: recusada na arena do Baeloth, sem nunca ter entrado na equipe; "depois" espera no acampamento
  minscd, skie, naliae, hexxe, tiax, dynahe, montar, sharte, viconi   PRIMEIRO encontro: recusados sem nunca ter entrado na equipe (o Minsc leva a Dynaheir; a Hexxat e a de Throne of Bhaal; o Tiax vem do consertos_encontro.tph)
  enterro  Nalia 89: CONTROLE, tem de voltar sozinha sem conserto nenhum. Se nao voltar, a leitura dos arquivos inteira precisa ser revista.
As falas "antes" saem de --original, um jogo SEM o conserto (so leitura); as "depois" sao elas com o conserto, e tem de ser iguais as instaladas se a COPIA tiver o 1450.
Uso: ~/.cache/eet-vaga.sh python3 provar_saidas.py COPIA DESTINO [--casos A,B] [--so-comparar]      31 partidas de ~2 min. OLHAR AS FOTOS.
Saida 0 = o antes some, o depois volta e o controle volta; 1 = diferente disso; 2 = falta prova.
"""
import argparse
import json
import re
import struct
import sys
from pathlib import Path

import guarda_data as md
import provar_risco as r  # poe a pasta de ferramentas da EET no caminho
import saidas_p35 as s

p = r.p
import provar_boo as pb  # noqa: E402

eu, E = pb.eu, pb.E
ADEUS = 287868  # texto da resposta do protagonista: qualquer um serve, so para haver em que clicar
TELA = r"""
local uvC
function uvVe(i)
  uvLog('FALA ' .. i .. ' |' .. (tostring(worldNPCDialogText):gsub('[\r\n]+', '; ')) .. '|')
end
uvBom = {}
function uvEscolhe(b)  -- a resposta com este pedaco; se nao esta na tela, segue
  for i, c in ipairs(worldPlayerDialogChoices or {}) do if string.find(c.text, b, 1, true) then uvLog('escolhe ' .. b) worldScreen:OnDialogReplyClick(worldPlayerDialogChoices[i].marker) return end end
  uvSegue(true)
end
function uvSegue(so)  -- escolhe a resposta que leva a pessoa de volta a equipe; sem resposta na tela, segue
  local n = worldPlayerDialogChoices and #worldPlayerDialogChoices or 0
  if n == 0 then worldScreen:StepDialog() return end
  local k, melhor = 1, ''  -- a mais longa que combina: 'Sim.' tambem esta em 'Sim. Ate logo.', que e a despedida da Hexxat
  if not so then for i, c in ipairs(worldPlayerDialogChoices) do for _, b in ipairs(uvBom) do if #b > #melhor and string.find(c.text, b, 1, true) then k = i melhor = b end end end uvLog('escolhe ' .. melhor) end
  worldScreen:OnDialogReplyClick(worldPlayerDialogChoices[k].marker)
end
"""
# caso: (pessoa no jogo, ficha, campanha da partida, capitulo, area de partida, [(dialogo, fala, segundos de espera, onde procurar)], [dialogos em que ela responde quando a chamam])
CASOS = {
    "enterro": ("Nalia", "NALIA8", "SOA", 14, "AR0500", [("naliaj", 89, 9000, "AR0406")], ["naliap"]),
    "jaheira": ("Jaheira", "JAHEIR7", "SOA", 14, "AR0500", [("jaheiraj", 527, 0, "AR0406")], ["jaheirap"]),
    "nalia": ("Nalia", "NALIA8", "SOA", 14, "AR0500", [("naliaj", 5, 0, "AR0406")], ["naliap"]),
    "hexxat": ("Hexxat", "OHHEX8", "SOA", 14, "AR0500", [("hexxatj", 350, 0, "AR0406")], ["hexxatp"]),
    "aerie": ("Aerie", "AERIE10", "TOB", 20, "AR5000", [("aeriej", 290, 0, "AR4500")], ["aerie25p", "aeriep"]),
    "edwin": ("Edwin", "EDWIN", "BG1", 2, "BG2300", [("edwinj", 282, 0, "BG2301")], ["edwinp_"]),
    "keldorn": ("Keldorn", "KELDOR8", "SOA", 14, "AR0500", [("keldorj", 7, 9000, "AR0903"), ("keldorj", 42, 24000, "AR0903")], ["keldorp"]),
}
CASOS["anomen"] = ("Anomen", "ANOMEN8", "SOA", 14, "AR0500", [("anomenp", 5, 0, "AR0406")], ["anomenp"])
CASOS["prazo"] = ("Anomen", "ANOMEN8", "SOA", 14, "AR0500", [("banomen", 542, 30000, "AR0903")], ["anomenp"])
CASOS["mkhiin"] = ("Mkhiin", "", "SOD", 8, "BD1000", [("bdmkhiin", 25, 0, "BD1000")], ["bdmkhiin"])  # ficha vazia: ela ja mora na area
PASSA = {"prazo": "AR0505"}  # onde o roteiro da area decide, antes de o grupo ir procurar
ROTEIRO = {"prazo": ("consertos_p35.tph", "ar0505")}
SEM_EQUIPE = {"mkhiin": ('SetGlobal("BD_Baeloth_Intro","GLOBAL",6)', 'SetGlobal("bd_npc_camp_chapter","GLOBAL",2)', 'SetGlobal("bd_plot","GLOBAL",199)')}  # antes de entrar na area: a luta com o Baeloth ja passou
ESCOLHE = {"mkhiin": "teu nome não significa nada"}  # a resposta que abre a fala
ENCONTRO = {"minscd", "skie", "naliae", "hexxe", "tiax", "dynahe", "montar", "sharte", "viconi"}  # criados ao lado do grupo, sem entrar nele; ficha com "+" = mais de uma pessoa
CASOS["minscd"] = ("Minsc", "MINSC+DYNAHE", "BG1", 2, "BG2300", [("minsc", 12, 0, "BG2301")], ["minscp_"])
CASOS["dynahe"] = ("Dynaheir", "MINSC+DYNAHE", "BG1", 2, "BG2300", [("minsc", 12, 0, "BG2301")], ["dynahp"])
CASOS["montar"] = ("Montaron", "", "BG1", 2, "BG2700", [("montar", 8, 0, "BG2301")], ["montap"])
CASOS["sharte"] = ("Sharteel", "SHARTE4", "BG1", 2, "BG2300", [("sharte", 5, 0, "BG2301")], ["shartp"])
CASOS["viconi"] = ("Viconia", "VICONI8", "SOA", 14, "AR0500", [("viconi", 26, 0, "AR0800")], ["viconip"])
NO_LUGAR = {"montar": ("Montaron", "Xzar")}  # ja estao na area deles, e a fala os manda andar ate um ponto DELA antes de sair: o grupo e que vai ate la
FALA = {"dynahe": "Minsc"}  # quem recusa fala por outra pessoa, e e esta que se chama de volta
CASOS["skie"] = ("Skie", "SKIE", "BG1", 2, "BG2300", [("skie", 4, 0, "BG2301")], ["skiep"])
CASOS["naliae"] = ("Nalia", "NALIA8", "SOA", 14, "AR0500", [("nalia", 31, 0, "AR0406")], ["naliap"])
CASOS["hexxe"] = ("Hexxat", "OHHEX25", "TOB", 20, "AR4500", [("hexxa25a", 15, 0, "AR4500")], ["hexxa25p"])
CASOS["tiax"] = ("Tiax", "TIAX", "BG1", 2, "BG2300", [("tiax", 4, 0, "BG2300")], ["tiaxp"])
DIALOGO = {"tiax": ("consertos_encontro.tph", "tiax", "bg1600", ("tiax", "tiaxp"))}  # o conserto e um .tph: roda o dialogo inteiro
ESCOLHE["tiax"] = "homenzinho retardado"
CONTROLE = "enterro"
CASOS["familia"] = ("Keldorn", "KELDOR8", "SOA", 14, "AR0500", [("keldorp", 20, 9000, "AR1003")], ["keldorp"])
FORA = {"anomen": ('SetGlobal("SaerkPlot","GLOBAL",1)', 'SetGlobal("TalkedCor","GLOBAL",0)'),  # o gatilho da despedida, aceso antes de a pessoa sair
        "familia": ('SetGlobal("KeldornLeave","GLOBAL",4)',)}  # a primeira resposta da 19 leva a 20
RODAR = ("enterro-antes", "jaheira-antes", "jaheira-depois", "nalia-antes", "nalia-depois", "hexxat-antes", "hexxat-depois", "aerie-antes", "aerie-depois", "edwin-antes", "edwin-depois", "keldorn-antes", "keldorn-depois", "anomen-antes", "anomen-depois", "familia-antes", "familia-depois",
         "prazo-antes", "prazo-depois", "mkhiin-antes", "mkhiin-depois",
         *(f"{x}-{y}" for x in ("minscd", "skie", "naliae", "hexxe", "tiax", "dynahe", "montar", "sharte", "viconi") for y in ("antes", "depois")))
VISITA = {"aerie": "AR4500"}  # em Throne of Bhaal o Plano de Bolso vem antes de Saradush


def consertar(acoes, conserta):
    """troca pelo conteudo; EscapeArea() solto nao pega o que esta dentro de um ActionOverride"""
    for c in conserta:
        solto = "" if c["antes"].startswith("ActionOverride") else r"(?<!,)"
        acoes, n = re.subn(solto + r"\s*".join(re.escape(x) for x in c["antes"].split()), lambda _m, c=c: c["depois"], acoes, flags=re.I)
        if not n:
            raise ValueError(f"o conserto nao achou {c['antes']}")
    return acoes


DUAS_NA_LINHA = s.DUAS


def conversa(texto, acoes):
    """um .dlg de uma fala so, com o texto e as acoes dadas. O motor le UMA acao por linha: na mesma linha, so a primeira roda (visto em 26/12, e nenhuma das 2324 saidas do jogo tem duas)"""
    if DUAS_NA_LINHA.search(acoes):
        raise ValueError("duas acoes na mesma linha: o jogo so faria a primeira")
    g, a = b"True()", acoes.encode("latin-1")
    fim = 0x34 + 16 + 32
    b = struct.pack("<8s11I", b"DLG V1.0", 1, 0x34, 1, 0x44, fim, 1, fim + 8, 0, fim + 8, 1, 0)
    b += struct.pack("<IIIi", texto, 0, 1, 0) + struct.pack("<IiiII8sI", 1 | 4 | 8, ADEUS, -1, 0, 0, b"", 0)
    return b + struct.pack("<II", fim + 16, len(g)) + struct.pack("<II", fim + 16 + len(g), len(a)) + g + a


VAI = re.compile(r"EscapeAreaMove|MoveBetweenAreas", re.I)  # a despedida ja consertada nao tem mais EscapeArea


def saida_de(l, dlg, fala):
    """(texto, acoes) da saida desta fala, lidos da copia"""
    _g, ts, texto = s.ler_dlg(l.ler(dlg, "dlg"))[fala]
    vivas = [a.strip() for c, a, _p, _n in ts if not s.DESLIGADA.search(c)]
    return texto, next(a for a in [x for x in vivas if "leaveparty" in x.lower() or s.FORA.search(x) or s.LIMBO.search(x)] + [x for x in vivas if VAI.search(x)])


def remendar(d, fala, acoes):
    """o mesmo .dlg com a acao de saida desta fala trocada: o texto novo vai para o fim do arquivo, e so o endereco dele muda"""
    if DUAS_NA_LINHA.search(acoes):
        raise ValueError("duas acoes na mesma linha: o jogo so faria a primeira")
    os_, _nt, ot = struct.unpack_from("<3I", d, 12)
    oa = struct.unpack_from("<I", d, 0x28)[0]
    pt, nt = struct.unpack_from("<II", d, os_ + 16 * fala + 4)
    for k in range(pt, pt + nt):
        f, ia = struct.unpack_from("<I", d, ot + 32 * k)[0], struct.unpack_from("<I", d, ot + 32 * k + 16)[0]
        if f & 4:
            o, n = struct.unpack_from("<II", d, oa + 8 * ia)
            velha = d[o:o + n].decode("latin-1")
            if "leaveparty" in velha.lower() or s.FORA.search(velha) or s.LIMBO.search(velha):
                a, b = acoes.encode("latin-1"), bytearray(d)
                struct.pack_into("<II", b, oa + 8 * ia, len(d), len(a))
                return bytes(b) + a
            if s.limpo(velha) == s.limpo(acoes):
                return bytes(d)  # a copia ja tem o conserto instalado (26/12): joga o que esta la, sem trocar nada
    raise ValueError(f"a fala {fala} nao tem saida")


def montar(l, casos, respostas, copia=None, feito=None):
    """{arquivo: conteudo}; feito = jogo com o 1450, de onde o "depois" sai como foi instalado; l = o jogo sem o conserto, copia = onde se joga (so os casos de FORA usam)"""
    out = {}
    for caso in casos:
        nome, quando = caso.split("-")
        if nome in DIALOGO:
            import roteiro_consertado
            tph, dlg, bcs, junto = DIALOGO[nome]
            out[f"{dlg}.dlg"] = l.ler(dlg, "dlg") if quando == "antes" else roteiro_consertado.consertar(next(iter(l.over.values())).parent.parent, Path(__file__).with_name(tph), [bcs], 1, junto)[dlg][0]
            continue
        for i, (dlg, fala, _t, _a) in enumerate(CASOS[nome][5]):
            texto, acoes = saida_de(l, dlg, fala)
            r_ = respostas.get(f"{dlg}:{fala}", {})
            if r_.get("conserta") and s.marca(acoes) not in r_["marcas"]:
                raise ValueError(f"{dlg} {fala}: o jogo de --original ja tem o conserto, ou outra acao; usar um sem o 1450")
            if quando != "antes":
                pronta = saida_de(feito, dlg, fala)[1] if feito else None
                if pronta and r_.get("conserta") and s.marca(pronta) in r_["marcas"]:
                    raise ValueError(f"{dlg} {fala}: o jogo de --instaladas nao tem este conserto")
                acoes = pronta.replace("\r", "") if pronta else consertar(acoes, r_.get("conserta", []))
            out.update({f"{dlg}.dlg": remendar(copia.ler(dlg, "dlg"), fala, acoes)} if nome in FORA or nome in SEM_EQUIPE else {f"UVS{RODAR.index(caso)}{i}.dlg": conversa(texto, acoes)})
        if nome in ROTEIRO:
            import roteiro_consertado
            tph, bcs = ROTEIRO[nome]
            out[f"{bcs}.bcs"] = l.ler(bcs, "bcs") if quando == "antes" else roteiro_consertado.consertar(next(iter(l.over.values())).parent.parent, Path(__file__).with_name(tph), [bcs])[bcs][0]
    return out


def rumo(dlgs):
    """os pedacos de resposta que levam a um JoinParty, por qualquer caminho destes dialogos; <NOME> some, porque o jogo o troca"""
    leva, mudou = set(), True
    while mudou:
        mudou = False
        for d, es in dlgs.items():
            for i, (_g, ts, _r) in enumerate(es):
                if (d, i) not in leva and any("joinparty" in a.lower() or (p, n) in leva for _c, a, p, n in ts):
                    leva.add((d, i))
                    mudou = True
    return leva


def respostas_boas(l, nomes):
    """textos das respostas que chamam a pessoa de volta (os refs vem do .dlg, que o ler_dlg nao guarda)"""
    dlgs = {n: s.ler_dlg(l.ler(n, "dlg")) for n in nomes}
    leva, out = rumo(dlgs), []
    for n in nomes:
        d = l.ler(n, "dlg")
        os_, ot = struct.unpack_from("<I", d, 12)[0], struct.unpack_from("<I", d, 20)[0]
        for i, (_g, ts, _r) in enumerate(dlgs[n]):
            pt = struct.unpack_from("<I", d, os_ + 16 * i + 4)[0]
            for k, (_c, a, p, prox) in enumerate(ts):
                f, ref = struct.unpack_from("<II", d, ot + 32 * (pt + k))
                if f & 1 and ("joinparty" in a.lower() or (p, prox) in leva):
                    out.append(max(re.split(r"<[A-Z_]+>|[\r\n]+", l.txt(ref)), key=len).strip()[:60])
    return sorted({x for x in out if len(x) > 3})


def bases(destino, casos):
    """{caso: partida-base na campanha dele}"""
    out = {}
    for c in casos:
        campanha = CASOS[c.split("-")[0]][2]
        if campanha != "BG1":
            pasta = destino / f"base-{campanha}" / "000000007-Base"
            if not pasta.exists():
                g = r.v.gam_de(pb.base_bg2(pasta))
                g.write_bytes(g.read_bytes()[:0x94] + campanha.encode().ljust(8, b"\0") + g.read_bytes()[0x9C:])
            out[c] = pasta
        else:
            out[c] = p.BASE
    return out


def sozinho(caso):
    """caso que troca um arquivo do proprio jogo: um por vez"""
    return caso.split("-")[0] in {*FORA, *SEM_EQUIPE, *ROTEIRO, *DIALOGO}


def fases(caso):
    quem, cre, _campanha, cap, area, saidas, _falas = CASOS[caso.split("-")[0]]
    grava = "game:SelectAll() game:CenterOnGroupLeader() " + E("SaveGame(1)")
    nome = caso.split("-")[0]
    visita, solta = VISITA.get(nome), SEM_EQUIPE.get(nome)
    out = [(1500, "if not uvC then uvC = C or CLUAConsole:new() end"), (9000, " ".join(E(x) for x in (f'SetGlobal("Chapter","GLOBAL",{cap})', *(solta or ()))) + f" uvC:MoveToArea('{visita or area}')")]
    out += [(3000, eu(quem, "JumpToObject(Player1)"))] if solta else [(3000, " ".join(f"uvC:CreateCreature('{x}')" for x in cre.split("+")) + (" " + eu(quem, *(f'ChangeAIScript("",{x})' for x in ("OVERRIDE", "CLASS", "RACE", "GENERAL", "DEFAULT"))) if nome in ENCONTRO else " " + eu(quem, "SetNumTimesTalkedTo(1)", "JoinParty()")))]
    if nome in NO_LUGAR:
        out[-1] = (3000, " ".join(eu(x, *(f'ChangeAIScript("",{y})' for y in ("OVERRIDE", "CLASS", "RACE", "GENERAL", "DEFAULT"))) for x in NO_LUGAR[nome]) + " " + E(f'ActionOverride(Player1,JumpToObject("{quem}"))'))
    if visita:  # quem chega a Saradush passou antes pelo Plano de Bolso NA EQUIPE: e la que o jogo troca o roteiro dela pelo de Throne of Bhaal; sem isso o roteiro antigo a apaga (K#PartyToB)
        out += [(9000, f"game:SelectAll() uvC:MoveToArea('{area}')"), (6000, "uvLog('chegou')")]
    out += [(5000, grava), (500, "uvLog('dentro.')")]
    aceso = FORA.get(nome)
    for i, (_d, _f, tempo, onde) in enumerate(saidas):
        abre = " ".join(E(x) for x in aceso) + " " + eu(quem, "LeaveParty()", "SetLeavePartyDialogFile()") if aceso else eu(quem, "StartDialogNoSet(Player1)") if solta or nome in DIALOGO else eu(FALA.get(nome, quem), f'StartDialogOverride("UVS{RODAR.index(caso)}{i}",Player1)')
        out += [(9000, abre), (3500, f"uvVe({i})"), (300, f"uvLog('tela{i}.')")] + [(2500, f"uvEscolhe({json.dumps(ESCOLHE[nome], ensure_ascii=False)})" if nome in ESCOLHE else "uvSegue(true)")] * (3 if aceso or solta or nome in DIALOGO else 1)
        out += [(12000, E(f"AdvanceTime({tempo})"))] if tempo else [(9000, "uvLog('espera')")]
        out += [(12000, f"game:SelectAll() uvC:MoveToArea('{PASSA[nome]}')"), (500, "uvLog('passou')")] if nome in PASSA else [(20000, "uvLog('passou')")] if nome in NO_LUGAR else []  # o tempo de andar ate o ponto
        out += [(3000, f"game:SelectAll() uvC:MoveToArea('{onde}')"), (12000, grava), (500, f"uvLog('la{i}.')"), (9000, eu(quem, "StartDialogNoSet(Player1)")), (3500, f"uvVe('volta{i}')"), (300, f"uvLog('chama{i}.')")]
        out += [(1800, "uvSegue()")] * (16 if nome == "hexxe" else 8) + [(5000, grava), (500, f"uvLog('volta{i}.')")]
        if i + 1 < len(saidas):  # volta a equipe de qualquer jeito, e sai de la: a proxima saida nao pode ser no lugar da espera
            out += [(9000, eu(quem, "JoinParty()")), (3000, f"game:SelectAll() uvC:MoveToArea('{area}')")]
    return out + [(8000, "uvLog('fim')")]


def passos(caso):
    n, meio = len(CASOS[caso.split("-")[0]][5]), "log:UVREF.passou foto:meio " if caso.split("-")[0] in {*PASSA, *NO_LUGAR} else ""  # cada log espera so 40 s
    return "log:UVREF.dentro[.] saves:dentro,0 " + " ".join(f"log:UVREF.tela{i}[.] foto:fala{i} {meio}log:UVREF.la{i}[.] foto:la{i} saves:la{i},0 log:UVREF.chama{i}[.] foto:chama{i} log:UVREF.volta{i}[.] saves:volta{i},0"
                                                       for i in range(n)) + " log:UVREF.fim"


def onde_esta(destino, caso, parada, quem):
    """(na equipe?, area) da pessoa neste save; () = nao existe; None = falta o save"""
    g = next(iter(sorted((x for x in (destino / caso / parada).rglob("*") if x.name.lower() == "baldur.gam"), key=lambda x: -x.stat().st_mtime)), None)
    if not g:
        return None
    todos = [(d, a, c) for d, a, _i, c in pb.pessoas(g.read_bytes(), quem)]
    if caso.split("-")[0] not in ENCONTRO:
        return next(((d, a) for d, a, _c in todos), ())
    import provar_liia  # quem nunca entrou na equipe mora na area, dentro do .sav
    s_ = next(x for x in g.parent.iterdir() if x.name.lower() == "baldur.sav")
    todos += [(False, n[:-4].upper(), c) for n, b in provar_liia.areas(s_.read_bytes()).items() if n.endswith(".are") for x, morto, c in fichas(b) if x == quem.lower() and not morto]
    return escolher(todos, quem) or next(((None, a) for _d, a, c in todos if a == CASOS[caso.split("-")[0]][4]), ())


def fichas(are):
    """[(nome de roteiro, morto?, cre)] da area salva"""
    o, n = struct.unpack_from("<I", are, 0x54)[0], struct.unpack_from("<H", are, 0x58)[0]
    for i in range(n):
        a, k = struct.unpack_from("<II", are, o + 272 * i + 0x88)
        c = are[a:a + k]
        if c[:4] == b"CRE ":
            yield c[0x280:0x2A0].split(b"\0")[0].decode("latin-1").lower(), bool(struct.unpack_from("<I", c, 0x20)[0] & 0x800), c


def escolher(todos, quem):
    """a partida-base ja tem a mesma pessoa no lugar de origem: vale quem esta na equipe, ou quem tem a marca de dispensado (a Hexxat usa 0, e em Throne of Bhaal so ha uma)"""
    return next(((True, a) for d, a, _c in todos if d), None) or next(((False, a) for _d, a, c in todos if quem == "Hexxat" or pb.local(c, "KickedOut") == 1), ())


def julgar(casos, estado):
    """[(certo? ou None, texto)]; estado(caso, parada) = onde_esta"""
    out = []
    for caso in casos:
        nome, quando = caso.split("-")
        quem, _cre, _camp, _k, _a, saidas, _f = CASOS[nome]
        u = len(saidas) - 1
        paradas = ["dentro"] + [f"{x}{i}" for i in range(u + 1) for x in ("la", "volta")]
        st = {q: estado(caso, q) for q in paradas}
        if any(x is None for x in st.values()) or (nome not in {*SEM_EQUIPE, *ENCONTRO} and not (st["dentro"] and st["dentro"][0])):
            out.append((None, f"{caso}: falta save, ou {quem} nem entrou na equipe {st}"))
            continue
        la, volta, area = st[f"la{u}"], st[f"volta{u}"], saidas[u][3]
        espera, voltou = bool(la) and not la[0] and la[1] == area, bool(volta) and volta[0]
        if u and not (st["la0"] and st["la0"][1] == area):
            out.append((None, f"{caso}: nem a primeira volta aconteceu {st['la0']}"))
            continue
        some = quando == "antes" and nome != CONTROLE
        if some and nome in DIALOGO and f"{nome}-depois" not in casos:  # "nao voltou" tambem sai quando a chamada nem abriu; so o par mostra que ela funciona (Duet, 27/12)
            out.append((None, f"{caso}: sozinho nao prova; rode junto com {nome}-depois"))
            continue
        if some and nome not in DIALOGO and la and la[0] is None:  # continua onde estava: a saida nem aconteceu, e "sumiu" seria falso (o Montaron, 26/12)
            out.append((None, f"{caso}: {quem} nem saiu de {la[1]}"))
            continue
        out.append((((nome in DIALOGO or not espera) and not voltou) if some else (espera and voltou), f"{caso}: {('fica, mas não pode entrar' if nome in DIALOGO else 'tem de sumir') if some else 'tem de esperar em ' + area + ' e voltar'}; no save esta {la or 'em lugar nenhum'}, depois de chamado {volta or 'em lugar nenhum'}"))
    return out


def achar(pasta, nome):
    """o arquivo com este nome, em maiuscula ou minuscula; se nao existe, o caminho novo"""
    return next((f for f in pasta.iterdir() if f.name.lower() == nome.lower()), pasta / nome)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--original", type=Path, default=Path.home() / "Jogos/_prova-helm")
    ap.add_argument("--instaladas", type=Path, help='jogo com o 1450: o "depois" roda com as acoes de la, na ordem em que foram instaladas (so leitura)')
    ap.add_argument("--casos", default=",".join(RODAR))
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--juntos", type=int, default=1)
    o = ap.parse_args(argv)
    pedidos = [c.strip() for c in o.casos.split(",") if c.strip()]
    if errados := [c for c in pedidos if c not in RODAR]:
        ap.error(f"caso que nao existe: {', '.join(errados)}. Existem: {', '.join(RODAR)}")
    if not pedidos:
        ap.error(f"nenhum caso pedido. Existem: {', '.join(RODAR)}")
    o.copia, casos = o.copia.resolve(), [c for c in RODAR if c in pedidos]
    if not o.copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    if not o.so_comparar:
        from lojas_itens import Leitor
        l = Leitor(o.copia)
        bons = "uvBom = {" + ", ".join(json.dumps(x, ensure_ascii=False) for x in sorted({x for c in casos for x in respostas_boas(l, CASOS[c.split("-")[0]][6])})) + "}\n"
        o_jogo, resp = Leitor(o.original), json.loads(s.RESPOSTAS.read_text(encoding="utf-8"))
        faltam = [c for c in {x for c in casos for x in CASOS[c.split("-")[0]][1].split("+")} - {""} if not l.ler(c.lower(), "cre")]
        if faltam:
            sys.exit(f"ficha que nao existe: {faltam}")
        for grupo in [[c for c in casos if not sozinho(c)]] + [[c] for c in casos if sozinho(c)]:  # o dialogo inteiro e um so na copia: um caso por vez
            arq = montar(o_jogo, grupo, resp, l, Leitor(o.instaladas) if o.instaladas else None)
            antes = {n: md.le(f) if (f := achar(o.copia / "override", n)).exists() else None for n in arq}
            try:
                for n, b in arq.items():
                    achar(o.copia / "override", n).write_bytes(b)
                for n, z in (p.rodar(o.copia, o.destino, {c: fases(c) for c in grupo}, {c: passos(c) for c in grupo}, base=bases(o.destino, grupo), juntos=o.juntos, extra=TELA.replace("uvBom = {}\n", bons)) if grupo else {}).items():
                    print(f"== {n}", *(y[:200] for y in z if y.startswith(("FALA", "escolhe", "ERRO", "nao"))), sep="\n   ")
            finally:
                for n, b in antes.items():
                    f = achar(o.copia / "override", n)
                    md.devolve(f, b) if b is not None else f.unlink(missing_ok=True)
    js = julgar(casos, lambda c, q: onde_esta(o.destino, c, q, CASOS[c.split("-")[0]][0]))
    print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'DIFERENTE':9} {z}" for ok, z in js), sep="\n")
    return 2 if any(ok is None for ok, _ in js) else int(not all(ok for ok, _ in js))


if __name__ == "__main__":
    sys.exit(main())
