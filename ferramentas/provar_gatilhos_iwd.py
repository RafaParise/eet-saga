#!/usr/bin/env python3
"""provar_gatilhos_iwd.py - P169, numa COPIA: dispara em jogo os gatilhos com relato publico de defeito (Icewind Dale 1: IWD1_EET, issues 29 e 35; Baldur 1) e le o resultado no save

  trolls    os 10 trolls e mortos-vivos do IWD com o anel IDTRLREG (e tres do BG2, de controle): 300 de corte nao mata, derruba; 200 de fogo no chao mata      (issue 29)
  purvis    achar o corpo na casa do Baldemar, ouvir o Purvis e sair: ele tem de esperar la fora, ativo e hostil                                             (35, 1)
  vaarglan  recusar ajuda ao Vaarglan: os seis tem de ficar para a luta                                                                                       (35, 2)
  malavon   Malavon entra na luta e tranca a saida; morto, a saida tem de voltar                                                                              (35, 3)
  templo    Everard solto: a porta do templo de Tempus (fim do IWD1) abre e leva para dentro                                                                  (35, 4)
  arena     Battle Square do IWD2: o adversario tem de ficar na luta (o relato: some) e, morto, a rodada tem de fechar                                       (P177)
  ponte     Shaengarne: os cinco capitaes e os dois ogros mortos, a ponte tem de ficar limpa, com a experiencia, e a saida aberta                             (P177)
  mao       Severed Hand no capitulo 6 do IWD1: andar ate a porta tem de levar para dentro                                                                    (P177)
  marketh   Lower Dorn's Deep: Marketh foge pela magia; trocado o anel dele, tem de voltar, falar e ir embora ou lutar (o relato: some para sempre)             (P177)
  ginafae   a Ginafae avisa da troca do anel uma vez so e, sem o Marketh, toma a pocao e parte (o relato: repete a conversa)                                   (P177)
  andora    Ice Wall do IWD2: atacada a cidade, os 28 aldeoes com o roteiro da cidade tem de virar inimigos e sair do lugar (o relato: parados)                (P177)
  vigia     Torre de Vigia, 1o andar: os quatro pontos de monstro tem de criar gente nova (o relato: nenhum nasce)                                            (EE_Fixpack 299)
  sarevok, sarevok-imoen, sarevok-morta    Sarevok morto: a cena que as conversas do palacio chamam leva ao Dragonspear, capitulo 7, com a Imoen fora, na equipe ou morta (gibberlings3 29207 e 29449)
Uso: python3 provar_gatilhos_iwd.py COPIA DESTINO [--casos trolls,templo] [--juntos 1] [--so-comparar]   (~2 min por caso). Saida 0 = certo; 1 = defeito; 2 = sem prova
"""
import argparse
import contextlib
import os
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_cancoes as can  # noqa: E402
import provar_estresse_recrutas as pe  # noqa: E402
import provar_passagem as pas  # noqa: E402
import provar_volta as v  # noqa: E402
from lojas_itens import Leitor, res  # noqa: E402
from unicos_repetidos import atores_are  # noqa: E402

E = p.r.eval_
TROLLS = ["dlsnotr", "invistrl", "revnant", "rndrevn", "rndstrol", "troll", "trollsno", "trollt", "trolly", "wtsnotro"]
SAREVOK = ["sarevok", "sarevok-imoen", "sarevok-morta"]
PARECIDOS = ["arena", "ponte", "mao", "marketh", "ginafae", "andora"]
CAPITAES = [*(f"Bugbear_Captain_{i}" for i in range(1, 6)), "Ogre_North", "Ogre_South"]
CASOS = ["trolls", "purvis", "vaarglan", "malavon", "templo", "vigia", *PARECIDOS, *SAREVOK]
VIGIA = [(542, 1039), (2217, 1070), (1800, 1427), (1228, 1766)]  # os Spawn Point 1 a 4 da AR3001: nasce quando alguem da equipe chega
PORTA_DA_MAO = "clique:262,196 espera:12 clique:262,196 "  # o meio da saida To5001 (280,210 no mapa), com a vista no canto de cima. A ponte levadica da foto, em (760,534), NAO e a saida (26/12)
ALDEAO = "40ANDORA"  # o roteiro da cidade: no save os aldeoes perdem o nome do mapa
MORTO, INATIVA, CAIDO = 0x800 | 0x400 | 0x200 | 0x100 | 0x80 | 0x40, 0x100, 0x1
# o heroi do save tem 12 de vida: em 25/12 o bando do Vaarglan o matou antes de a cena ser gravada
IMORTAL = [(700, E('ActionOverride(Player1,GiveItemCreate("MINHP1",Myself,1,0,0))')), (700, E('ActionOverride(Player1,XEquipItem("MINHP1",Myself,SLOT_RING_LEFT,EQUIP))'))]
# o Vaarglan so ataca se a conversa for pela ultima resposta; nos outros casos a resposta roda (sempre a ultima prendeu a partida na conversa da Imoen, 25/12)
ULTIMA = r"""
uvRoda = uvFala
function uvFala()
  if uvQuer and Infinity_GetClockTicks() - uvDito >= 700 then  -- a resposta certa pelo texto, quando a rotacao podia nunca cair nela
    for _, r in ipairs(worldPlayerDialogChoices) do
      if string.find(tostring(r.text), uvQuer, 1, true) then
        uvDito = Infinity_GetClockTicks()
        uvLog('escolheu ' .. uvQuer)
        worldScreen:OnDialogReplyClick(r.marker)
        return ''
      end
    end
  end
  if not uvSempreUltima then return uvRoda() end
  local t = Infinity_GetClockTicks()
  if t - uvDito < 700 then return '' end
  uvDito = t
  local n = #worldPlayerDialogChoices
  if n > 0 then worldScreen:OnDialogReplyClick(worldPlayerDialogChoices[n].marker) else worldScreen:StepDialog() end
  return ''
end
"""


def controles(l, quantos=3):
    """trolls do BG2 com o anel de fabrica, para a prova saber que o metodo derruba e mata troll que funciona"""
    achados = [n for n in sorted(l.nomes("cre"), key=lambda n: (not n.startswith("troll"), n)) if "troll" in n and n not in TROLLS and b"trollreg" in l.ler(n, "cre").lower()]
    return achados[:quantos] or sys.exit("nenhum troll de controle")


def nome_de(n):
    """o nome interno que o bicho ganha na copia, para ser o alvo certo"""
    return f"UV{n}"


@contextlib.contextmanager
def nomeados(copia, l, bichos):
    """as fichas dos bichos no override da copia com nome interno proprio; ao sair, tudo como estava"""
    if bichos and not copia.resolve().name.startswith("_prova"):
        sys.exit("so numa copia chamada _prova-*")
    antes = {}
    try:
        for n in bichos:
            arq = l.over.get(f"{n}.cre") or copia / "override" / f"{n}.cre"
            antes[arq] = (arq.read_bytes(), arq.stat().st_mtime_ns) if arq.exists() else None
            b = bytearray(l.ler(n, "cre"))
            b[0x280:0x2A0] = nome_de(n).encode().ljust(32, b"\0")
            troca_arquivo(arq, bytes(b))
        yield
    finally:
        for arq, d in antes.items():
            troca_arquivo(arq, *d) if d is not None else arq.unlink(missing_ok=True)


def troca_arquivo(arq, dados, data=None):
    """arquivo novo no lugar do velho: a copia pode dividir o disco com o jogo; data = a de antes, que a impressao digital olha (28/12)"""
    tmp = arq.with_name(arq.name + ".uv")
    tmp.write_bytes(dados)
    if data:
        os.utime(tmp, ns=(data, data))
    os.replace(tmp, arq)


def espacados(l, area, quantos, passo=160, centro=(1500, 1500)):
    """postos com `passo` de folga entre si: com 48 (o do `escolher`) o alvo mais perto do heroi podia ser o troll do posto vizinho"""
    livres = [pe.pl.centro(c) for c in pe.pl.candidatas(pe.pl.ler_busca(l.ler(area + "sr", "bmp")), pe.pl.ler_area(l.ler(area, "are")))[0]]
    out = []
    for x in sorted(livres, key=lambda q: pe.pl.dist(q, centro)):
        if all(pe.pl.dist(x, y) >= passo for y in out):
            out.append(x)
            if len(out) == quantos:
                return out
    sys.exit(f"{area}: so {len(out)} postos com {passo} de folga")


def fases(caso, l):
    g = lambda **k: " ".join(E(f'SetGlobal("{a}","GLOBAL",{b})') for a, b in k.items())  # noqa: E731
    salva = lambda n: E(f'SetGlobal("{pe.MARCA}","GLOBAL",{n})') + " " + E("SaveGame(1)")  # noqa: E731
    vai = lambda a, x, y, ms=12000: [(ms, f"uvA('SetGlobal(\"UVP169\",\"GLOBAL\",1)') uvC:MoveToArea('{a}')"), (2500, E(f"ActionOverride(Player1,JumpToPoint([{x}.{y}]))"))]  # noqa: E731
    um = [(300, "uvLog('um')")]
    if caso == "trolls":
        bichos = [*TROLLS, *controles(l)]
        postos = espacados(l, "bg2700", len(bichos))
        out = [(12000, f"uvA('SetGlobal(\"UVP169\",\"GLOBAL\",1)') uvC:MoveToArea('BG2700')")]
        alvo = {n: f'"{nome_de(n)}"' for n in bichos}  # pelo nome: "o mais perto desta raca" errava o invisivel e o vizinho igual (25/12)
        out += IMORTAL
        pula = lambda x, y: (250, E(f"ActionOverride(Player1,JumpToPoint([{x}.{y}]))"))  # noqa: E731
        for n, (x, y) in zip(bichos, postos):  # todos em cena antes do 1o golpe: do golpe ao fogo sao ~15 s iguais para todos, e o troll levanta em 20
            out += [pula(x, y), (500, E(f'CreateCreature("{n}",[{x + 20}.{y}],0)')),  # pelo Lua ele nascia no canto do mapa e o golpe nao o alcancava (25/12)
                    (400, E(f"ActionOverride({alvo[n]},ChangeEnemyAlly(Myself,NEUTRAL))"))]
        for tipo, quanto in (("SLASHING", 300), ("FIRE", 200)):
            for n, (x, y) in zip(bichos, postos):
                out += [pula(x, y), (350, E(f"ActionOverride(Player1,ApplyDamage({alvo[n]},{quanto},{tipo}))"))]
            out += [(4000, salva(1 if quanto == 300 else 2)), (300, "uvLog('um')" if quanto == 300 else "uvLog('dois')")]
        return [(ms, "uvSolta() " + x) for ms, x in out] + [(500, "uvLog('fim')")]
    if caso in SAREVOK:
        out = [(300, g(CHAPTER=7, SPRITE_IS_DEADSAREVOK=1, ENDOFBG1=0))]
        if caso == "sarevok-morta":
            out.append((300, g(SPRITE_IS_DEADIMOEN2=1)))
        out += vai("BG0108", 700, 480)
        if caso == "sarevok-imoen":
            # sem a marca de "ja conversou" a saudacao dela recomeca para sempre, ja na equipe: 74 vezes em 25/12, e a cena nem comecou
            out += [(200, E('MoveGlobal("BG0108","imoen2",[720.520])')), (1500, E('ActionOverride("imoen2",SetNumTimesTalkedTo(1))')), (2500, E('ActionOverride("imoen2",JoinParty())'))]
        # a mesma linha que o Belt e os companheiros mandam na conversa
        out += [(4000, salva(1))] + um + [(60000, E("StartCutSceneMode()") + " " + E('StartCutSceneEx("c#st2so2",TRUE)'))]
    elif caso == "purvis":
        out = vai("ID9106", 440, 640) + [(300, g(BODY_COUNT=4))] + vai("ID9107", 640, 470, 9000) + [(30000, "uvLog('cena')"), (4000, salva(1))] + um + vai("ID9106", 440, 640) + [(5000, "")]
    elif caso == "vaarglan":
        out = [(300, "uvSempreUltima = true " + g(HOSTTOWER_ENCOUNTER=1))] + vai("ID9100", 2350, 1330, 8000)[:1] + IMORTAL + vai("ID9100", 2350, 1330)[1:] + [(15000, "uvLog('cena')"), (3000, salva(1))] + um + [(15000, "")]
    elif caso == "malavon":
        out = vai("ID8010", 1500, 700) + [(6000, g(Golem_Commands=2, SPRITE_IS_DEADMUMBER_HULK=4, SPRITE_IS_DEADMSIMULACRUM=1) + " " + E('SetGlobal("MAP_GROUP_HOSTILE1","ID8010",1)')),
                                          (3000, salva(1))] + um + [(500, E('Kill("Malavon")')), (500, E('Kill("Malavon")')), (7000, E('Kill("Malavon")'))]
    elif caso == "arena":  # do adversario criado ao save sao ~30 s; aos 60 s o proprio jogo o tira e da a derrota
        out = vai("IW4102", 1950, 2460) + IMORTAL + [(3000, " ".join(E(f'SetGlobal("{a}","IW4102",{b})') for a, b in (("BattleSquareLevel", 1), ("BattleSquareSelected", 0), ("BattleSquareActive", 1), ("BattleSquareState", 3))) + " uvLog('cena')"),
                                                     (28000, salva(1))] + um + [(500, E('Kill("B_S_C")')), (6000, "")]
    elif caso == "ponte":
        out = vai("IW2102", 1547, 1560) + IMORTAL + [(300, "uvLog('cena')"), (30000, salva(1))] + um + [(300, E(f'Kill("{q}")')) for q in CAPITAES] + [(1000, g(SPRITE_IS_DEAD2102_GTH=30)), (8000, "")]
    elif caso == "mao":
        out = [(300, g(IWD_CHAPTER=6))] + vai("ID5000", 420, 400) + [(25000, "uvLog('cena')"), (500, E('MoveViewPoint([640.360],INSTANT)')), (3000, salva(1))] + um + [(45000, "")]  # os 25 s: a cena do Enviado de Larrel. Quem anda e o clique do `passos`: ordem de andar leva ate a porta e nao a atravessa (26/12)
    elif caso == "marketh":  # o prazo de um dia do anel vira um segundo: o que se mede e a volta dele
        out = vai("ID8007", 1400, 340) + IMORTAL + [(25000, "uvLog('cena')"), (3000, salva(1))] + um + [
            (500, g(Marketh_Ring=5) + " " + E('SetGlobalTimer("CDGinaRingTimer","GLOBAL",1)')), (30000, "")]
    elif caso == "ginafae":
        fala = E('ActionOverride("Ginafae",StartDialogNoSet(Player1))')  # pelo lado dela: a ordem dada ao heroi nao abriu nada (26/12)
        out = [(300, g(Marketh_Ring=5, Malavon_Curse=1, Ginafae_Eye=1, Ginafae_Promise=1) + " " + E('SetGlobalTimer("CDGinaRingTimer","GLOBAL",1)'))] + vai("ID8006", 740, 1200) + IMORTAL + [
            (2000, fala), (15000, "uvLog('cena')"), (3000, salva(1))] + um + [
            (500, g(Marketh_Ring=7, Marketh_Gone=1) + " " + E('ActionOverride(Player1,GiveItemCreate("PNull",Myself,1,0,0))') + " uvQuer = 'encontrei esta po'"), (1500, fala), (20000, "")]
    elif caso == "andora":
        out = vai("IW4000", 2850, 1200) + IMORTAL + [(300, "uvLog('cena')"), (4000, salva(1))] + um + [(500, E('SetGlobal("TEAM_2","IW4000",1)')), (30000, ""), (500, E('ActionOverride(Player1,JumpToPoint([3000.600]))')), (25000, "")]  # quem esta longe demora: 5 dos 29 mansos aos 20 s, 3 aos 60 s, todos ao norte. Entao o heroi vai ate la
    elif caso == "vigia":
        pula = [(4000, E(f"ActionOverride(Player1,JumpToPoint([{x}.{y}]))")) for x, y in VIGIA]
        out = vai("AR3001", 1550, 900) + IMORTAL + [(4000, salva(1))] + um + pula + pula + [(4000, "")]
    else:
        out = vai("ID1100", 760, 700) + [(3000, salva(1))] + um + [(6000, g(FREED_EVERARD=1))]
    out += [(4000, salva(2)), (300, "uvLog('dois')")]
    if caso == "templo":
        out += [(8000, E('ActionOverride(Player1,MoveToPoint([716.560]))')), (4000, salva(3)), (300, "uvLog('tres')")]
    return [(ms, "uvSolta() " + x) for ms, x in out] + [(500, "uvLog('fim')")]


def passos(caso):
    # a cena para o relogio das fases: quem tem cena antes do 1o save ganha prazo proprio para ela (Vaarglan, 25/12: a luta estava certa na foto e o prazo acabou)
    return "log:UVREF.cena " * (4 if caso in ("vaarglan", "purvis", *PARECIDOS) else 0) + "log:UVREF.um " * 5 + "saves:s1,1 foto:um " + (PORTA_DA_MAO if caso == "mao" else "") + "log:UVREF.dois " * 5 + "saves:s2,1 foto:dois log:UVREF.fim"


def ler(save, area):
    """{"glob": {nome: n}, "atores": [(nome do ator, ficha de origem, hostil, ativo, vivo, vida)], "saidas": {nome: ligada}, "portas": {nome: aberta}, "onde": area do jogador}"""
    g = v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x38)
    glob = {g[o + 84 * i:o + 84 * i + 32].split(b"\0")[0].decode("latin-1").upper(): struct.unpack_from("<i", g, o + 84 * i + 0x28)[0] for i in range(n)}
    a = next((d for q, d in pas.ler_sav(pas.arquivo(save, "baldur.sav").read_bytes()).items() if q.upper() == f"{area.upper()}.ARE"), None)
    out = {"glob": glob, "local": {}, "atores": [], "saidas": {}, "portas": {}, "onde": res(g[struct.unpack_from("<I", g, 0x20)[0] + 0x18:][:8]).upper(), "heroi": struct.unpack_from("<HH", g, struct.unpack_from("<I", g, 0x20)[0] + 0x20)}
    if a is None:
        return out
    nome = lambda z: z[:32].split(b"\0")[0].decode("latin-1")  # noqa: E731
    o, n = struct.unpack_from("<II", a, 0x88)
    out["local"] = {nome(a[o + 84 * i:]).upper(): struct.unpack_from("<i", a, o + 84 * i + 0x28)[0] for i in range(n)}
    o, n = struct.unpack_from("<IH", a, 0x54)
    for i in range(n):
        r = a[o + 272 * i:o + 272 * (i + 1)]
        co, ct = struct.unpack_from("<II", r, 0x88)
        if ct:
            c = a[co:co + ct]
            est = struct.unpack_from("<I", c, 0x20)[0] | CAIDO * caido(c)
            out["atores"].append({"nome": nome(r), "interno": res(c[0x280:0x2A0]), "ficha": res(r[0x80:0x88]).lower().lstrip("*"), "hostil": c[0x270] >= 200, "vivo": not est & 0xFC0, "estado": est,
                                  "vida": struct.unpack_from("<h", c, 0x24)[0], "xy": struct.unpack_from("<HH", r, 0x20), "falou": struct.unpack_from("<I", r, 0x44)[0],
                                  "roteiros": {res(x[q:q + 8]).upper() for x, de, ate in ((r, 0x50, 0x80), (c, 0x248, 0x270)) for q in range(de, ate, 8)}, "locais": c.count(b"IWIHIDDEN") + c.count(b"IwIHidden")})
    o, n = struct.unpack_from("<I", a, 0x5C)[0], struct.unpack_from("<H", a, 0x5A)[0]
    out["saidas"] = {nome(a[o + 196 * i:]): not struct.unpack_from("<I", a, o + 196 * i + 0x60)[0] & INATIVA for i in range(n) if struct.unpack_from("<H", a, o + 196 * i + 0x20)[0] == 2}
    n, o = struct.unpack_from("<II", a, 0xA4)
    out["portas"] = {nome(a[o + 200 * i:]): bool(struct.unpack_from("<I", a, o + 200 * i + 0x28)[0] & 1) for i in range(n)}
    return out


def caido(c):
    """a ficha gravada esta inconsciente? O campo de estado nao guarda o que vem de efeito: so a lista de efeitos (39) diz. Em 25/12 a prova chamou de "de pe" ate os trolls do BG2 no chao"""
    if c[0x33] != 1:
        return False
    o, n = struct.unpack_from("<II", c, 0x2C4)
    return any(struct.unpack_from("<I", c, o + 264 * i + 8)[0] == 39 for i in range(n))


def julgar(caso, s1, s2, trolls=()):
    """[defeito]; [] = certo"""
    if caso == "trolls":
        ruim = []
        for n in trolls:
            um, dois = ([x for x in s["atores"] if x["ficha"][-len(n) + 1:] == n[1:] and len(x["ficha"]) in (len(n), len(n) - 1)] for s in (s1, s2))
            if um and um[0]["vida"] > 40:
                ruim.append(f"{n}: SEM PROVA, o golpe nao o alcancou (vida {um[0]['vida']})")
            elif not um or not um[0]["vivo"]:
                ruim.append(f"{n}: o corte matou (ou ele nao veio): a regeneracao nao segurou")
            elif not um[0]["estado"] & CAIDO:
                ruim.append(f"{n}: o golpe de 300 nao o derrubou: segue de pe com {um[0]['vida']} de vida" + ("" if not dois or not dois[0]["vivo"] else ", e o fogo nao matou"))
            elif dois and dois[0]["vivo"]:
                ruim.append(f"{n}: o fogo nao matou, vida {dois[0]['vida']}, estado {dois[0]['estado']:#x}")
        return ruim
    if caso in SAREVOK:
        ruim = [] if s1["onde"] == "BG0108" else [f"SEM PROVA, a equipe nem estava no palacio: {s1['onde']}"]
        if not s2["onde"].startswith("BD"):
            ruim.append(f"a cena acabou e a equipe esta em {s2['onde']}, nao no Dragonspear")
        if not 7 <= s2["glob"].get("CHAPTER", 0) < 13 or not s2["glob"].get("ENDOFBG1"):
            ruim.append(f"o capitulo ou o fim do Baldur 1 nao virou: CHAPTER={s2['glob'].get('CHAPTER')}, ENDOFBG1={s2['glob'].get('ENDOFBG1')}")
        return ruim
    if caso == "purvis":
        ruim = [] if s1["glob"].get("THURLOW_MURDER") == 2 else [f"a conversa na casa nao fechou: THURLOW_MURDER={s1['glob'].get('THURLOW_MURDER')}, era 2"]
        if s2["glob"].get("THURLOW_MURDER") != 3:
            ruim.append(f"o Purvis nao acordou la fora: THURLOW_MURDER={s2['glob'].get('THURLOW_MURDER')}, era 3")
        return ruim + ([] if any(x["nome"].lower() == "purvis" and x["hostil"] and x["vivo"] for x in s2["atores"]) else ["nenhum Purvis vivo e hostil la fora"])
    if caso == "vaarglan":
        tem = {x["nome"].upper() for x in s2["atores"] if x["hostil"] and x["vivo"]}
        falta = {"VAARGLAN", "ALPHEUS", "9100_PSHAR", "9100_MERCWAR1", "9100_MERCWAR2", "9100_MERCTHF"} - tem
        return [f"sumiram da luta: {sorted(falta)}"] if falta else []
    if caso == "malavon":
        ruim = [] if s1["saidas"].get("To8009") is False else ["a saida nem chegou a trancar: a prova nao mediu a cena"]
        ruim += [] if s2["glob"].get("SPRITE_IS_DEADMALAVON") else ["Malavon nao morreu"]
        return ruim + ([] if s2["saidas"].get("To8009") else ["Malavon morto e a saida continua trancada"])
    if caso == "arena":
        em, tem = [s["local"].get("BATTLESQUARESTATE", 0) for s in (s1, s2)], [[x for x in s["atores"] if x["interno"].upper() == "B_S_C" and x["vivo"]] for s in (s1, s2)]
        if not tem[0] and em[0] in (0, 1, 2, 3, 11):
            return [f"SEM PROVA, a luta nem comecou: BattleSquareState={em[0]}"]
        ruim = [] if tem[0] else [f"o adversario sumiu no meio da luta: BattleSquareState={em[0]}"]
        return ruim + ([] if em[1] not in (3, 4, 10) and not tem[1] else [f"adversario morto e a rodada nao fechou: BattleSquareState={em[1]}"])
    if caso == "ponte":
        if s1["onde"] != "IW2102" or s1["glob"].get("SHAENGARNE_BRIDGE_CLEARED"):
            return [f"SEM PROVA: em {s1['onde']}, ponte ja limpa={s1['glob'].get('SHAENGARNE_BRIDGE_CLEARED')}"]
        vivos = [x["nome"] for x in s2["atores"] if x["nome"] in CAPITAES and x["vivo"]]
        ruim = [f"SEM PROVA, seguem vivos: {vivos}"] if vivos else []
        ruim += [f"{q}={s2['glob'].get(q)}, era 1" for q in ("SHAENGARNE_BRIDGE_CLEARED", "SHAENGARNE_AWARD_XPVAR") if s2["glob"].get(q) != 1]
        return ruim + ([] if s2["saidas"].get("To2101") else ["ponte limpa e a saida To2101 continua desligada"])
    if caso == "marketh":
        fugiu = s1["glob"].get("CDMARKETHTELEPORTING", 0)
        if s1["onde"] != "ID8007" or not fugiu:
            return [f"SEM PROVA: em {s1['onde']}, ele nao fugiu (CDMarkethTeleporting={fugiu})"]
        anel, eles = s2["glob"].get("MARKETH_RING"), [x for x in s2["atores"] if x["nome"].lower() == "marketh" and x["vivo"]]
        if anel != 7:
            return [f"anel trocado e ele {'nao voltou' if anel == 5 else 'voltou e nao fala'}: Marketh_Ring={anel}, era 7"]
        foi = s2["glob"].get("MARKETH_GONE") == 1
        return [] if (foi and not eles) or (not foi and all(x["hostil"] for x in eles)) else [f"a conversa acabou e ele ficou sem lutar nem partir: Marketh_Gone={s2['glob'].get('MARKETH_GONE')}"]
    if caso == "ginafae":
        la = [any(x["nome"].lower() == "ginafae" and x["vivo"] for x in s["atores"]) for s in (s1, s2)]
        if s1["onde"] != "ID8006" or not la[0]:
            return [f"SEM PROVA: em {s1['onde']}, Ginafae presente={la[0]}"]
        if not any(x["falou"] for x in s1["atores"] if x["nome"].lower() == "ginafae"):
            return ["SEM PROVA: a conversa com ela nem abriu"]
        ruim = [] if s1["local"].get("CDRINGDONE") == 1 else [f"o aviso da troca do anel nao fechou e se repete: CDRingDone={s1['local'].get('CDRINGDONE')}, era 1"]
        return ruim + (["sem o Marketh e com a pocao, ela nao parte"] if la[1] else [])
    if caso == "andora":
        z = [[x for x in s["atores"] if x["vivo"] and ALDEAO in x["roteiros"]] for s in (s1, s2)]
        if s1["onde"] != "IW4000" or len(z[0]) < 28 or any(x["hostil"] for x in z[0]):
            return [f"SEM PROVA: em {s1['onde']}, {len(z[0])} aldeoes, ja inimigos {sum(x['hostil'] for x in z[0])}"]
        mansos = sorted((x["ficha"], x["xy"]) for x in z[1] if not x["hostil"])
        andou = {x["xy"] for x in z[1]} - {x["xy"] for x in z[0]}
        return ([f"atacada a cidade, {len(mansos)} seguem mansos: {mansos}"] if mansos else []) + ([] if andou else ["inimigos, mas nenhum saiu do lugar"])
    if caso == "vigia":  # trolls = as fichas que ja vem no mapa
        if s2["onde"] != "AR3001" or not s2["atores"]:
            return [f"SEM PROVA: em {s2['onde']}, {len(s2['atores'])} criaturas"]
        # o save troca a 1a letra da ficha por * (gorsta01 volta orsta01): sem isto, toda estatua do mapa contava como nova e a prova passava sem o conserto (26/12)
        mapa = {f[1:] for f in trolls}
        novos = sorted(x["ficha"] for x in s2["atores"] if x["ficha"] not in trolls and x["ficha"] not in mapa)
        return [] if novos else [f"nenhum monstro nasceu: so ha as {len(s2['atores'])} criaturas do mapa, cdActivateSpawns={s2['local'].get('CDACTIVATESPAWNS')}"]
    if caso == "mao":
        return [f"SEM PROVA, a equipe nem estava la fora: {s1['onde']}"] if s1["onde"] != "ID5000" else [] if s2["onde"] == "ID5001" else ["SEM PROVA: o clique nao tirou o heroi do lugar"] if s1.get("heroi") == s2.get("heroi") else [f"andou ate a porta e ficou em {s2['onde']}"]
    ruim = [] if s1["saidas"].get("To1101") is False else ["o templo ja nasce aberto: a prova nao mediu a cena"]
    return ruim + ([] if s2["saidas"].get("To1101") else ["Everard solto e a entrada do templo continua desligada"]) + ([] if s2["portas"].get("AR1100TowerDoor") else ["Everard solto e a porta continua fechada"])


ONDE = {"trolls": ("BG2700",) * 2, "purvis": ("ID9107", "ID9106"), "vaarglan": ("ID9100",) * 2, "malavon": ("ID8010",) * 2, "templo": ("ID1100",) * 2, "vigia": ("AR3001",) * 2, "arena": ("IW4102",) * 2, "ponte": ("IW2102",) * 2, "mao": ("ID5000", "ID5001"), "marketh": ("ID8007",) * 2, "ginafae": ("ID8006",) * 2, "andora": ("IW4000",) * 2, **{c: ("BG0108",) * 2 for c in SAREVOK}}


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path)
    a.add_argument("--base", type=Path, default=can.BASE)
    a.add_argument("--casos", type=lambda s: s.split(","), default=CASOS)
    a.add_argument("--juntos", type=int, default=1)
    a.add_argument("--so-comparar", action="store_true")
    a = a.parse_args(argv)
    l = Leitor(a.copia)
    if not a.so_comparar:
        with nomeados(a.copia, l, [*TROLLS, *controles(l)] if "trolls" in a.casos else []):
            r = p.rodar(a.copia, a.destino, {c: fases(c, l) for c in a.casos}, {c: passos(c) for c in a.casos}, base=a.base, ganchos={**pe.GANCHOS, **p.CAPITULO}, juntos=a.juntos, extra=pe.AJUDA + ULTIMA)
        for c, z in r.items():
            print(*(f"{c}: {x}" for x in z if x.startswith("ERRO")), sep="\n")
    ruim = falta = mudos = 0
    for c in a.casos:
        saves = [pe.do_bloco(a.destino / c / f"s{n}", n) for n in (1, 2)]
        if None in saves:
            print(f"{c}: SEM PROVA, falta o save {saves.index(None) + 1}")
            falta += 1
            continue
        z = julgar(c, *(ler(s, q) for s, q in zip(saves, ONDE[c])), atores_are(l.ler("ar3001", "are")) if c == "vigia" else [*TROLLS, *controles(l)])
        print(f"{c}: {'certo' if not z else ''}", *z, sep="\n  " if z else "")
        ruim += len(z)
        mudos += sum("SEM PROVA" in x for x in z)
    print(f"{len(a.casos)} casos: {ruim - mudos} defeito(s), {falta + mudos} sem prova")
    return 1 if ruim > mudos else 2 if falta or mudos else 0


if __name__ == "__main__":
    sys.exit(main())
