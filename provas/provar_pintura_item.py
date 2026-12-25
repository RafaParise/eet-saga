#!/usr/bin/env python3
"""provar_pintura_item.py - P127, numa CÓPIA com o univo_item instalado: a tinta segue a peça, sozinha (o relógio é o do mod). Umas 2 min, uma partida por vez.

Passos: pinta o elmo único e a espada comum; troca a arma pela barra; dá o elmo e a espada à segunda pessoa (o elmo vai azul, a espada volta à cor original); volta o elmo à cor original.
O que se vê sai em DESTINO/folha.png (para olhar); o que o programa julga são as magias lidas no save.
Uso: python3 provar_pintura_item.py COPIA DESTINO --base SAVE       Saída 0 = save certo e todas as fotos; 1 = não; 2 = uso errado."""
import argparse
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos-locais/Enhanced Edition Trilogy (EET)/ferramentas"))
import prova_rapida as p  # noqa: E402
import provar_equipe as q  # noqa: E402
from provar_reforma import eval_  # noqa: E402
from provar_rupert import equipe  # noqa: E402

AZUL, VERDE, VERMELHO = 122, 149, 47
FOTOS = {"um": ("original", "pintado", "outra-arma", "arma-de-volta", "outra-pessoa", "despintado"),
         "mao": ("duas-maos", "arco", "quebrou", "solta-arco", "escolhida", "recarregou", "mochila", "mochila-mapa"),
         "vida": ("viva", "reviveu", "saiu-voltou", "outra-area", "dragonspear", "sombras"),
         "icone": ("fabrica", "cor", "mudou"),
         "janela": ("rupert", "peca", "marcada", "paga", "espada", "original", "outra", "saiu")}
INTEIRAS = {*FOTOS["janela"][:-1], *FOTOS["icone"]}  # a janela enche a tela: sem corte
SOZINHOS = ((1, "[1240.640]"), (2, "[1330.700]"))  # longe do grupo: as etiquetas de vida dos outros tampavam a pessoa


def faz(quem, x):
    return eval_(f"ActionOverride(Player{quem},{x})")


def pinta(vaga, item, cor):
    return f"for _, a in ipairs(uvItPinta(uvAparNaVaga({vaga}), '{item}', {{ [0] = {cor}, [1] = {cor}, [2] = {cor}, [4] = {cor}, [5] = {cor} }})) do C:Eval(a) end"


def ve(vaga):
    return f"Infinity_OnPortraitLClick({vaga}) Infinity_UpdateLuaStats() " + eval_(f"MoveViewObject(Player{vaga + 1},INSTANT)")


LONGE = [(300, faz(q_, f"JumpToPoint({onde})")) for q_, onde in SOZINHOS]
MEDE = """Infinity_UpdateLuaStats() local f = characters[id] local v = f and f.equipment and uvItVeste(f) or {}
  uvLog('%s: ' .. tostring(Infinity_GetSelectedCharacterName()) .. ' veste ' .. tostring(v[1]) .. ' ' .. tostring(v[2]) .. ' ' .. tostring(v[3]))"""


# a fase volta a si mesma até a Imoen entrar (até 60 vezes): antes disso a cena da captura está por vir e o jogo recusa gravar (25/12: a prova lia o save anterior e dizia que a equipe não viajou)
IMOEN = "uvEsp = (uvEsp or 0) + 1 if Infinity_GetNumCharacters() < 6 and uvEsp < 60 then uvN = uvN - 1 else uvLog('esperou a Imoen ' .. uvEsp .. ' vezes, equipe de ' .. Infinity_GetNumCharacters()) end"


def foto(n, folga=4500):
    """mede e avisa; o tempo de cada passo conta DEPOIS dele, por isso a folga fica no aviso: é nela que a foto sai"""
    return [(300, MEDE % n), (folga, f"uvLog('{n}')")]


def fases_mao():
    """a mão esquerda, o arco, a arma que some da mão, quem troca de arma sem estar selecionado, a carga de partida e o inventário"""
    out = [(1200, "uvLog('comeca')")] + LONGE + [(500, faz(1, f'GiveItemCreate("{r}",Myself,{n},0,0)')) for r, n in (("SW1H01", 1), ("AX1H01", 1), ("BOW05", 1), ("AROW01", 40))]
    out += [(900, faz(1, f'XEquipItem("{r}",Myself,{lugar},EQUIP)')) for r, lugar in (("SW1H01", "SLOT_WEAPON"), ("AX1H01", "SLOT_SHIELD"), ("BOW05", "SLOT_WEAPON1"), ("AROW01", "SLOT_AMMO"))]
    out += [(900, faz(1, "SelectWeaponAbility(SLOT_WEAPON,0)")), (1500, ve(0)), (200, pinta(0, "SW1H01", VERDE)), (1500, pinta(0, "AX1H01", AZUL)), (2500, pinta(0, "BOW05", VERMELHO))] + foto("duas-maos")
    out += [(2500, faz(1, "SelectWeaponAbility(SLOT_WEAPON1,0)"))] + foto("arco")
    out += [(2500, faz(1, "SelectWeaponAbility(SLOT_WEAPON,0)")), (2500, faz(1, 'DestroyItem("SW1H01")'))] + foto("quebrou")
    # daqui em diante a 1a pessoa troca de arma com a 2a selecionada, como num combate
    out += [(500, faz(1, 'GiveItemCreate("SW1H01",Myself,1,0,0)')), (900, faz(1, 'XEquipItem("SW1H01",Myself,SLOT_WEAPON,EQUIP)')), (2500, faz(1, "SelectWeaponAbility(SLOT_WEAPON,0)")), (2500, "Infinity_OnPortraitLClick(1)")]
    out += [(2500, faz(1, "SelectWeaponAbility(SLOT_WEAPON1,0)"))] + foto("solta-arco") + [(5000, eval_("SaveGame(1)")), (2500, "Infinity_OnPortraitLClick(0)")] + foto("escolhida")
    # a partida gravada tem a tinta atrasada, as mesmas peças e a mesma conta de pinturas
    out += [(12000, "loadScreen:LoadGame('000000001-(Abdel)-Gravação-Rápida-2')"), (2500, ve(0))] + foto("recarregou")
    # no inventário: a 2a pessoa veste o elmo pintado com a tela aberta, e quem fica selecionado na volta é a 1a
    out += [(200, pinta(0, "HELM07", AZUL)), (900, faz(2, 'GiveItemCreate("HELM07",Myself,1,0,0)')), (1500, "Infinity_ActivateInventory()"), (1000, "Infinity_OnPortraitLClick(1)"),
            (3000, faz(2, 'XEquipItem("HELM07",Myself,SLOT_HELMET,EQUIP)'))] + foto("mochila", 3000) + [(1000, "Infinity_OnPortraitLClick(0)"), (2500, "Infinity_ActivateInventory()")] + foto("mochila-mapa", 3000)
    return out + [(500, "uvLog('fim')")]


def nomes_distintos(base, destino):
    """o save de base com um nome por pessoa: o mod acha a vaga pelo nome, e no save as cinco criadas se chamam igual"""
    shutil.rmtree(destino, ignore_errors=True)
    shutil.copytree(base, destino)
    arq = next(x for x in destino.rglob("*") if x.name.lower() == "baldur.gam")
    g = bytearray(arq.read_bytes())
    o, n = struct.unpack_from("<II", g, 0x20)
    for i in range(1, n):
        g[o + 352 * i + 0xC0:o + 352 * i + 0xE0] = f"Pessoa {'ABCDEF'[i]}".encode().ljust(32, b"\0")
    arq.write_bytes(g)
    return destino


def fases_vida():
    """a última pessoa com o elmo e a espada pintados: morre e volta, sai e entra da equipe, troca de área e de campanha; um save depois de cada coisa"""
    def ela(x):  # pelo nome interno: a vaga dela muda na captura
        return eval_(f'ActionOverride("UVT4",{x})')

    def veste():
        out = [(700, ela(f'GiveItemCreate("{x}",Myself,1,0,0)')) for x in ("HELM07", "SW1H01")]
        return out + [(900, ela('XEquipItem("HELM07",Myself,SLOT_HELMET,EQUIP)')), (900, ela('XEquipItem("SW1H01",Myself,SLOT_WEAPON,EQUIP)')), (900, ela("SelectWeaponAbility(SLOT_WEAPON,0)"))]

    def ver(n):  # a 1a pessoa e de volta a ela, como quem joga
        return [(700, "Infinity_OnPortraitLClick(0)"), (2500, "for i = 0, 5 do if uvAparNaVaga(i) == 'Pessoa F' then Infinity_OnPortraitLClick(i) end end Infinity_UpdateLuaStats() " + eval_('MoveViewObject("UVT4",INSTANT)')), (3500, eval_("SaveGame(1)"))] + foto(n)
    out = [(1200, "uvLog('comeca')"), (300, faz(6, "JumpToPoint([1240.640])"))] + veste() + [(1000, ve(5)), (300, pinta(5, "HELM07", AZUL)), (1500, pinta(5, "SW1H01", VERDE))] + ver("viva")
    # quem morre larga o que vestia: as mesmas peças de novo valem o mesmo que apanhá-las do chão (a chave é o código da peça)
    out += [(6000, faz(6, "Kill(Myself)")), (9000, eval_('ActionOverride(Player1,ReallyForceSpellRES("sppr712",Player6))'))] + veste() + ver("reviveu")
    out += [(4000, eval_('ActionOverride("UVT4",LeaveParty())')), (4000, eval_('ActionOverride("UVT4",JoinParty())'))] + ver("saiu-voltou")
    out += [(12000, "C:MoveToArea('BG2300')")] + ver("outra-area")
    out += [(20000, eval_('MoveToCampaign("SOD")'))] + ver("dragonspear")
    # a captura do BG2 toma o que a equipe veste (lá as peças são vestidas de novo, e a cor tem de voltar pelo que está gravado) e traz a Imoen: sem lugar, o jogo para na tela de tirar alguém
    out += [(5000, eval_('ActionOverride("UVT0",LeaveParty())')), (20000, eval_('MoveToCampaign("SOA")')), (6000, "uvLog('capturada')"), (3000, IMOEN), (3000, "e:SelectEngine(worldScreen)")] + veste() + ver("sombras")
    return out + [(500, "uvLog('fim')")]


def fases_icone():
    """a mochila: o ícone muda de cor com a peça, também guardado, e o clique passa pela cor (o elmo é arrastado para um lugar vazio)"""
    onde = "local t = {} for k, v in pairs(characters[id].equipment) do if v.item and v.item.res == 'HELM07' then t[#t + 1] = k end end uvLog('elmo em ' .. table.concat(t, ','))"
    out = [(1200, "uvLog('comeca')")] + LONGE + [(500, faz(1, f'GiveItemCreate("{r}",Myself,1,0,0)')) for r in ("HELM07", "SW1H01", "AX1H01", "SHLD25")]
    out += [(900, faz(1, 'XEquipItem("HELM07",Myself,SLOT_HELMET,EQUIP)')), (900, faz(1, 'XEquipItem("SW1H01",Myself,SLOT_WEAPON,EQUIP)')), (1500, ve(0)), (4500, "uvLog('fabrica')")]
    out += [(300, pinta(0, r, c)) for r, c in (("HELM07", AZUL), ("SW1H01", VERDE), ("AX1H01", VERMELHO), ("SHLD25", VERDE))]
    return out + [(1500, "uvLog('pintou')"), (7000, "uvLog('cor')"), (300, onde), (500, "uvLog('mudou')"), (500, "uvLog('fim')")]


def azuis(foto):
    """pontos do azul escolhido dentro do lugar do elmo"""
    import numpy as np
    from PIL import Image
    return sum(b > 110 and b > r + 60 and b > g + 40 for r, g, b in np.asarray(Image.open(foto).convert("RGB").crop((620, 27, 662, 69)), int).reshape(-1, 3))


CLIQUES_ICONE = "log:UVREF.fabrica$ espera:0.4 tecla:i espera:1 foto:fabrica tecla:i log:UVREF.cor$ espera:0.4 tecla:i espera:1.2 foto:cor clique:641,48 espera:0.6 clique:792,428 espera:0.8 foto:mudou log:UVREF.mudou$"


def fases_janela():
    """a loja do Rupert, com clique de verdade (os passos do main): elmo escolhido na lista, cor na grade, pagar; a espada paga e devolvida à cor original; a outra pessoa; sair"""
    out = [(1200, "uvLog('comeca')")] + LONGE + [(500, faz(1, f'GiveItemCreate("{r}",Myself,1,0,0)')) for r in ("HELM07", "SW1H01", "AX1H01")]
    out += [(900, faz(1, f'XEquipItem("{r}",Myself,{lugar},EQUIP)')) for r, lugar in (("HELM07", "SLOT_HELMET"), ("SW1H01", "SLOT_WEAPON"), ("AX1H01", "SLOT_WEAPON1"))]
    out += [(900, faz(1, "SelectWeaponAbility(SLOT_WEAPON,0)")), (2500, eval_("ActionOverride(Player1,GiveGoldForce(500))")), (300, "uvLog('ouro ' .. game:GetPartyGold() .. ' cor ' .. uvPaleta[219])")]
    out += [(3500, eval_('ActionOverride(Player1,StartStore("UVRUPERT",Player1))')), (18000, "uvLog('rupert')"), (1500, ve(0)), (300, "uvLog('mundo ' .. tostring(e:GetActiveEngine() == worldScreen) .. ' ouro ' .. game:GetPartyGold())"),
            (4500, "uvLog('saiu')"), (5000, eval_("SaveGame(1)"))]
    return out + [(500, "uvLog('fim')")]


CLIQUES = ("log:UVREF.rupert$ espera:0.5 foto:rupert clique:444,674 espera:1 foto:peca clique:334,250 espera:0.6 clique:703,338 espera:0.4 clique:936,560 espera:0.6 foto:marcada clique:803,674 espera:0.8 foto:paga "
           "clique:334,163 espera:0.6 clique:936,560 espera:0.4 clique:803,674 espera:0.8 foto:espada clique:1005,674 espera:0.8 foto:original clique:267,674 espera:0.8 foto:outra "
           "clique:640,674 espera:0.8 clique:640,674 log:UVREF.saiu$ espera:0.4 foto:saiu tecla:i espera:1 foto:saiu-inv tecla:i")


def fases_acao(tinta):
    """a tinta entrando no meio de uma magia demorada e de um ataque a distância; sem ela, o controle"""
    def pinga(cor, ms):
        return (ms, pinta(0, "SW1H01", cor) if tinta else "uvLog('controle')")
    out = [(1200, "uvLog('comeca')")] + LONGE + [(500, faz(1, 'GiveItemCreate("SW1H01",Myself,1,0,0)')), (900, faz(1, 'XEquipItem("SW1H01",Myself,SLOT_WEAPON,EQUIP)')), (900, faz(1, "SelectWeaponAbility(SLOT_WEAPON,0)")), (1500, ve(0))]
    out += [(1500, faz(1, 'ForceSpellRES("SPWI102",Myself)')), pinga(VERDE, 1000), pinga(AZUL, 7000)]
    # sempre acerta e bate 3 vezes por rodada: com o dado de verdade o controle passou 15 s com um golpe só, e zero golpes não provava nada
    out += [(300, faz(1, "ChangeStat(Myself,THAC0,-60,SET)")), (300, faz(1, "ChangeStat(Myself,NUMBEROFATTACKS,3,SET)"))]
    out += [(300, "uvLog('ataque')"), (700, faz(1, "Attack(Player5)")), pinga(VERMELHO, 5000), pinga(VERDE, 5000), pinga(AZUL, 1500), (300, "uvLog('gravar')"), (15000, eval_("SaveGame(1)")), (300, "uvLog('de-novo')"), (5000, eval_("SaveGame(2)"))]
    return out + [(500, "uvLog('fim')")]


def acao(gam):
    """(a magia pegou, vida de quem ele atacou)"""
    cre = equipe(gam)
    i, n = struct.unpack_from("<II", cre[0], 0x2C4)
    return b"SPWI102" in cre[0][i:i + 264 * n].upper(), struct.unpack_from("<h", cre[4], 0x24)[0]  # com sinal: morto fica negativo


def fases():
    out = [(1200, "uvLog('comeca')")] + LONGE
    out += [(500, faz(1, f'GiveItemCreate("{r}",Myself,1,0,0)')) for r in ("HELM07", "SW1H01", "AX1H01")]
    out += [(900, faz(1, 'XEquipItem("HELM07",Myself,SLOT_HELMET,EQUIP)')), (900, faz(1, 'XEquipItem("SW1H01",Myself,SLOT_WEAPON,EQUIP)')), (900, faz(1, 'XEquipItem("AX1H01",Myself,SLOT_WEAPON1,EQUIP)')),
            (900, faz(1, "SelectWeaponAbility(SLOT_WEAPON,0)")), (1500, ve(0)), (4500, "uvLog('original')")]
    out += [(200, pinta(0, "HELM07", AZUL)), (2500, pinta(0, "SW1H01", VERDE)), (4500, "uvLog('pintado')")]
    out += [(2500, faz(1, "SelectWeaponAbility(SLOT_WEAPON1,0)")), (4500, "uvLog('outra-arma')"), (2500, faz(1, "SelectWeaponAbility(SLOT_WEAPON,0)")), (4500, "uvLog('arma-de-volta')")]
    out += [(1200, faz(1, 'GiveItem("HELM07",Player2)')), (1500, faz(1, 'GiveItem("SW1H01",Player2)')), (1000, faz(2, 'XEquipItem("HELM07",Myself,SLOT_HELMET,EQUIP)')), (1000, faz(2, 'XEquipItem("SW1H01",Myself,SLOT_WEAPON,EQUIP)')),
            (900, faz(2, "SelectWeaponAbility(SLOT_WEAPON,0)")), (2500, ve(1)), (4500, "uvLog('outra-pessoa')"), (3500, eval_("SaveGame(1)"))]
    out += [(2500, "for _, a in ipairs(uvItOriginal(uvAparNaVaga(1), 'HELM07')) do C:Eval(a) end"), (4500, "uvLog('despintado')"), (500, "uvLog('fim')")]
    return out


def tintas_da_peca(cre):
    """{lugar: cor} dos efeitos 7 permanentes nos lugares de peça (0x10 em diante), no save"""
    o, n = struct.unpack_from("<II", cre, 0x2C4)
    return {lugar: cor for op, _t, _p, cor, lugar in (struct.unpack_from("<IIIii", cre, o + 264 * i + 8) for i in range(n)) if op == 7 and lugar >= 0x10}


def julga(gam):
    pessoas = equipe(gam)
    if len(pessoas) < 2:
        return ["o save não tem a segunda pessoa"]
    um, dois = map(tintas_da_peca, pessoas[:2])
    out = [f"quem deu o elmo e a espada ainda tem tinta de peça: {um}"] if any(k >> 4 in (1, 3) for k in um) else []
    if {c for k, c in dois.items() if k >> 4 == 3} != {AZUL}:
        out.append(f"o elmo não chegou azul: {dois}")
    if any(c == VERDE for c in dois.values()):
        out.append("a espada comum levou a pintura de outra pessoa")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=Path.home() / "Jogos/_fotos-provas/folha-p129/base-escudos", help="save com a equipe já montada: a Imoen criada na hora puxa conversa e congela a partida")
    ap.add_argument("--casos", default="um,mao,tinta,controle,vida,icone,janela", help="tinta e controle: a mesma magia e o mesmo ataque, com e sem a pintura entrando no meio")
    a = ap.parse_args(argv)
    abertas = int(subprocess.run(["pgrep", "-xc", "BaldursGateII"], capture_output=True, text=True).stdout or 0)
    if abertas >= 3:
        print(f"{abertas} partidas abertas na máquina: esperar (o limite combinado é 3)")
        return 2
    passos = {c: " ".join(f"log:UVREF.{n}$ espera:0.4 foto:{n}" + ("" if "mochila" in n else f" tecla:i espera:1 foto:{n}-inv tecla:i") for n in fotos) + f" {p.FIM}" for c, fotos in FOTOS.items()}
    passos["janela"], passos["icone"] = f"{CLIQUES} {p.FIM}", f"{CLIQUES_ICONE} {p.FIM}"
    passos |= dict.fromkeys(("tinta", "controle"), f"log:UVREF.ataque log:UVREF.gravar log:UVREF.de-novo {p.FIM}")
    for c in ("um", "tinta", "controle", "janela"):
        passos[c] += " saves:save,1"
    casos = {"um": fases(), "mao": fases_mao(), "tinta": fases_acao(True), "controle": fases_acao(False), "vida": fases_vida(), "icone": fases_icone(), "janela": fases_janela()}
    casos = {c: casos[c] for c in a.casos.split(",")}
    passos["vida"] = " ".join(f"{dict(dragonspear='pula:UVREF.dragonspear$', sombras='pula:UVREF.capturada$ ' + 'log:UVREF.sombras$ ' * 2).get(n, f'log:UVREF.{n}$')} espera:0.4 saves:{n},0 foto:{n} tecla:i espera:1 foto:{n}-inv tecla:i" for n in FOTOS["vida"]) + f" {p.FIM}"
    base = dict.fromkeys(casos, a.base)
    if "vida" in casos:
        base["vida"] = nomes_distintos(a.base, a.destino / "base-nomes")
    rodada = p.rodar(a.copia, a.destino, casos, passos, base=base, juntos=3 - abertas, ganchos={"name 'STORE_BUYSELL'": "uvTick()", "name 'WORLD_DIALOG_CONFIRM'": "uvFala()"})
    falhas = [f"{c}: {x}" for c, linhas in rodada.items() for x in linhas if x.startswith("ERRO")] + [f"{c}: não chegou ao fim" for c, linhas in rodada.items() if "fim" not in linhas]
    print(*(x for x in rodada.get("mao", ()) if " veste " in x), sep="\n")
    if "um" in casos:
        saves = sorted(q.lidos(a.destino / "um"), key=lambda g: struct.unpack_from("<I", g, 8)[0])
        falhas += julga(saves[-1]) if len(saves) > 1 else ["não gravou"]
    if "vida" in casos:
        areas = {}
        for n in FOTOS["vida"]:
            gs = sorted((x.read_bytes() for x in (a.destino / "vida" / n).glob("*/*") if x.name.lower() == "baldur.gam"), key=lambda g: struct.unpack_from("<I", g, 8)[0])
            pessoas = equipe(gs[-1]) if gs else []
            tinta = next((tintas_da_peca(f) for f in pessoas if f[0x280:0x2A0].split(b"\0")[0] == b"UVT4"), {})
            certo = {c for k, c in tinta.items() if k >> 4 == 3} == {AZUL} and {c for k, c in tinta.items() if k >> 4 == 1} == {VERDE}
            areas[n] = gs[-1][0x58:0x60].split(b"\0")[0].decode().upper() if gs else ""
            print(f"vida, {n}: {len(pessoas)} pessoas na {areas[n]}, tinta {'certa' if certo else tinta}")
            falhas += [] if certo else [f"vida: {n}"]
        # sem isto uma conversa que travou a partida passava por quatro acertos (25/12)
        falhas += [] if len({areas[n] for n in ("viva", "outra-area", "dragonspear", "sombras")}) == 4 else [f"vida: a equipe não viajou: {areas}"]
    if "icone" in casos:
        foi = next((x for x in rodada["icone"] if x.startswith("elmo em ")), "elmo não medido")
        antes, depois = (azuis(a.destino / "icone" / f"{n}.png") for n in ("fabrica", "cor"))
        print(f"icone: {foi}; azul no lugar do elmo: {antes} pontos de fábrica, {depois} pintado")
        falhas += ([] if "group" in foi else ["icone: o clique não passou pela cor"]) + ([] if depois > antes + 40 else ["icone: não mudou de cor"])
    if "janela" in casos:
        nums = {k: int(x) for y in rodada["janela"] for k, x in re.findall(r"(ouro|cor) (\d+)", y) if y.startswith("ouro")}
        gs = sorted(q.lidos(a.destino / "janela"), key=lambda g: struct.unpack_from("<I", g, 8)[0])
        if len(gs) < 2 or len(nums) < 2:
            falhas.append(f"janela: não gravou ou não mediu ({len(gs)} saves, {nums})")
        else:
            pagou, tinta = nums["ouro"] - struct.unpack_from("<I", gs[-1], 0x18)[0], tintas_da_peca(equipe(gs[-1])[0])
            elmo, arma = ({x for k, x in tinta.items() if k >> 4 == q_} for q_ in (3, 1))
            print(f"janela: cobrou {pagou}, elmo com as cores {elmo}, arma com {arma or "a cor original"}, escolhida {nums['cor']}")
            falhas += [] if pagou == 40 and nums["cor"] in elmo and nums["cor"] not in arma else ["janela: cobrança ou cor errada"]
    for c in {"tinta", "controle"} & set(casos):
        gs = sorted(q.lidos(a.destino / c), key=lambda g: struct.unpack_from("<I", g, 8)[0])
        if len(gs) < 3:
            falhas.append(f"{c}: {len(gs)} saves, eram para ser 3")
            continue
        (magia, antes), (_, depois) = map(acao, gs[-2:])
        print(f"{c}: a magia {'pegou' if magia else 'NÃO pegou'}; quem ele atacou tinha {antes} de vida logo depois da última pintura e {depois} 15 s mais tarde")
        falhas += [] if magia and depois < antes else [f"{c}: a magia ou o ataque não foi até o fim"]
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (8 * 330, 620 * len(FOTOS)))
    for k, (c, fotos) in enumerate(FOTOS.items()):
        for i, n in enumerate(fotos):
            for j, (suf, corte) in enumerate((("", (510, 240, 770, 440)), ("-inv", (540, 110, 740, 340)))):
                f = a.destino / c / f"{n}{suf}.png"
                if f.is_file():
                    im.paste(Image.open(f).convert("RGB").crop((160, 0, 1120, 720) if n in INTEIRAS else corte).resize((325, 290)), (i * 330, 620 * k + 20 + j * 300))
                elif c in casos and not (suf and (n in INTEIRAS or "mochila" in n)):
                    falhas.append(f"sem foto: {c}/{f.name}")
            ImageDraw.Draw(im).text((i * 330 + 4, 620 * k + 4), n, fill="yellow")
    im.save(a.destino / "folha.png")
    print(*(falhas or ["a tinta seguiu a peça"]), a.destino / "folha.png", sep="\n")
    return int(bool(falhas))


if __name__ == "__main__":
    sys.exit(main())
