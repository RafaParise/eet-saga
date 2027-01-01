#!/usr/bin/env python3
"""provar_ida_ao_vale.py - ida e volta aos dois Icewind Dale com seis na equipe, dois convidados e três familiares, numa CÓPIA (P82; pc-linux, 26/12/2026)

É a provar_viagem.py da EET (a conversa com o Maladernoth, a cena de ida e a de volta do próprio jogo) com mais cinco ao lado: Minsc e Dynaheir como
7º e 8º, e o familiar do protagonista e de dois criados. Um dos familiares leva um item de marca. Confere em cada parada quem está com a equipe,
e na volta: vida, itens e dono de cada um, e a equipe pelas mesmas contas da prova da EET.
Uso: python3 provar_ida_ao_vale.py COPIA DESTINO [--segunda] [--mochila] [--sem-convidados] [--sem-familiares] [--deixados] [--escape ida|volta] [--tranca] [--consertado] [--desarmados] [--recruta volta|antes|pausa] [--espera S] [--sem-divida] [--so-comparar]     ~4 min
     --segunda: Athkatla e Icewind Dale 2 (IW1000); sem ela, Barba de Ulgoth e Icewind Dale 1 (ID1006)
     --mochila: o familiar do 2º viaja guardado na mochila do dono
     --sem-convidados, --sem-familiares: controle, para saber de quem é o defeito
     --deixados: os convidados ficam em outra área, ainda convidados, e a equipe viaja sem eles (em 26/12 travou em 2 de 3 enquanto a prova apertava Escape até a cena; sem o Escape, em nenhuma de 4)
     --escape ida|volta: aperta Escape de segundo em segundo na tela preta da ida ou na cena da volta, como um jogador impaciente
     --tranca: esconde a interface logo depois do conserto da EET, como na partida que travou; --consertado: joga com o volta_do_vale.tph posto só durante a prova
     --recruta volta: depois da volta o Kivan sai da equipe e é chamado de novo pela conversa dele (P177: relato de conversa de recrutar quebrada depois do Icewind Dale)
     --recruta pausa: depois da volta, em vez da conversa, só pausa e despausa duas vezes (previsão do univo-core, lida no motor: a despausa também cobra a dívida)
     --sem-divida: joga com o chegada_sem_divida.tph posto só durante a prova
     --recruta antes: o controle, sem viagem nenhuma (~2 min); --espera S: segundos entre a volta e a despedida (26/12: logo depois, a conversa levou a interface embora em 2 de 2)
     --desarmados: joga com o convidados_desarmados.tph (P23): os dois convidados chegam sem nada, o que levavam está no baú da equipe, e o Khalid parado na praça, que não é convidado, fica com o dele
Saída 0 = os cinco foram e voltaram iguais; 1 = sumiu ou mudou algo; 2 = a partida não chegou lá
"""
import argparse
import re
import struct
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))

import provar_dois_convidados as dois  # noqa: E402
import provar_viagem as vi  # noqa: E402
import roteiro_consertado as rc  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

p, r, v, c = vi.p, vi.r, vi.v, vi.c
BASE = Path.home() / ".cache/eet-prova-volta/base"
SAVES = Path.home() / "Jogos/_saves-do-windows"
DONOS = ("Player1", '"UVT0"', '"UVT1"')
BICHOS = ("uvfam0", "uvfam1", "uvfam2")
MARCA = "MISC07"  # colar comum: vai com o 3º familiar
BAU = "IWD_CONTAINER"
PRESOS = ("MISC84",)  # o Bubu: o jogo não deixa ninguém tirá-lo do Minsc (marca "pode largar" desligada no item)
PARADO = "KHALID"  # recrutável que só está na praça (KHALID4)
FAMILIAR = dois.FAMILIAR


def equipe():
    """o save do Rafael de onde a prova da EET tira os criados (só leitura)"""
    return next(iter(sorted(x for x in SAVES.glob("**/000000007-(Rafael Parise)-Pr*") if "Morte De Gorion" in str(x))), None)


def em(quem, *acoes):
    return " ".join(r.eval_(f'ActionOverride("{quem}",{a})') for a in acoes)


def extras(convidados=True, familiares=True, deixados=False, capitulo=""):
    """o que se faz antes da viagem, no lugar em que o save começa: [(ms, Lua)]"""
    ev = r.eval_
    cria = " ".join(f"C:CreateCreature('{f}') " + em(q, "SetNumTimesTalkedTo(1)", "ClearActions(Myself)") for q, f in dois.DOIS.items())
    # a ordem é a da conversa de convite: global primeiro. Com ele por último, quem acabou de ser criado fica para trás na primeira viagem (visto em 26/12)
    # capitulo: só depois de virarem convidados. O roteiro do Minsc e da Dynaheir do primeiro jogo os apaga fora da equipe com o capítulo acima de 7
    ultimo, primeiro = (["MakeGlobalOverride()"], []) if deixados else ([], ["MakeGlobalOverride()"])
    vira = " ".join(em(q, *primeiro, "ChangeEnemyAlly(Myself,FAMILIAR)", "AddFamiliar()", *(f'ChangeAIScript("",{x})' for x in ("OVERRIDE", "CLASS", "RACE", "GENERAL", "DEFAULT")),
                       "JumpToObject(Player1)", *ultimo) for q in dois.DOIS)
    chama = [(5000, ev(f'ActionOverride({q},ReallyForceSpellRES("SPWI123",{q}))')) for q in DONOS]  # uma de cada vez: juntas, só um nasce
    if not convidados:
        cria = vira = ""
    if not familiares:
        chama = [(1000, "")] * 3  # as fases contam igual com e sem eles
    return [(3000, ev('SetGlobal("TUTFAM01","GLOBAL",1)') + " " + cria), (4000, vira), (3000, capitulo), *chama, (2000, "uvLog('nomes')")]


# despedida (a fala dele fecha sozinha), save, conversa com a resposta que o chama de volta, save
RECRUTA = [(12000, "uvFalas, uvDespede = 0, Infinity_GetClockTicks() " + r.eval_('ActionOverride("KIVAN",LeaveParty())')), (6000, p.OLHA + r.eval_("SaveGame(1)")),
           (14000, "uvAcha = {'devêssemos nos reunir'} " + r.eval_('ActionOverride("KIVAN",StartDialogNoSet(Player1))')), (6000, p.OLHA + r.eval_("SaveGame(1)"))]

PAUSA = [(3000, "uvLog('pausa') worldScreen:TogglePauseGame(true)"), (6000, "uvLog('despausa') worldScreen:TogglePauseGame(true)"),
         (3000, "uvLog('pausa') worldScreen:TogglePauseGame(true)"), (12000, "uvLog('despausa') worldScreen:TogglePauseGame(true)")]


# --rico: o que nenhuma partida levava ate 29/12 (conferir_universo.py): coisas ganhas num Vale, com carga, e bolsas com conteudo, uma com a equipe e outra com um convidado
RICO = {"Player2": [("WANDFRE", 5, 4, 3), ("GARROW", 40, 0, 0), ("MOONBOW", 3, 2, 0), ("AURIL", 0, 2, 0), ("BAG02", 0, 0, 0)], '"DYNAHEIR"': [("ULRING", 3, 2, 1), ("BAG03", 0, 0, 0)]}
BOLSAS = {"BAG02.STO": [("MISC18", 3), ("GVALOR1", 1)], "BAG03.STO": [("AROW03", 20), ("BULL02", 7)]}


def base_rica(base, onde, copia):
    """copia do save-base com as bolsas ja cheias: o conteudo mora no save pelo nome delas"""
    import shutil

    import provar_saidas  # noqa: F401  poe as ferramentas da EET no caminho
    shutil.copytree(base, onde)
    sav, l = vi.pas.arquivo(onde, "baldur.sav"), Leitor(copia)
    for n, itens in BOLSAS.items():
        sav.write_bytes(vi.pas.por_no_sav(sav.read_bytes(), n, vi.pas.encher(l.ler(n[:-4].lower(), "sto"), itens)))
    return onde


def fases(rota, mochila=False, convidados=True, familiares=True, deixados=False, desarmados=False, recruta="", espera=0, rico=False):
    base = [x for x in vi.fases(rota) if x[1]]  # a da EET ganhou uma fase vazia em 26/12, 19h13, e as minhas mudaram de número sem aviso
    assert len(base) == 8 and rota["cena"] in base[5][1], "a prova da EET mudou de fases: acertar esta"
    if recruta == "antes":
        return [base[0], base[1], *RECRUTA, base[-1]]
    cap = r.eval_(f'SetGlobal("Chapter","GLOBAL",{rota["capitulo"]})')
    assert cap in base[0][1]
    base[0] = (base[0][0], base[0][1].replace(cap, ""))
    assert "SaveGame" in base[6][1], "a fase que salva na volta mudou de lugar na prova da EET"
    base[6] = (base[6][0], VOLTOU % rota["tempo"] + base[6][1])
    marca = r.eval_(f'ActionOverride("uvfam2",GiveItemCreate("{MARCA}",Myself,1,0,0))')
    if not familiares:
        marca = ""
    if rico:
        marca += " " + " ".join(r.eval_(f'GiveItemCreate("{i}",{q},{x},{y},{z})') for q, its in RICO.items() for i, x, y, z in its)
    if rota["tempo"] == 2:  # a Nalia mora no AR0406 e puxa conversa no meio do feitiço; com a equipe cheia, o jogo para na tela de quem sai (esc2-volta-c, 26/12)
        marca += " " + r.eval_('ActionOverride("nalia",DestroySelf())')
    if mochila and rota["tempo"] == 1:  # pela conversa dele
        marca += " " + r.eval_('ActionOverride("uvfam1",JumpToObject("UVT0"))') + " " + r.eval_('ActionOverride("uvfam1",Dialogue("UVT0"))')
    elif mochila:  # no AR0406 a conversa não abriu em duas partidas (26/12): as mesmas ações dela, com o item da forma do coelho no BG2 (uvfd12)
        marca += " " + " ".join(r.eval_(x) for x in ('ActionOverride("uvfam1",GivePartyAllEquipment())', 'ActionOverride("UVT0",GiveItemCreate("uvf121",Myself,0,0,0))', 'ActionOverride("uvfam1",DestroySelf())'))
    # o mago puxa conversa sozinho assim que vê o herói, e a viagem começaria no meio do salvar da prova (limpo1c, esc-ida1, 26/12).
    # Ele só aparece a partir do capítulo da rota: a equipe chega um capítulo antes, salva, e só então o capítulo muda, ele surge e fala
    antes = r.eval_(f'SetGlobal("Chapter","GLOBAL",{rota["capitulo"] - 1})')
    assert "FCIWDELM" in base[3][1]
    # ao lado do lugar em que ele surge: de longe ele não vê o herói e não fala (esc-volta-c1 e c2, 26/12)
    base[3] = (base[3][0], r.eval_(f'ActionOverride(Player1,JumpToPoint({"[345.480]" if rota["tempo"] == 1 else "[1015.1375]"}))') + " " + cap)
    if desarmados:  # nasce já na praça: criado antes, ficaria na área em que o save começa (p23 v1, 26/12)
        marca += f" C:CreateCreature('{PARADO}4') " + em(PARADO, "MakeGlobalOverride()", "SetNumTimesTalkedTo(1)", "ClearActions(Myself)", *(f'ChangeAIScript("",{x})' for x in ("OVERRIDE", "CLASS", "RACE", "GENERAL", "DEFAULT")))
    tudo = [base[0], *extras(convidados, familiares, deixados, antes), base[1], (9000, marca), *base[2:5], (9000, "uvLog('sossega')"), *base[5:]]
    return tudo[:-1] + [(1000 * espera + 500, "uvLog('respira')")] + (PAUSA if recruta == "pausa" else RECRUTA) + tudo[-1:] if recruta else tudo


# o save da volta so depois de o jogo acabar a volta (o bloco do BG1001 e do AR0406 que marca UVVOLTOU e manda cada um tirar o IDIMBLTZ), mais 3 s para as seis filas. Com o PC cheio o save caia antes e a prova
# reprovava cinco pessoas com um efeito que o jogo ia tirar em seguida (vale-1 da leva 16, 30/12: save na linha 1167 do log, UVVOLTOU na 1427). Teto de 60 s: volta que nao acaba e salva assim mesmo, e reprova
VOLTOU = ("local uvH = Infinity_GetClockTicks() uvDesde = uvDesde or uvH if not uvLimpa and Infinity_GetScriptVarInt('UVVOLTOU%d') == 1 then uvLimpa = uvH end "
          "if uvH - uvDesde < 60000 and not (uvLimpa and uvH - uvLimpa > 3000) then uvN = uvN - 1 uvQ = uvH + 1000 return end if not uvLimpa then uvLog('a volta nao acabou em 60 s') end ")


# esconde a interface logo depois de o conserto da EET rodar: o mesmo estado da partida que travou. Com ela escondida, o relógio da prova também para
TRANCA = """
uvTickSemTranca = uvTick
function uvTick()
  if not uvTrancou and Infinity_GetScriptVarInt('UVVOLTOU%d') == 1 then
    uvTrancou = true
    uvLog('tranca')
    uvA('StartCutSceneMode()') uvA('SetCutSceneLite(TRUE)') uvA('HideGUI()')
  end
  return uvTickSemTranca()
end
"""


# a interface só chama uvTick quando está à vista: "vivo" uma vez por segundo depois do conserto da EET mostra se ela sumiu e se voltou.
# E o Escape do jogador impaciente pode abrir o menu Opções: ele o fecharia (esc-volta5 ficou presa ali, 26/12)
PULSO = """
uvTickSemPulso, uvPulso, uvForaDoMundo = uvTick, 0, 0
function uvTick()
  local t = Infinity_GetClockTicks()
  if Infinity_GetScriptVarInt('UVVOLTOU%d') == 1 and t - uvPulso > 1000 then uvPulso = t uvLog('vivo') end
  if e:GetActiveEngine() == worldScreen then uvForaDoMundo = 0
  elseif uvForaDoMundo == 0 then uvForaDoMundo = t
  elseif uvN > %d and t - uvForaDoMundo > 10000 then uvForaDoMundo = 0 uvLog('fecha o menu') e:SelectEngine(worldScreen) end
  return uvTickSemPulso()
end
"""


# cada menu que abre ou fecha, para saber quem levou a interface embora (26/12: some sozinha segundos depois da volta, 4 de 7 na candidata)
FALA_COM_KIVAN = r.eval_('ActionOverride("KIVAN",StartDialogNoSet(Player1))')
MENUS = """
for _, f in ipairs({'Infinity_PushMenu', 'Infinity_PopMenu'}) do
  local v = _G[f]
  _G[f] = function(...)
    uvLog('menu ' .. f:sub(10, -5) .. ' ' .. tostring((...)))
    if f == 'Infinity_PushMenu' and tostring((...)) == 'WORLD_DIALOG_CONFIRM' then uvFalas = (uvFalas or 0) + 1 end
    return v(...)
  end
end
-- com dois convidados e tres familiares a despedida do dispensado nao abriu sozinha (dez/b2, 27/12; causa em aberto), e a chamada seguinte so ouvia a despedida: o jogador falaria com ele
uvTickSemDespedida = uvTick
function uvTick()
  if uvDespede and Infinity_GetClockTicks() - uvDespede > 5000 then
    uvDespede = nil
    if uvFalas == 0 then uvLog('a despedida nao abriu sozinha em 5 s') FALA_COM_KIVAN else uvLog('a despedida abriu sozinha') end
  end
  return uvTickSemDespedida()
end
""".replace("FALA_COM_KIVAN", FALA_COM_KIVAN)


def sumiu_depois(log, n):
    """segundos de jogo entre a última vez que a interface foi vista e o fim do log, se passar de 8; 0 = ficou à vista. Até 26/12 ninguém olhava isto, e a e1 passou sem interface"""
    i = log.find(f"UVVOLTOU{n},m_nValue=1")
    d = log[i:] if i >= 0 else ""
    if not d:
        return 0
    u = d.rfind("UVREF vivo")
    horas = [(m.start(), int(m[2]) - (300 if m[1] == "UVUNICOS" else 15)) for m in re.finditer(r"Name=(UVQGIRO|UVUNICOS),m_nValue=(\d+)", d)]
    if u < 0:  # nunca mais foi vista: ate 27/12 isto devolvia 0, "ficou a vista" (achado do Duet; nas 73 partidas guardadas nao tinha acontecido)
        return max(round((horas[-1][1] - horas[0][1]) / 15, 1), 1) if horas else 1
    vista = max([h for k, h in horas if k < u], default=0)
    s = (horas[-1][1] - vista) / 15 if vista else 0
    return round(s, 1) if s > 8 else 0


def pulsos(log, n):
    """o que a interface fez depois do conserto da EET: 'sumiu e voltou', 'sumiu' ou 'ficou'; None = a volta não chegou lá"""
    if f"UVVOLTOU{n},m_nValue=1" not in log:
        return None
    linhas = [m[0] for m in re.finditer(rf"UVREF vivo|UVVOLTAS{n},m_nValue=\d|UVLUGAR,m_nValue=\d+", log[log.index(f"UVVOLTOU{n},m_nValue=1"):])]
    primeiro = next((i for i, x in enumerate(linhas) if "vivo" in x), None)
    if primeiro is None:
        return "sumiu"
    return "sumiu e voltou" if any("UVVOLTAS" in x for x in linhas[:primeiro]) else "ficou"


def lua(rota, mochila=False, tranca=False, **quem):
    acha = ", ".join(f"'{x}'" for x in vi.ACHA + rota["falas"] + (["mochila"] if mochila else []))
    fala = re.sub(r"uvAcha = \{.*?\}", lambda _: f"uvAcha = {{{acha}}}", vi.conv.FALA, count=1)
    return r.MOTOR + fala + (TRANCA % rota["tempo"] if tranca else "") + PULSO % (rota["tempo"], len(extras()) + 8) + MENUS + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in fases(rota, mochila, **quem)) + "}\n"


def passos(rota, mochila=False, escape="", recruta=""):
    """Escape só para passar o vídeo e o texto da chegada. Até 26/12 ele era apertado de 3 em 3 s até a cena de volta começar, e uma tecla dessas pode cair dentro dela"""
    if recruta == "antes":
        f = lambda n: f"log:UVREF.fase.{n}[.] " * 4  # noqa: E731
        return (v.ABRE + f(3) + "espera:4 foto:despede " + f(4) + "espera:3 saves:saiu,0 " + f(5) + "espera:2 foto:chama " + f(6) + "espera:3 foto:recrutado saves:recrutado,0 " + f(7)).split()
    k = len(extras()) + 1  # a última fase antes da viagem
    pausa = "".join(f"log:UVREF.fase.{k + n}[.] " * 2 for n in range(9, 14)) + "espera:3 foto:pausou " + f"log:UVREF.fase.{k + 14}[.] " * 2
    aperta = "tecla:Escape espera:1 "  # o jogador impaciente: Escape de segundo em segundo
    fase = lambda n, vezes=4: f"log:UVREF.fase.{n}[.] " * vezes  # noqa: E731
    return (v.ABRE + fase(1) + fase(k + 1) + fase(k + 3) + "espera:3 foto:antes saves:antes,0 " + fase(k + 4) + "espera:6 foto:conversa4 " + (aperta * 20 if escape == "ida" else "espera:20 ")
            + f"pula:UVREF.fase.{k + 5}[.] espera:3 foto:chegada saves:chegada,0 pula:UVREF.fase.{k + 6}[.] " + (fase(k + 7, 1) + aperta * 25 + "espera:15 " if escape == "volta" else fase(k + 7) + "espera:45 ") + "foto:voltando espera:25 foto:voltou "
            + fase(k + 8) + "espera:3 foto:volta saves:volta,0 "
            + (fase(k + 9) + fase(k + 10) + "espera:4 foto:despede " + fase(k + 11) + "espera:3 saves:saiu,0 " + fase(k + 12) + "espera:2 foto:chama " + fase(k + 13) + "espera:3 foto:recrutado saves:recrutado,0 " + fase(k + 14) if recruta == "volta" else pausa if recruta else fase(k + 9))).split()


def locais(b):
    """{nome: valor} das variáveis guardadas na ficha (efeito 187)"""
    o, n = struct.unpack_from("<II", b, 0x2C4)
    return {c.txt(b[i + 0xA0:i + 0xC0]).upper(): struct.unpack_from("<i", b, i + 0x14)[0] for i in range(o, o + 264 * n, 264) if struct.unpack_from("<I", b, i + 8)[0] == 187}


def donos(save):
    """{pessoa da equipe: vaga do familiar dela}"""
    g = v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    out = {}
    for i in range(o, o + 352 * n, 352):
        a, t = struct.unpack_from("<II", g, i + 4)
        b = g[a:a + t]
        nome = "Player1" if struct.unpack_from("<H", g, i + 2)[0] == 0 else c.txt(b[0x280:0x2A0])
        out[nome] = {x: y for x, y in locais(b).items() if x.startswith("UVFAM")}
    return out


def globais(save):
    """[(nome, área, aliança)] de quem está fora da equipe, sem juntar homônimos: o save pode ter o Minsc do jogo e o convidado"""
    g = v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x30)
    out = []
    for i in range(o, o + 352 * n, 352):
        a, t = struct.unpack_from("<II", g, i + 4)
        b = g[a:a + t]
        out.append((c.txt(b[0x280:0x2A0]), c.txt(g[i + 0x18:i + 0x20]).upper(), b[0x270]))
    return out


def os_cinco(s):
    """{nome: dados} dos convidados e familiares, os do jogo e os da nossa vaga"""
    return {n.upper(): x for n, x in s["fora"].items() if n.upper() in dois.DOIS or (x["ea"] == FAMILIAR and "fam" in n.lower()) or n.lower() in BICHOS}


def comparar(gente, lugares, quem, baus=(), mochila=False, convidados=True, familiares=True, deixados=False, desarmados=False):
    """o que mudou com os cinco; gente e quem = {parada: ...}, lugares = {parada: área esperada}"""
    ruim, a = [], os_cinco(gente["antes"])
    nela = {n for n, x in a.items() if x["area"] == lugares["antes"] and x["ea"] == FAMILIAR}
    esperados, bichos = set(dois.DOIS) if convidados and not deixados else set(), (3 - mochila) * familiares
    if falta := esperados - nela:
        return [f"SEM PROVA: antes da viagem {sorted(falta)} não estava com a equipe"]
    if deixados and nela & set(dois.DOIS):
        return [f"SEM PROVA: {sorted(nela & set(dois.DOIS))} deveria ter ficado em outra área"]
    if len(nela - set(dois.DOIS)) != bichos:
        return [f"SEM PROVA: esperava {bichos} familiares soltos antes da viagem, vieram {sorted(nela - set(dois.DOIS))}"]
    for parada in ("chegada", "volta"):
        d = os_cinco(gente[parada])
        for n in sorted(nela):
            x = d.get(n)
            if not x or x["area"] != lugares[parada] or x["ea"] != FAMILIAR:
                ruim.append(f"{parada}: {n} não está com a equipe: {x and (x['area'], x['ea'])}")
                continue
            if x["vida"] != a[n]["vida"]:
                ruim.append(f"{parada}: {n} tinha {a[n]['vida']} de vida máxima e tem {x['vida']}")
            if sorted(x["itens"]) != (sorted(i for i in a[n]["itens"] if i in PRESOS) if desarmados and n in dois.DOIS else sorted(a[n]["itens"])):
                ruim.append(f"{parada}: {n} itens {sorted(a[n]['itens'])} -> {sorted(x['itens'])}")
        if quem[parada] != quem["antes"]:
            ruim.append(f"{parada}: o que os donos guardam mudou: {quem['antes']} -> {quem[parada]}")
        for q, x in gente["antes"]["equipe"].items():
            y = gente[parada]["equipe"].get(q)
            if y and (y["vida"], y["con"]) != (x["vida"], x["con"]):
                ruim.append(f"{parada}: {q} vida e Constituição {(x['vida'], x['con'])} -> {(y['vida'], y['con'])}")
    if mochila:
        for parada in ("antes", "chegada", "volta"):
            com = [q for q, x in gente[parada]["equipe"].items() if any(i.startswith("UVF") for i in x["itens"])]
            if parada == "antes" and com != ["UVT0"]:
                return [f"SEM PROVA: o familiar não entrou na mochila do dono: {com}"]
            if com != ["UVT0"]:
                ruim.append(f"{parada}: o familiar guardado não está na mochila do dono; em baú: {baus[parada]}")
    return ruim


def recrutou(dentro):
    """P177: fora do Vale, o recrutável dispensado volta pela conversa dele. dentro = [o Kivan está na equipe?] de cada save feito no lugar de partida, na ordem do relógio do jogo"""
    if False not in dentro:
        return ["SEM PROVA: nenhum save com o Kivan fora da equipe"]
    return [] if True in dentro[dentro.index(False):] else ["o Kivan dispensado depois da volta não entra mais pela conversa"]


def linha_do_kivan(destino, area):
    """lê todos os saves rápidos da última parada: a foto se atrasa em relação ao jogo e as paradas copiam os mesmos arquivos (nd1, 26/12)"""
    pasta = next((x for x in (destino / "partida" / n for n in ("recrutado", "saiu")) if x.is_dir()), None)
    ps = sorted(pasta.glob("000000001-*"), key=lambda s: struct.unpack_from("<I", v.gam_de(s).read_bytes(), 8)[0]) if pasta else []
    return ["KIVAN" in {n.upper() for n in p.ler(s)["equipe"]} for s in ps if vi.pas.ler(s)["area"] == area]


def no_bau(gente, baus, de):
    """P23: o que os convidados levavam tem de estar no baú da equipe, na chegada e na volta; quem não é convidado fica com o dele"""
    ruim, levavam = [], Counter(i for n in dois.DOIS for i in os_cinco(gente["antes"])[n]["itens"] if i not in PRESOS)
    if not levavam:
        return ["SEM PROVA: os convidados já estavam sem nada antes da viagem"]
    parado = {k: next((x["itens"] for n, x in s["fora"].items() if n.upper() == PARADO and x["area"] == de), None) for k, s in gente.items()}
    if not parado["antes"]:
        return [f"SEM PROVA: {PARADO} não estava na área com itens"]
    for parada in ("chegada", "volta"):
        bau = Counter(i for (area, nome), its in baus[parada].items() if area == f"{de}.ARE" and nome.upper() == BAU for i in its)
        if falta := levavam - bau:
            ruim.append(f"{parada}: dos {levavam.total()} itens dos convidados faltam no baú {dict(falta)}")
        if parado[parada] is not None and sorted(parado[parada]) != sorted(parado["antes"]):
            ruim.append(f"{parada}: {PARADO} não é convidado e mudou de itens: {parado['antes']} -> {parado[parada]}")
    return ruim


def cobradas(copia, falas):
    """as respostas que a prova da EET espera e que AINDA existem na conversa do mago desta copia: em 26/12 o texto mudou (P286) e duas voltas certas reprovaram por frase que nao existe mais"""
    d = Leitor(copia).ler("fciwdelm", "dlg") or b""
    nt, ot = struct.unpack_from("<II", d, 0x10)
    tlk = next(x for x in (copia / "lang").iterdir() if x.name.lower() == "pt_br") / "dialog.tlk"
    with open(tlk, "rb") as f:
        cab = f.read(18)
        base, tem = struct.unpack_from("<I", cab, 14)[0], []
        for i in range(nt):
            ref, = struct.unpack_from("<I", d, ot + 32 * i + 4)
            if struct.unpack_from("<I", d, ot + 32 * i)[0] & 1:
                f.seek(18 + 26 * ref + 18)
                o, n = struct.unpack("<II", f.read(8))
                f.seek(base + o)
                tem.append(f.read(n).decode("utf-8", "replace"))
    return [x for x in falas if any(x in y for y in tem)]


# o "sim" ao mago na conversa do mod do Luth (univo_vidente), que troca todas as respostas da EET
ACEITA = ("Se já aconteceu, então eu já fui", "Conte comigo", "Está bem, conte comigo")


def aceitou(log, frases):
    """a resposta de aceite que o robo clicou; so a linha do clique vale, a mesma frase dita por outro nao"""
    ditas = [x for x in log.splitlines() if "UVREF responde" in x]
    return next((f for f in frases if any(f in x for x in ditas)), None)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=BASE)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--segunda", action="store_true")
    ap.add_argument("--mochila", action="store_true")
    ap.add_argument("--sem-convidados", action="store_true")
    ap.add_argument("--sem-familiares", action="store_true")
    ap.add_argument("--deixados", action="store_true")
    ap.add_argument("--escape", choices=("ida", "volta"), default="")
    ap.add_argument("--tranca", action="store_true")
    ap.add_argument("--consertado", action="store_true")
    ap.add_argument("--desarmados", action="store_true")
    ap.add_argument("--sem-divida", action="store_true")
    ap.add_argument("--espera", type=int, default=0)
    ap.add_argument("--recruta", choices=("volta", "antes", "pausa"), default="")
    ap.add_argument("--conserto", type=Path, default=Path(__file__).with_name("convidados_desarmados.tph"), help="outro .tph no lugar do convidados_desarmados.tph, com --desarmados")
    ap.add_argument("--sozinha", action="store_true", help="com --recruta volta: so registra se a despedida abriu sozinha, sem falar com o dispensado")
    ap.add_argument("--passagem", action="store_true", help="com o passagem_so_com_a_equipe.tph")
    ap.add_argument("--cenas", action="store_true", help="com o cenas_sem_brecha.tph")
    ap.add_argument("--limpa", action="store_true", help="comeca a cena da volta como o jogo: ClearAllActions antes. Sem isso, com familiares e sem convidados, a volta parou na taverna (c2 e c2b, 27/12)")
    ap.add_argument("--rico", action="store_true", help="a equipe e um convidado levam coisas dos Vales com carga e bolsas cheias; conferir com conferir_universo.py")
    ap.add_argument("--morto", action="store_true", help="o protagonista morre no Vale, logo antes da cena da volta (29/12)")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.equipe = a.equipe or equipe()
    rota, com = vi.ROTAS[a.segunda], {"convidados": not a.sem_convidados, "familiares": not a.sem_familiares}
    if a.deixados:
        com = {**com, "deixados": True}
    if a.desarmados:
        com["desarmados"] = True
    log = a.copia / "WeiDU.log"
    ja_vem = log.is_file() and "#1780 " in log.read_text(errors="replace")  # nesta copia os convidados ja chegam desarmados: --desarmados so confere, sem instalar por cima (28/12)
    if not a.so_comparar:
        troca = {f"{n}.bcs": b for n, (b, _t) in rc.consertar(a.copia, Path(__file__).with_name("volta_do_vale.tph"), ("bg1001", "ar0406")).items()} if a.consertado else {}
        if a.desarmados and not ja_vem:
            troca |= {n if "." in n else f"{n}.bcs": b for n, (b, _t) in rc.consertar(a.copia, a.conserto, ("idshcut1", "iwshcut1"), outros=("fciwdelm.dlg",), juntos=("pdialog.2da",)).items()}
        if a.passagem:
            troca |= {f"{n}.bcs": b for n, (b, _t) in rc.consertar(a.copia, Path(__file__).with_name("passagem_so_com_a_equipe.tph"), ("id0000", "iw0000")).items()}
        if a.cenas:
            troca |= {f"{n}.bcs": b for n, (b, _t) in rc.consertar(a.copia, Path(__file__).with_name("cenas_sem_brecha.tph"), ("idshcut1", "iwshcut1", "idto1006", "iwto1000", "idtoeet", "iwtoeet", "iw1000")).items() if b}
        if a.sem_divida:
            troca["ehhrotht.bcs"] = rc.consertar(a.copia, Path(__file__).with_name("chegada_sem_divida.tph"), ("ehhrotht",))["ehhrotht"][0]
        ha = {x.name.lower(): x for x in (a.copia / "override").iterdir()}
        onde = {n: ha.get(n, a.copia / "override" / n) for n in troca}  # o que mora no pacote do jogo nao tem arquivo ainda
        velhos = {n: x.read_bytes() if x.exists() else None for n, x in onde.items()}
        try:
            for n, b in troca.items():
                onde[n].write_bytes(b)
            if a.rico:
                import shutil
                pasta = Path.home() / ".cache" / f"uv-base-rica-{a.copia.name}"
                shutil.rmtree(pasta, ignore_errors=True)
                a.base = base_rica(a.base, pasta, a.copia)
            texto = lua(rota, a.mochila, a.tranca, recruta=a.recruta, espera=a.espera, **({"rico": True} if a.rico else {}), **com)
            if a.sozinha:
                texto = texto.replace("sozinha em 5 s') " + FALA_COM_KIVAN, "sozinha em 5 s')")
            if a.limpa:
                cena = r.eval_("StartCutSceneMode()") + " " + r.eval_(f'StartCutScene("{rota["cena"]}")')
                assert texto.count(cena) == 1, "a cena da volta mudou de forma na prova da EET"
                texto = texto.replace(cena, r.eval_("ClearAllActions()") + " " + cena)
            if a.morto:
                assert texto.count("uvLog('sossega')") == 1
                texto = texto.replace("uvLog('sossega')", "uvLog('sossega') " + r.eval_("ActionOverride(Player1,Kill(Myself))"))
            p.jogar(a, texto, passos(rota, a.mochila, a.escape, a.recruta), 4)
        finally:
            for n, b in velhos.items():
                if b is None:
                    onde[n].unlink(missing_ok=True)
                else:
                    onde[n].write_bytes(b)
    registro = a.destino / "partida" / "jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: não há jogo.log em {registro.parent}")
        return 2
    log = registro.read_text(encoding="utf-8", errors="replace")
    if a.recruta == "antes":
        ruim = recrutou(linha_do_kivan(a.destino, rota["de"]))
        print(*ruim or ["o Kivan saiu e voltou pela conversa"], sep="\n")
        return 0 if not ruim else 2 if ruim[0].startswith("SEM PROVA") else 1
    sem = sumiu_depois(log, rota["tempo"])
    print("interface na volta:", pulsos(log, rota["tempo"]), f"| SUMIU depois: {sem} s de jogo sem ela até o fim" if sem else "| à vista até o fim")
    lidas, gente, quem, baus = {}, {}, {}, {}
    for nome in vi.PARADAS:
        s = v.ultimo(a.destino / "partida" / nome)
        if not s:
            print(f"SEM PROVA: a partida não chegou a {nome}")
            return 2
        x = lidas[nome] = vi.pas.ler(s)
        gente[nome], quem[nome] = p.ler(s), donos(s)
        dobro = [x for x in globais(s) if x[0].upper() in dois.DOIS]
        print(f"   Minsc e Dynaheir no save de {nome}: {dobro}") if len(dobro) != len(dois.DOIS) else None
        baus[nome] = [f"{k} {i}" for k, its in x["baus"].items() for i in its if i.startswith("UVF")]
        print(f"{nome}: {x['area']}, {len(x['fichas'])} na equipe, {sum(x['itens'].values())} itens com ela |", {n: (y["area"], y["ea"], y["vida"], len(y["itens"])) for n, y in os_cinco(gente[nome]).items()})
    if gente["antes"]["globais"].get("fc_global_iwd_variable", 0) >= rota["tempo"] * 6 - 2 - 2 * (rota["tempo"] == 2):
        print("SEM PROVA: a viagem começou antes de a prova salvar")
        return 2
    if ja_vem:
        com["desarmados"] = True
    valem = cobradas(a.copia, rota["falas"])
    if rota["falas"] and not valem:
        novas = cobradas(a.copia, ACEITA)
        if not novas:
            print("SEM PROVA: nenhuma das respostas esperadas existe mais na conversa do mago desta copia")
            return 2
        if not (disse := aceitou(log, novas)):
            print("SEM PROVA: a conversa e a do mod do Luth e o robo nao clicou em nenhum aceite")
            return 2
        print(f"conversa do mod do Luth; aceitou com: {disse}")
    ruim = vi.comparar(lidas, log, {**rota, "falas": valem}) + comparar(gente, dict(zip(vi.PARADAS, (rota["de"], rota["chega"], rota["de"]))), quem, baus, a.mochila, **com)
    if sem:
        ruim.append(f"a interface sumiu depois da volta e não voltou em {sem} s de jogo")
    if a.desarmados:
        ruim += no_bau(gente, {k: x["baus"] for k, x in lidas.items()}, rota["de"])
    if a.recruta == "volta":
        ruim += recrutou(linha_do_kivan(a.destino, rota["de"]))
    ruim += ["Lua: " + x for x in re.findall(r"UVREF ERRO (.*)", log)]
    if a.rico:  # cargas, bolsas, diario e feitos: o que a conta por nome nao ve
        import conferir_universo
        if (s := conferir_universo.main([str(a.destino)])):
            ruim.append("SEM PROVA: conferir_universo" if s == 2 else "algo mudou na viagem (linhas acima, conferir_universo)")
    print(*ruim or ["todos os que saíram com a equipe foram e voltaram, com a vida e os itens"], sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
