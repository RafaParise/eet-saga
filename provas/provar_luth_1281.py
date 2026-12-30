#!/usr/bin/env python3
"""provar_luth_1281.py - numa COPIA: a equipe vence, fala com Luth na taverna, deixa itens e ouro com ele, diz "ainda nao", fala de novo e volta a saga? (P282, P284, P287; pc-linux, 27/12/2026)

A ida e a de verdade (provar_ida_ao_vale.py: criados, convidados, familiares). No lugar da cena que a prova da EET dispara, quem pede a volta e a conversa do univo_vidente (fatia 3).
O heroi ganha no Vale 40 flechas, uma varinha com 3 cargas, 5 pocoes e um amuleto; tudo vai ao bau, e o ouro tambem.
Dois casos a mais (P293; sexta rodada, 28/12/2026):
  --andar  depois da vitoria e antes de pedir a volta, a equipe passa por tres areas (AREAS; uma gravacao em cada), fecha uma missao que ficou aberta,
           pela variavel dela (MISSAO, ou --missao VAR:ABERTA:FECHADA), e volta a taverna; depois segue o caso de sempre. O save da volta tem de ter a missao fechada
  --nada   ninguem abre o bau: "Nao temos nada para deixar. Viemos nos despedir.", "ainda nao", e depois a volta. Nada no bau, ouro nenhum com ele, e a mochila
           volta sem o que e daquele ano (os itens e o ouro ganhos no Vale); o livro volta
Os dois podem ir juntos. Os nomes das areas e da missao e de onde sairam: DUVIDAS-P293.md.
NAO RODEI a partida (precisa do jogo, do eet-vaga.sh e da tela): so o julgar() e o Lua/passos gerados, pelo test_provar_luth_1281.py, numa copia do pacote de 28/12.
Uso: ~/.cache/eet-vaga.sh python3 provar_luth_1281.py COPIA DESTINO [--so-comparar] [--sem-convidados] [--sem-familiares] [--andar [--missao VAR:ABERTA:FECHADA]] [--nada]      ~5 min (+1 com --andar)
Saida 0 = bau e ouro com ele no save da volta (com --nada: nada com ele e nada do Vale na mochila), "ainda nao" nao viajou, e a equipe voltou inteira; 1 = nao; 2 = sem prova
"""
import argparse
import re
import sys
import tempfile
from pathlib import Path

import provar_bau_luth as b
import provar_ida_ao_vale as t

sys.path.insert(0, str(Path(__file__).with_name("univo_vidente")))
from instalar import na_copia  # noqa: E402

E, ROTA = t.r.eval_, t.vi.ROTAS[False]
DADOS = [(n, q) for n, q in b.DADOS if not n.startswith("BAG")] + [("AMUL14", 0)]
OURO, PREMIO = 777, 10000
NA_MAO, BOLSA = "SW1H05", "BAG02"  # ganhos depois de fechar o bau: a espada o conduto toma, a bolsa Luth guarda (fatia 2)
# --venda (guardado.tph): dois itens do Norte que a EET poria a venda (1970, itens_do_norte.tph): o 1o vai para o bau, o 2o chega depois de o bau fechar e o conduto o toma
GUARDADO, TOMADO = ("AMAUNAT", "UVJ001"), ("AMULBAR", "UVJ002")
FALA = E('ActionOverride("uvluth1",StartDialogNoSet(Player1))')
# cada etapa: o que responder. A resposta mais especifica fica por ultimo no menu e ganha (uvFala olha de baixo para cima)
DEIXA = "'Para casa', 'Longe', 'Temos coisas', 'Para quem vier', 'Vai demorar'"
PEDE_OURO = "'Guarde também o ouro'"
FICA = "'só isso. Obrigado', 'Ainda não. Há o que fazer'"
VAI = "'só isso. Obrigado', 'Esperar a última noite'"
NADA = "'Para casa', 'Longe', 'Não temos nada'"  # @225, "Nao temos nada para deixar. Viemos nos despedir." (so depois de "Para casa": uvluth1.d:3)
# P293 --andar: tres areas do Icewind Dale 1 por onde se anda depois da vitoria (provas/provar_easthaven_pelo_mapa.py:23 e VOLTA-PELO-LUTH.md:21)
AREAS = ("ID2109", "ID2100", "ID1000")
# a missao que ficou: (variavel, aberta, fechada). A do Guello: 3 = resgatado, 6 = concluida (provas/provar_guello.py:3-5). Se ela fica aberta ate a vitoria: conferir no PC
MISSAO = ("BEORN_QUEST", 3, 6)
VOLTA_A_TAVERNA = E('SetGlobal("CDOpeningCut","ID1006",1)')  # sem a cena de abertura da taverna, como em provar_vitoria_hjollder.py e provas/provar_volta_curta.py


NO_BAU = ("uvPoe()", "OnSellItemButtonClick", "uvLog('fecha.')")  # com o bau aberto a tela nao e a do mundo, e o relogio das outras fases para (luth/v6, 27/12)


# a tela fechada derruba o jogo neste botao (EET 0232, 27/12): so aperta com o bau aberto
DEPOSITA = "if e:GetActiveEngine() == storeScreen then uvLog('deposita') storeScreen:OnSellItemButtonClick() else uvLog('ERRO o bau fechou antes do deposito') end"
# quem abre o bau e o roteiro do Luth, depois de anotar o que a equipe tem (guardado.tph), e nao mais a conversa: esperar 12 s fixos chegava antes dele (28/12). Diz quantos ms o jogador espera
POE = ("uvK = (uvK or 0) + 1 local t = Infinity_GetClockTicks() if not uvPediu and Infinity_GetScriptVarInt('UVGUARDA1') > 0 then uvPediu = t end "
       "if e:GetActiveEngine() ~= storeScreen and uvK < 90 then uvN = uvN - 1 uvQ = t + 500 return end uvLog('ESPEROU O BAU ' .. (t - (uvPediu or t))) uvPoe()")
# fechado o bau, a tela da mochila abre por cima e o Luth so fala quando ela se fecha: 14 s fixos trocavam a resposta antes de ele perguntar do ouro (29/12). UVLUTHO 2 = ele acabou de contar; sem ouro na mao a opcao do ouro some, e vale 'so isso'
OURO_CONTADO = "uvW = (uvW or 0) + 1 if Infinity_GetScriptVarInt('UVLUTHO') ~= 2 and uvW < 40 then uvN = uvN - 1 uvQ = Infinity_GetClockTicks() + 1000 return end "
VIGIA = "t - uvForaDoMundo > 10000"  # o vigia das telas esquecidas (provar_ida_ao_vale.PULSO) fechava o bau antes do deposito (luth/v7, 27/12)
FIM = "Infinity_GetScriptVarInt('FC_GLOBAL_IWD_VARIABLE') ~= %d"


# a criatura da EET que conta o que veio (uvnorte) leva alguns segundos, um item por vez; o save saia antes de ela fechar (UVNORTE1 5, 29/12). Com fim: se em 60 s nao fechar, grava assim mesmo e o julgamento diz
CONTA_FECHADA = " or (Infinity_GetScriptVarInt('UVNORTE1') ~= 1 and (uvE or 0) < 60)"


def sem_vigia(texto, n, venda=False):
    """o vigia deixa o bau em paz, e o save da volta espera o velho acabar de devolver (UVLUTHR volta a 0); no --venda, tambem a EET fechar a conta"""
    assert VIGIA in texto and FIM % (6 * n) in texto, "a prova da ida mudou: acertar esta"
    devolveu = FIM % (6 * n) + " or Infinity_GetScriptVarInt('UVLUTHR') ~= 0"
    texto = texto.replace(VIGIA, VIGIA + " and e:GetActiveEngine() ~= storeScreen").replace(FIM % (6 * n), devolveu)
    return texto.replace(f"if {devolveu} then ", f"if not ({devolveu}) then uvE = (uvE or 0) + 1 end if {devolveu}{CONTA_FECHADA} then ") if venda else texto


def andanca(areas, missao, casa, antes="", limpa=()):
    """[(ms, Lua)] do --andar (limpa = passos logo depois de cada chegada): uma gravacao em cada area (area1 a area3), a missao fechada pela variavel e a volta a casa, com outra gravacao (andou)"""
    out = []
    for i, a in enumerate(areas, 1):
        # na casa do Hjollder ele puxa conversa, e a 1a resposta leva de volta a taverna de Luth (28/12): recusa
        out += [(3000, f"uvAcha = {{'Para lugar nenhum'}} game:SelectAll() uvC:MoveToArea('{a}')"), *limpa, (9000, f"uvLog('area{i}.') " + E("SaveGame(1)"))]
    var, _aberta, fechada = missao
    return out + [(4000, E(f'SetGlobal("{var}","GLOBAL",{fechada})') + f" uvLog('fechou {var}') {antes} game:SelectAll() uvC:MoveToArea('{casa}')".replace("  ", " ")),
                  (9000, "uvLog('andou.') " + E("SaveGame(1)"))]


def passos_andar(areas):
    return "".join(f"log:UVREF.area{i}[.] espera:4 foto:area{i} saves:area{i},0 " for i in range(1, len(areas) + 1)) + "log:UVREF.andou[.] espera:4 foto:andou saves:andou,0 "


def paradas(base, andar, depois="chegada", n=len(AREAS)):
    """as gravacoes que a partida tem de deixar, na ordem; as do --andar entram logo depois de `depois`"""
    if not andar:
        return tuple(base)
    i = base.index(depois) + 1
    return (*base[:i], *(f"area{k}" for k in range(1, n + 1)), "andou", *base[i:])


def ganhos(venda=False):
    """[(ms, Lua)] do que o grupo ganha com o bau ja fechado, UMA ordem por fase: as quatro juntas, so a 1a chegou (leva 10c, 29/12)"""
    ordens = [f'GiveItemCreate("{NA_MAO}",Player2,1,0,0)', f'GiveItemCreate("{BOLSA}",Player2,1,0,0)', "GiveGoldForce(55)"] + ([f'GiveItemCreate("{TOMADO[0]}",Player2,0,0,0)'] if venda else [])
    return [(600 if i else 12000, ("" if i else "uvLog('ficou') ") + E(o)) for i, o in enumerate(ordens)]


def etapas(andar=None, nada=False, venda=False):
    """[(ms, Lua)] no lugar da cena da volta. andar = a missao (variavel, aberta, fechada) do --andar, ou None"""
    salva = lambda n: (4000, f"uvLog('{n}.') " + E("SaveGame(1)"))  # noqa: E731
    da = " ".join(E(f'GiveItemCreate("{n}",Player1,{q},0,0)') for n, q in DADOS) + " " + E(f"GiveGoldForce({OURO})") + (" " + E(f'GiveItemCreate("{GUARDADO[0]}",Player1,0,0,0)') if venda else "")
    # quem venceu o Vale ja passou por Kuldahar: com IWD_CHAPTER 0 a ID2100 abre a tela do capitulo e a prova para nela (28/12)
    abre = " " + E(f'SetGlobal("{andar[0]}","GLOBAL",{andar[1]})') + " " + E('SetGlobal("IWD_CHAPTER","GLOBAL",6)') if andar else ""
    vence = (6000, " ".join(E(f'SetGlobal("{g}","GLOBAL",1)') for g in ROTA["fim"]) + " " + E('SetGlobal("UVTEMPO","GLOBAL",1)') + " " + da + abre)
    luth = (4000, "uvLog('luth ' .. tostring(Infinity_GetScriptVarInt('UVLUTH1')))")
    anda = andanca(AREAS, andar, "ID1006", VOLTA_A_TAVERNA) if andar else []
    if nada:  # ninguem abre o bau: despede-se, fica, e depois pede a volta
        return [vence, *anda, luth, (2000, f"uvAcha = {{{NADA}, 'Ainda não. Há o que fazer'}} " + FALA), (14000, "uvLog('ficou')"), salva("ficou"),
                (4000, f"uvAcha = {{'Não temos nada', 'Esperar a última noite', 'lá antes de partir'}} uvLog('pede') " + FALA)]
    return [vence, *anda, luth,
            (2000, f"uvAcha = {{{DEIXA}}} " + FALA), (1000, POE), (3000, DEPOSITA), (3000, f"uvAcha = {{{PEDE_OURO}, {FICA}}} uvLog('fecha.')"),
            (3000, OURO_CONTADO + f"uvAcha = {{{FICA}}} uvLog('ouro ' .. tostring(Infinity_GetScriptVarInt('UVOURO1')))"), (2000, FALA), *ganhos(venda), salva("ficou"),
            (4000, f"uvAcha = {{{VAI}, 'lá antes de partir'}} uvLog('pede') " + FALA)]


def fases(andar=None, nada=False, venda=False, **quem):
    f = t.fases(ROTA, **quem)
    i = next(k for k, (_, x) in enumerate(f) if f'StartCutScene("{ROTA["cena"]}")' in x)
    return f[:i] + [(8000, "uvLog('comeca')"), *etapas(andar, nada, venda)] + f[i + 1:]


def lua(andar=None, nada=False, venda=False, **quem):
    base = t.lua(ROTA, **quem)
    return sem_vigia(base[:base.index("uvP = {")] + b.LUA + "uvP = {\n" + "".join(f"  {{{ms}, function() {'' if any(z in x for z in NO_BAU) else t.p.PRONTO}{x} end}},\n" for ms, x in fases(andar, nada, venda, **quem)) + "}\n", 1, venda)


def passos(andar=False, nada=False, venda=False):
    ida = " ".join(t.passos(ROTA)).split("foto:chegada saves:chegada,0")[0] + "foto:chegada saves:chegada,0 log:UVREF.comeca " + (passos_andar(AREAS) if andar else "")
    if nada:
        return (ida + "log:UVREF.luth espera:2 foto:luth log:UVREF.ficou[.] espera:4 foto:ficou saves:ficou,0 log:UVREF.pede espera:40 foto:voltando espera:20 foto:voltou "
                + f"clique:{b.co.PRONTO} log:UVREF.fim espera:3 foto:volta saves:volta,0").split()
    return (ida + "log:UVREF.luth espera:2 foto:luth log:UVREF.deposita espera:1 foto:bau "
            f"log:UVREF.fecha[.] clique:{b.co.PRONTO} log:UVREF.ouro espera:2 foto:ouro log:UVREF.ficou[.] espera:4 foto:ficou saves:ficou,0 log:UVREF.pede espera:40 foto:voltando espera:20 foto:voltou " + f"clique:{b.co.PRONTO} "
            + "log:UVREF.fim " * (4 if venda else 1) + "espera:3 foto:volta saves:volta,0").split()


def ler(save):
    s = b.pas.ler_sav(b.pas.arquivo(save, "baldur.sav").read_bytes())
    x, g = b.pas.ler(save), t.p.ler(save)
    return {"area": x["area"].upper(), "equipe": len(x["fichas"]), "ouro": x["ouro"], "globais": {k.lower(): v for k, v in g["globais"].items()}, "cinco": {k: y["area"].upper() for k, y in t.os_cinco(g).items()},
            "itens": {i.upper() for i in x["itens"]}, "bau": b.da_loja(s["UVBAU1.STO"]) if "UVBAU1.STO" in s else {}}


def andou(x, areas, casa, missao):
    """o que o --andar cobra: cada gravacao na area dela, ninguem para tras, a missao aberta antes e fechada depois, ate a volta"""
    ruim = []
    for n, area in (*((f"area{i}", a) for i, a in enumerate(areas, 1)), ("andou", casa)):
        if x[n]["area"] != area:
            ruim.append(f"{n}: a equipe esta em {x[n]['area']}, esperava {area}")
        if fora := {k: a for k, a in x[n]["cinco"].items() if a != x[n]["area"]}:
            ruim.append(f"{n}: ficaram para tras {fora}")
        if x[n]["equipe"] != x["chegada"]["equipe"] or len(x[n]["cinco"]) != len(x["chegada"]["cinco"]):
            ruim.append(f"{n}: {x[n]['equipe']} na equipe e {len(x[n]['cinco'])} convidados e familiares")
    var, aberta, fechada = missao
    if x["area1"]["globais"].get(var.lower(), 0) != aberta:
        ruim.append(f"a missao {var} nao estava aberta ({aberta}) depois da vitoria: {x['area1']['globais'].get(var.lower(), 0)}; a prova nao mede nada")
    for n in ("andou", "volta"):
        if x[n]["globais"].get(var.lower(), 0) != fechada:
            ruim.append(f"{n}: a missao {var} esta em {x[n]['globais'].get(var.lower(), 0)}, esperava {fechada} (fechada)")
    return ruim


def so_quem_foi(x):
    """(x so com quem estava com a equipe antes da ida, queixas): quem nao foi convidado fica no save, na casa dele, e tem de continuar la (28/12: o caso --sem-convidados o contava como deixado para tras)"""
    casa = {k: a for k, a in x["antes"]["cinco"].items() if a != x["antes"]["area"]}
    ruim = [f"{n}: {k} nao foi convidado e saiu de {a} para {z['cinco'].get(k, 'lugar nenhum')}" for n, z in x.items() for k, a in casa.items() if z["cinco"].get(k) != a]
    return {n: z | {"cinco": {k: a for k, a in z["cinco"].items() if k not in casa}} for n, z in x.items()}, ruim


def julgar(x, log, cinco=5, andar=None, nada=False):
    """andar = a missao (variavel, aberta, fechada) do --andar, ou None; nada = o caso --nada"""
    if falta := [n for n in paradas(("antes", "chegada", "ficou", "volta"), andar) if n not in x]:
        return [f"SEM PROVA: a partida nao chegou a {falta[0]}"]
    x, ruim = so_quem_foi(x)
    ruim += [f"o Lua errou: {z}" for z in re.findall(r"UVREF ERRO (.*)", log)[:2]]
    if andar:
        ruim += andou(x, AREAS, "ID1006", andar)
    if nada:
        return ruim + sem_nada(x, cinco)
    for n, area in (("chegada", "ID1006"), ("ficou", "ID1006"), ("volta", ROTA["de"])):
        if x[n]["area"] != area:
            ruim.append(f"{n}: a equipe esta em {x[n]['area']}, esperava {area}")
        if fora := {k: a for k, a in x[n]["cinco"].items() if a != area}:
            ruim.append(f"{n}: ficaram para tras {fora}")
        if x[n]["equipe"] != x["chegada"]["equipe"] or len(x[n]["cinco"]) != cinco:
            ruim.append(f"{n}: {x[n]['equipe']} na equipe e {len(x[n]['cinco'])} convidados e familiares")
    for n in ("ficou", "volta"):
        ruim += [f"{n}: nao esta no bau: {i}" for i, _q in DADOS if i not in {z[0] for z in x[n]["bau"]}]
    g = x["volta"]["globais"]
    guardou = x["ficou"]["globais"].get("uvouro1", 0)
    if guardou < OURO:
        ruim.append(f"o ouro com Luth e {guardou}, esperava {OURO} ou mais")
    if g.get("uvouro1", 0) or x["volta"]["ouro"] != x["antes"]["ouro"] + guardou + PREMIO:
        ruim.append(f"a equipe voltou com {x['volta']['ouro']} de ouro, esperava {x['antes']['ouro']} de antes, {guardou} guardados e {PREMIO} de recompensa; ainda com ele {g.get('uvouro1', 0)}")
    if x["ficou"]["ouro"] != 55:
        ruim.append(f"depois de contar o ouro sobrou com a equipe {x['ficou']['ouro'] - 55}")
    if falta := {NA_MAO, BOLSA} - x["ficou"]["itens"]:
        return [f"SEM PROVA: a equipe nao recebeu {sorted(falta)}"]
    if NA_MAO in x["volta"]["itens"]:
        ruim.append(f"o conduto nao tomou {NA_MAO}")
    if BOLSA not in x["volta"]["itens"] or g.get(f"uvb1{BOLSA.lower()}") != 0:
        ruim.append(f"o velho nao devolveu a bolsa; marca {g.get(f'uvb1{BOLSA.lower()}')}")
    if "UVLIVR6" not in x["volta"]["itens"]:
        ruim.append("o livro do Vale nao voltou com a equipe")
    if x["volta"]["bau"] != x["ficou"]["bau"]:
        ruim.append("o bau mudou durante a volta")
    return ruim


def a_venda(x):
    """o que o --venda cobra: o guardado conta como trazido (a copia fica em 99 e nao vai a loja), o tomado nao. A conta da EET ja fechou (UVNORTE1 1)"""
    f, v = x["ficou"], x["volta"]
    g = v["globais"]
    if GUARDADO[0] not in {z[0] for z in f["bau"]} or TOMADO[0] not in f["itens"]:
        return [f"SEM PROVA: {GUARDADO[0]} nao foi para o bau, ou a equipe nao recebeu {TOMADO[0]}"]
    if g.get("uvnorte1", 0) != 1:
        return [f"SEM PROVA: a EET ainda nao contou a volta (UVNORTE1 {g.get('uvnorte1', 0)})"]
    ruim = []
    if g.get(GUARDADO[1].lower(), 0) != 99:
        ruim.append(f"{GUARDADO[0]} esta guardado com Luth e a copia iria a venda ({GUARDADO[1]} {g.get(GUARDADO[1].lower(), 0)})")
    if g.get(TOMADO[1].lower(), 0) == 99 or TOMADO[0] in v["itens"]:
        ruim.append(f"{TOMADO[0]} ficou no Vale e a copia nao iria a venda ({TOMADO[1]} {g.get(TOMADO[1].lower(), 0)})")
    if g.get("uvguarda1", 0) != 8:
        ruim.append(f"a contagem da volta parou no passo {g.get('uvguarda1', 0)} de 8")
    return ruim


def sem_nada(x, cinco=5):
    """o que o --nada cobra: ninguem abriu o bau nem deixou ouro, "ainda nao" ficou, e a volta tirou da mochila o que era do Vale"""
    ruim = []
    for n, area in (("chegada", "ID1006"), ("ficou", "ID1006"), ("volta", ROTA["de"])):
        if x[n]["area"] != area:
            ruim.append(f"{n}: a equipe esta em {x[n]['area']}, esperava {area}")
        if fora := {k: a for k, a in x[n]["cinco"].items() if a != area}:
            ruim.append(f"{n}: ficaram para tras {fora}")
        if x[n]["equipe"] != x["chegada"]["equipe"] or len(x[n]["cinco"]) != cinco:
            ruim.append(f"{n}: {x[n]['equipe']} na equipe e {len(x[n]['cinco'])} convidados e familiares")
    f, v = x["ficou"], x["volta"]
    if falta := [i for i, _q in DADOS if i not in f["itens"]]:
        return [*ruim, f"SEM PROVA: a equipe nao recebeu {falta}"]
    for n in ("ficou", "volta"):
        if tem := sorted({z[0] for z in x[n]["bau"]} & {i for i, _q in DADOS}):  # so o que foi dado no Vale: as bolsas nao se julgam aqui (DUVIDAS-P293.md)
            ruim.append(f"{n}: nada foi deixado, e o bau tem {tem}")
    g = f["globais"]
    if g.get("uvluthb", 0) or g.get("uvouro1", 0):
        ruim.append(f"o bau foi aberto (UVLUTHB {g.get('uvluthb', 0)}) ou ficou ouro com ele (UVOURO1 {g.get('uvouro1', 0)})")
    if g.get("uvluthv", 0) != 1:
        ruim.append(f'a conversa nao passou por "Para casa" (UVLUTHV {g.get("uvluthv", 0)})')
    if g.get("uvluthf", 0):
        ruim.append('"ainda nao" pediu a volta')
    if ficou := [i for i, _q in DADOS if i in v["itens"]]:
        ruim.append(f"a mochila voltou com o que era do Vale: {ficou}")
    if "UVLIVR6" not in v["itens"]:
        ruim.append("o livro do Vale nao voltou com a equipe")
    if v["ouro"] != (certo := x["antes"]["ouro"] + PREMIO) or v["globais"].get("uvouro1", 0):
        ruim.append(f"a equipe voltou com {v['ouro']} de ouro, esperava {certo} (o de antes e a recompensa; o do Vale fica)")
    return ruim


def missao(texto):
    """'VAR:ABERTA:FECHADA' -> (VAR, ABERTA, FECHADA)"""
    var, aberta, fechada = texto.split(":")
    return var, int(aberta), int(fechada)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=t.BASE)
    ap.add_argument("--equipe", type=Path, default=t.equipe())
    ap.add_argument("--sem-convidados", action="store_true")
    ap.add_argument("--sem-familiares", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--andar", action="store_true", help="P293: tres areas e uma missao fechada antes de pedir a volta")
    ap.add_argument("--missao", type=missao, default=MISSAO, help="VAR:ABERTA:FECHADA (com --andar)")
    ap.add_argument("--nada", action="store_true", help='P293: "Nao temos nada para deixar"; o bau nao se abre')
    ap.add_argument("--venda", action="store_true", help="o que ficou com Luth nao vai a venda na saga (so com o guardado.tph instalado)")
    a = ap.parse_args(argv)
    andar = a.missao if a.andar else None
    if not a.so_comparar:
        with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as tmp, na_copia(a.copia, Path(tmp) / "jogo"):
            t.p.jogar(a, lua(andar, a.nada, a.venda, convidados=not a.sem_convidados, familiares=not a.sem_familiares), passos(a.andar, a.nada, a.venda), 4)
    registro = a.destino / "partida" / "jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: não há jogo.log em {registro.parent}")
        return 2
    log = registro.read_text(encoding="utf-8", errors="replace")
    x = {n: ler(s) for n in paradas(("antes", "chegada", "ficou", "volta"), andar) if (s := b.ultimo(a.destino / "partida" / n))}
    for n, z in x.items():
        print(f"{n}: {z['area']}, {z['equipe']} na equipe, {z['cinco']}, ouro {z['ouro']}, com Luth {z['globais'].get('uvouro1', 0)}, bau {sorted(z['bau'])}"
              + (f", missao {a.missao[0]} {z['globais'].get(a.missao[0].lower(), 0)}" if andar else ""))
    ruim = julgar(x, log, 2 * (not a.sem_convidados) + 3 * (not a.sem_familiares), andar, a.nada)
    if a.venda and not any(z.startswith("SEM PROVA") for z in ruim):
        ruim += a_venda(x)
    print(*ruim or [("despediu-se sem deixar nada, ficou quando quis e voltou sem o que era do Vale" if a.nada else "guardou itens e ouro com Luth, ficou quando quis e voltou pela conversa")
                    + (f"; andou por {', '.join(AREAS)} e fechou {a.missao[0]}" if andar else "")], sep="\n")
    return 2 if any(z.startswith("SEM PROVA") for z in ruim) else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
