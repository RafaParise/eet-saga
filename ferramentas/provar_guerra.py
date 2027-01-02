#!/usr/bin/env python3
"""provar_guerra.py - P303, numa COPIA: a guerra do acampamento de Dragonspear (BD3000) contra o exercito da Caelar, do comeco ao fim.

Duas partidas, na dificuldade dele (Legado de Bhaal):
  historia  a batalha como o jogo conta: a conversa com a Andrus, as tres ondas nos tres caminhos e o Grimgor no portao, com a equipe de reforco escolhida em cada uma
  tudo      as quatro ondas e as seis equipes do proprio jogo no mesmo campo ao mesmo tempo, perto de cem pessoas
Quem usou o que sai do SAVE. Na copia, cada magia, pocao, varinha e poder de quem luta deixa em quem usa um marcador inofensivo (efeito 206) que vence DURA segundos depois: a hora de vencer
menos DURA e o segundo do uso. A contingencia vai na ficha dos magos, dos dois lados, como o feitico a grava (efeito 232, ao ser atingido ou abaixo de metade da vida), e solta uma Pele de Pedra marcada.
Mede quadros por segundo a cada segundo de luta e o maior buraco entre dois quadros (o tempo de resposta). Grava no meio da luta, RECARREGA e segue lutando; no fim passa o tempo e procura efeito preso.
O que NAO e do jogo, e por que: a equipe tem vida de sobra e nao morre (sem o protagonista o jogo nao grava), a espera de 3 minutos entre as ondas e encurtada, e as ordens da equipe sao do programa, que tambem poe o discipulo ao lado do inimigo, ate a primeira garra acertar ou por 3 vezes: o pulo cancela o golpe em curso, e repetido para sempre ele nunca bate (30/12, no PC: 224 pulos, 0 garras,
e os trolls da 1a onda, que so morrem de fogo ou acido, ficaram de pe quando a varinha acabou).
No `tudo` ha mais um save, aos 12 s de luta: quem cai some do save com os usos dele, e contar so quem sobreviveu ate gravar media a morte, nao a luta (7 partidas: 104 vivos ao gravar, 27 inimigos contados; 81 vivos, 15).
Uso: python3 ferramentas/provar_guerra.py COPIA DESTINO [--caso historia,tudo] [--minimo 20] [--normal] [--so-comparar] [--md ARQ]     (~5 min o `tudo`, ate 25 min a `historia`)
Saida 0 = tudo certo; 1 = defeito; 2 = a partida nao acabou (queda ou trava: ver jogo.log).
"""
import argparse
import collections
import json
import re
import shutil
import struct
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import posicoes_livres as pl  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_cancoes as can  # noqa: E402
import provar_estresse_feiticos as ef  # noqa: E402
import provar_estresse_itens as pe  # noqa: E402
import provar_passagem as pas  # noqa: E402
import provar_recrutas_do_livro as rl  # noqa: E402
import provar_volta as v  # noqa: E402
from lojas_itens import Leitor, res  # noqa: E402

E, AREA = p.r.eval_, "BD3000"
VESTE = "for _, s in ipairs(uvGarras) do uvEu(uvEquipe[3], 'SpellRES(\"' .. s .. '\",Myself)') end"  # as garras ficam ate serem recolhidas: poe antes da luta, onde ninguem interrompe
DURA = 7200              # segundos do marcador: mais que a batalha inteira
TIPOS = {"UVGMAGIA": "magia", "UVGCONTI": "contingencia", "UVGVARIN": "varinha", "UVGPOCAO": "pocao", "UVGPODER": "poder", "UVGSOPRO": "sopro", "UVGGARRA": "garras e mordida"}
PEDIDOS = ("magia", "contingencia", "varinha", "pocao")  # os quatro da fala dele
RODADA, JANELA, DEZENAS = 6, 30, 20   # "no mesmo momento" = 30 s de jogo; "dezenas" = 20 pessoas de cada lado
PIOR = 1000              # ms sem quadro novo que ja e travada
CONT = "UVGCONT"
VIDA = 400
ONDAS = (["bdwave11"] * 4 + [f"bdwave1{k}" for k in (2, 2, 3, 3, 4, 4, 5, 5, 6, 6)] + ["bdyarok"], [f"bdwave2{k}" for k in range(1, 9)] + ["bdcuvier"],
         [f"bdwave3{k}" for k in (1, 1, 1, 2, 2, 2, 3, 3, 4, 4, 5, 5, 5, 6, 6, 6)] + ["bdrhayla"], [f"bdwave4{k}" for k in range(1, 8)] + ["bdgrimgo"])
TROPA = [f"bdteam{k}" for k in (11, 12, 13, 21, 22, 23, 31, 32, 33, 34, 41, 42, 43, 51, 52, 53, 60, 61, 62, 63)]
CHEFES = ["bdgarrus", "bdstysic", "bdauziel", "bdmordau", "bddeep2", "bdtaiel2", "bdgarro2", "bdzidra2"]
REFORCO = [f"bdwave5{k}" for k in range(5)]
MAGOS = {1, 5, 7, 10, 13, 14, 15, 17, 19}      # classe que lanca magia de mago, sozinha ou dupla
CAMPO = (1100, 1010)                            # o caminho central, entre o acampamento e o portao
FOGUEIRA = (1225, 1720)
PORTAO = (1640, 520)
SOPRO, GARRAS = [f"uvds04{x}" for x in "acegik"], [f"uvds13{x}" for x in "agkmqu"]  # um por cor; so sai o que a cor deu
APOTEOSE = "UVDS12A"
AVARIEL, DISCIPULO = "UVT0", "UVT1"


def efeito(op, p2=0, p1=0, tempo=0, dura=0, nome=""):
    """48 bytes: em quem usa, sem resistencia nem jogada de protecao"""
    return struct.pack("<HBBiIBBIBB8sIIiII", op, 1, 0, p1, p2, tempo, 0, dura, 100, 0, nome.encode(), 0, 0, 0, 0, 0)


def conta(tipo):
    """a variavel que soma os usos do tipo: o campo do efeito guarda 8 letras"""
    return ("N" + tipo)[:8]


def marca(b, tipo, passo):
    """a magia (passo 40) ou o item (passo 56) com o marcador em quem usa, em toda habilidade, e um a mais na contagem do tipo; o resto igual"""
    oh, nh, oe = struct.unpack_from("<IHI", b, 0x64)
    jg, ng = struct.unpack_from("<HH", b, 0x6E)
    efs = [b[z:z + 48] for z in range(oe, len(b) - 47, 48)]
    meus = [efeito(206, p1=-1, dura=DURA, nome=tipo), efeito(265, 1, 1, 1, nome=conta(tipo))]
    cab, novos = bytearray(b[:oe]), efs[jg:jg + ng]
    struct.pack_into("<HH", cab, 0x6E, 0, ng)
    for z in range(oh, oh + passo * nh, passo):
        n, j = struct.unpack_from("<HH", cab, z + 0x1E)
        struct.pack_into("<HH", cab, z + 0x1E, n + len(meus), len(novos))
        novos += meus + efs[j:j + n]
    return bytes(cab) + b"".join(novos)


def tipo_da_magia(n):
    n = n.lower()
    return "UVGSOPRO" if n in SOPRO else "UVGMAGIA" if n.startswith(("spwi", "sppr", "idwi", "idpr", "oh")) else "UVGPODER"


def memorizadas(f):
    o, n = struct.unpack_from("<II", f, 0x2B0)
    return [res(f[o + 12 * i:o + 12 * i + 8]) for i in range(n)]


def mochila(f):
    o, n = struct.unpack_from("<II", f, 0x2BC)
    return [res(f[o + 20 * i:o + 20 * i + 8]) for i in range(n)]


def com_efeitos(f, novos):
    """a ficha com mais efeitos (de 264 bytes) no fim do arquivo"""
    f = bytearray(f)
    o, n = struct.unpack_from("<II", f, 0x2C4)
    if f[0x33] != 1:
        if n:
            raise ValueError("ficha com efeitos do formato antigo")
        f[0x33] = 1
    struct.pack_into("<II", f, 0x2C4, len(f), n + len(novos))
    return bytes(f) + bytes(f[o:o + 264 * n]) + b"".join(novos)


def contingencia(quando=0):
    """em si mesmo: 0 = ao ser atingido, 2 = quando a vida cai abaixo da metade"""
    e = bytearray(ef.permanente(232, 0, quando))
    e[0x28:0x30] = CONT.encode().ljust(8, b"\0")
    struct.pack_into("<i", e, 0x40, 1)  # dispara uma vez e acaba, como a do livro; com 0 ela volta a cada rodada (30/12: 65 Peles de Pedra numa pessoa)
    return bytes(e)


def da_cor(estado=211):
    """a cor do dragao ja escolhida, como quem escolhe no nivel 1: o sopro e as garras so sao dados a quem tem a cor na hora em que o nivel chega"""
    e = bytearray(ef.permanente(328, 0, estado))
    struct.pack_into("<i", e, 0x40, 1)
    return bytes(e)


def dar(f, itens):
    """a ficha com mais [(item, cargas)] nas vagas livres da mochila"""
    f = bytearray(f)
    ov, oi, n = struct.unpack_from("<III", f, 0x2B8)
    livres = [k for k in pe.VAGAS if struct.unpack_from("<h", f, ov + 2 * k)[0] == -1][:len(itens)]
    for i, k in enumerate(livres):
        struct.pack_into("<h", f, ov + 2 * k, n + i)
    struct.pack_into("<II", f, 0x2BC, len(f), n + len(livres))
    return bytes(f) + bytes(f[oi:oi + 20 * n]) + b"".join(struct.pack("<8sHHHHI", i.upper().encode(), 0, q, 0, 0, 1) for (i, q), _ in zip(itens, livres))


def companheiro(f, niveis, itens=()):
    """a ficha do jogo pronta para a guerra: niveis, vida, sem fala nem roteiro proprio (que puxaria conversa no meio da luta), e protegida da morte de vez"""
    f = bytearray(f)
    if niveis:
        f[0x234:0x234 + len(niveis)] = bytes(niveis)
    struct.pack_into("<HH", f, 0x24, VIDA, VIDA)
    f[0x248:0x250], f[0x2CC:0x2D4], f[0x270] = bytes(8), bytes(8), 2
    return com_efeitos(dar(f, list(itens)), [*(ef.imune(z) for z in ef.IMUNE), ef.permanente(ef.VIDA_MINIMA, 1, 0)])


def ordens(l, f):
    """[(magia, 'eu' ou 'ele')] que a pessoa tem memorizadas: as de um alvo so, no inimigo; as de quem lanca, em si. As de area ficam para as ondas, porque ferem o aliado"""
    out = []
    for n in dict.fromkeys(memorizadas(f)):
        if n.upper() in ef.FORA or not n.startswith(("spwi", "sppr")) or not (b := l.ler(n, "spl")):
            continue
        z = struct.unpack_from("<I", b, 0x64)[0]
        hostil = bool(struct.unpack_from("<I", b, 0x18)[0] & 0x400)
        if b[z + 0xC] == 1 and hostil:
            out.append((n, "ele"))
        elif b[z + 0xC] in (5, 7) and not hostil:
            out.append((n, "eu"))
    return out


def equipe(l, base):
    """[(registro, ficha)] das cinco pessoas ao lado do protagonista, e a ficha dele: a avariel, o discipulo de dragao, dois guerreiros e um mago"""
    g = v.gam_de(base).read_bytes()
    o, _ = struct.unpack_from("<II", g, 0x20)
    reg, eu = g[o:o + 352], can.equipe(base)[1]
    pocoes = [("potn52", 5), ("potn08", 5)]
    d = rl.pessoa(l, reg, eu, ("DRAGON_DISCIPLE", 19, (15, 0), 15, False))[1]
    gente = [("Aerie", companheiro(l.ler("aerie12", "cre"), (12, 12), [*pocoes, ("wand06", 20)])), ("Discipulo", com_efeitos(companheiro(d, None, pocoes), [da_cor()])),
             ("Mazzy", companheiro(l.ler("mazzy12", "cre"), (15,), pocoes)), ("Edwin", companheiro(l.ler("edwin12", "cre"), (13,), [*pocoes, ("wand04", 20), ("wand11", 20)])),
             ("Jaheira", companheiro(l.ler("jaheir12", "cre"), (11, 11), pocoes))]
    out = []
    for nome, f in gente:
        r = bytearray(reg)
        r[0xC0:0xE0] = nome.encode().ljust(32, b"\0")
        out.append((bytes(r), com_efeitos(f, [contingencia()]) if nome in ("Aerie", "Edwin", "Discipulo") else f))
    return out, companheiro(eu, None, pocoes)


def partida(l, base):
    """o .gam com a equipe da guerra"""
    gente, eu = equipe(l, base)
    g = bytearray(v.montar(v.gam_de(base).read_bytes(), gente))
    o, _ = struct.unpack_from("<II", g, 0x20)
    struct.pack_into("<II", g, o + 4, len(g), len(eu))
    return bytes(g) + eu, gente


def postos(copia, l, fichas):
    """{arquivo: bytes}: o que os que lutam usam, com o marcador; os magos deles com a contingencia; e a Pele de Pedra que ela solta"""
    over, out = copia / "override", {}
    gente = {n: l.ler(n, "cre") for n in dict.fromkeys([*sum(ONDAS, []), *TROPA, *CHEFES, *REFORCO, "bdandrus"])}
    if falta := [n for n, f in gente.items() if not f]:
        sys.exit(f"fichas que esta copia nao tem: {' '.join(falta)}")
    todas = [*gente.values(), *fichas]
    for n in sorted({n for f in todas for n in memorizadas(f)} | {*SOPRO, *GARRAS}):
        if b := l.ler(n, "spl"):
            out[over / f"{n}.spl"] = marca(b, tipo_da_magia(n), 40)
    for n in sorted({n for f in todas for n in mochila(f)}):
        b = l.ler(n, "itm")
        if b and (t := {9: "UVGPOCAO", 0x23: "UVGVARIN"}.get(struct.unpack_from("<H", b, 0x1C)[0])):
            out[over / f"{n}.itm"] = marca(b, t, 56)
    for x in "ceios":  # as armas das garras: o marcador cai no dono a cada golpe que acerta
        if b := l.ler(f"uvds13{x}", "itm"):
            out[over / f"uvds13{x}.itm"] = marca(b, "UVGGARRA", 56)
    out[over / f"{CONT.lower()}.spl"] = marca(l.ler("spwi408", "spl"), "UVGCONTI", 40)
    for k, (n, f) in enumerate((n, f) for n, f in gente.items() if f[0x273] in MAGOS):
        out[over / f"{n}.cre"] = com_efeitos(f, [contingencia(2 * (k % 3 == 2))])
    return out


def lugares(l, quantos):
    """(postos dos aliados, postos dos inimigos) em volta do CAMPO, os inimigos ao norte; os mais perto do meio primeiro"""
    busca = pl.ler_busca(l.ler(f"{AREA}sr".lower(), "bmp"))
    livre = {(x, y) for y, lin in enumerate(busca) for x, z in enumerate(lin) if z not in pl.BLOQUEADO}
    # do campo de batalha, e nao da entrada do mapa: ela fica atras do portao, e a busca nao saia de la
    base = pl.alcance(livre, [min(livre, key=lambda c: pl.dist(pl.centro(c), CAMPO))])
    cabe = [c for c in base if (c[0] + c[1]) % 2 == 0 and {(c[0] + i, c[1] + j) for i in (-1, 0, 1) for j in (-1, 0, 1)} <= base]
    perto = sorted((pl.dist(pl.centro(c), CAMPO), pl.centro(c)) for c in cabe)
    norte = [c for _, c in perto if c[1] < CAMPO[1] - 60][:quantos]
    sul = [c for _, c in perto if c[1] > CAMPO[1] + 60][:quantos]
    if min(len(norte), len(sul)) < quantos:
        sys.exit(f"so cabem {len(sul)} aliados e {len(norte)} inimigos em volta de {CAMPO}")
    return sul, norte


MOTOR = r"""
uvQd, uvPior, uvJan, uvUlt, uvMede, uvPulos = 0, 0, 0, nil, nil, 0
local uvAntes = uvTick
-- um quadro da tela do mundo = uma chamada. Buraco maior que 1,5 s com cena no meio nao e quadro lento: sai como 'salto', e quem julga e o programa
function uvTick()
  local t = Infinity_GetClockTicks()
  -- as duas fotos do discipulo: no quadro em que o sopro sai e, depois dele, no do primeiro golpe de garra que acerta
  if uvEspia == 1 and uvLe('NUVGSOPR') > 0 then uvEspia, uvGolpe = 2, uvLe('NUVGGARR') uvLog('soprou')
  elseif uvEspia == 2 and uvLe('NUVGGARR') > uvGolpe then uvEspia = 3 uvLog('garras') end
  if uvMede then
    if uvUlt and t - uvUlt > 1500 then uvLog('salto ' .. uvMede .. ' ' .. (t - uvUlt)) uvQd, uvPior, uvJan = 0, 0, t
    elseif uvUlt then uvQd = uvQd + 1 if t - uvUlt > uvPior then uvPior = t - uvUlt end
    else uvQd, uvPior, uvJan = 0, 0, t end
    uvUlt = t
    if t - uvJan >= 1000 then uvLog(string.format('quadros %s %.1f %d %d', uvMede, uvQd * 1000 / (t - uvJan), uvPior, t)) uvQd, uvPior, uvJan = 0, 0, t end
  end
  return uvAntes()
end
function uvParaMedir() uvMede, uvUlt = nil, nil end
function uvEu(q, a) uvA('ActionOverride(' .. q .. ',' .. a .. ')') end
function uvVao(x, y)
  for k, q in ipairs(uvEquipe) do uvEu(q, 'ClearActions(Myself)') uvEu(q, 'JumpToPoint([' .. (x + 40 * ((k - 1) % 3) - 40) .. '.' .. (y + 35 * math.floor((k - 1) / 3)) .. '])') end
end
uvEquipe, uvR, uvEstado, uvDesde, uvIni, uvConta = {'Player1', '"UVT0"', '"UVT1"', '"UVT2"', '"UVT3"', '"UVT4"'}, 0, -1, 0, 0, {}
-- uma ordem por pessoa por rodada: magia, varinha e pocao se revezam; o discipulo, que ja entra com as garras, sopra numa rodada e bate na outra ate o sopro sair (dano interrompe), e dai em diante so bate
function uvLuta()
  uvR = uvR + 1
  if uvR == 1 then uvEspia = 1 end
  if uvEspia < 3 then uvEu(uvEquipe[3], 'MoveViewObject(Myself,INSTANT)') end
  for k, q in ipairs(uvEquipe) do
    local m, feito = uvMagias[k], false
    local var = uvVarinhas[k]
    if k ~= 3 and (uvR + k) % 7 == 0 then uvEu(q, 'UseItem("potn52",Myself)') feito = true
    elseif k == 3 and uvR % 2 == 1 and uvLe('NUVGSOPR') == 0 then for _, s in ipairs(uvSopro) do uvEu(q, 'SpellRES("' .. s .. '",NearestEnemyOf(Myself))') end feito = true
    elseif var and uvR % 3 == 0 then uvEu(q, 'UseItem("' .. var[uvR % #var + 1] .. '",NearestEnemyOf(Myself))') feito = true
    elseif m and #m > 0 and uvR % 3 ~= 0 then
      local s = m[(uvR - 1) % #m + 1]
      uvEu(q, 'SpellRES("' .. s[1] .. '",' .. (s[2] == 'eu' and 'Myself' or 'NearestEnemyOf(Myself)') .. ')') feito = true
    end
    if k == 3 and not feito and uvEspia < 3 and uvPulos < 3 then uvPulos = uvPulos + 1 uvEu(q, 'ClearActions(Myself)') uvEu(q, 'JumpToObject(NearestEnemyOf(Myself))') end  -- como quem usa as Asas: a pe, 45 aliados tapam o caminho (30/12)
    uvEu(q, 'AttackOneRound(NearestEnemyOf(Myself))')
  end
  local t = {}
  for _, n in ipairs(uvNomes) do t[#t + 1] = n .. '=' .. uvLe(string.sub('N' .. n, 1, 8)) end
  uvLog('contas ' .. uvR .. ' ' .. table.concat(t, ' '))
end
-- a volta da luta: laco e a fase que se repete, depois a que vem no fim, grava a que grava e recarrega no meio
function uvLaco(laco, grava, depois)
  local t, b = Infinity_GetClockTicks(), uvLe('bd_battle')
  if uvIni == 0 then uvIni = t end
  if b ~= uvEstado then uvEstado, uvDesde, uvVez = b, t, 0 uvLog('estado ' .. b) uvParaMedir() end
  uvN = laco
  if uvLe('bd_plot') > 400 then uvLog('venceu') uvParaMedir() uvN = depois return end
  if t - uvIni > uvPrazo then uvLog('PRAZO no estado ' .. b) uvParaMedir() uvN = depois return end
  uvVez = uvVez + 1
  local luta = b == 12 or b == 22 or b == 32 or b == 42 or b == 13 or b == 23 or b == 33 or b == 27 or b == 37
  if b == 1 then uvPoe('bd_battle', 2)
  elseif b < 5 or b == 14 or b == 24 or b == 34 or b == 36 then if uvVez % 4 == 1 then uvVao(uvFogueira[1], uvFogueira[2]) end
  elseif b == 5 or b == 15 or b == 25 or b == 35 then if uvVez % 4 == 1 then uvA('SetGlobalTimer("bd_new_wave","bd3000",1)') end
  elseif luta then
    if b == 42 and uvVez == 1 and uvPortao then uvVao(uvPortao[1], uvPortao[2]) end
    if not uvMede then uvMede = 'e' .. b end
    if uvVez % 4 == 2 then uvLuta() end
    if b == uvQuando and uvCedo > 0 and not uvGuardou and t - uvDesde > uvCedo then uvGuardou = true uvParaMedir() uvA('SaveGame(1)') uvLog('gravou0') end
    if b == uvQuando and not uvGravou and t - uvDesde > uvAos then
      if uvEspia == 1 then uvLog('sem_sopro') end
      if uvEspia < 3 then uvEspia = 3 uvLog('sem_garras') end
      uvGravou = true uvParaMedir() uvN = grava end
  end
end
function uvPoe(nome, x) uvA('SetGlobal("' .. nome .. '","GLOBAL",' .. x .. ')') end
"""


def extra(l, gente, quando, aos, prazo, portao, cedo=0):
    def tab(xs):
        return "{" + ",".join(xs) + "}"
    magias = ["{}"] + [tab(f"{{'{n}','{a}'}}" for n, a in ordens(l, f)) for _, f in gente]
    varinhas = ["false"] + [tab(f"'{n}'" for n in mochila(f) if n.startswith("wand")) if any(n.startswith("wand") for n in mochila(f)) else "false" for _, f in gente]
    return MOTOR + (f"uvMagias, uvVarinhas = {tab(magias)}, {tab(varinhas)}\nuvSopro, uvGarras = {tab(map(repr, SOPRO))}, {tab(map(repr, GARRAS))}\n"
                    f"uvNomes, uvFogueira, uvPortao = {tab(map(repr, TIPOS))}, {{{FOGUEIRA[0]},{FOGUEIRA[1]}}}, {f'{{{PORTAO[0]},{PORTAO[1]}}}' if portao else 'nil'}\n"
                    f"uvQuando, uvAos, uvPrazo, uvCedo = {quando}, {aos}, {prazo}, {cedo}\n")


def fases(chegada, cedo=0):
    """o comeco, a volta da luta (que se repete), a gravacao no meio com a recarga, e o fim. Os numeros das fases contam de 1"""
    salva = E("SaveGame(1)")
    ini = [(2000, " ".join(E(f'SetGlobal("{n}","GLOBAL",{x})') for n, x in (("Chapter", 10), ("bd_battle", 0), ("bd_plot", 391)))),
           (12000, f"game:SelectAll() uvC:MoveToArea('{AREA}')"), (3000, "uvLog('chegou')"), *chegada]
    laco = len(ini) + 1
    grava, depois = laco + 1, laco + 10
    meio = [(3000, "uvLog('pose') " + E(f'ActionOverride("{AVARIEL}",MoveViewObject(Myself,INSTANT))')),
            (3000, "uvLog('pose2') " + E(f'ActionOverride("{DISCIPULO}",MoveViewObject(Myself,INSTANT))') + f" for _, s in ipairs(uvSopro) do uvEu('\"{DISCIPULO}\"', 'SpellRES(\"' .. s .. '\",NearestEnemyOf(Myself))') end"), (6000, salva), (500, "uvLog('gravou1')"), (1000, E('SetGlobal("UVSUJO","GLOBAL",1)')),
            (12000, f"loadScreen:LoadGame('000000001-(Abdel)-Gravação-Rápida{'-2' if cedo else ''}')"), (6000, salva), (500, "uvLog('gravou2')"), (500, f"uvN = {laco}")]
    fim = [(6000, "uvLog('acabou')"), (6000, salva), (500, "uvLog('gravou3')"), (ef.ASSENTA, E("AdvanceTime(9000)")), (ef.ASSENTA, ""), (6000, salva), (500, "uvLog('fim')")]
    return [(ms, pe.SOLTA + x) for ms, x in [*ini, (1500, f"uvLaco({laco},{grava},{depois})"), *meio, *fim]]


def campo(l):
    """as fases que poem os dois exercitos inteiros no mesmo campo: [(ms, lua)]"""
    maus = sum(ONDAS, [])
    bons = [*CHEFES, *TROPA, *TROPA][:len(maus)]
    sul, norte = lugares(l, max(len(maus), len(bons)))
    cria = lambda q, cs, lado: [E(f'CreateCreature("{n}",[{x}.{y}],{lado})') for n, (x, y) in zip(q, cs)]  # noqa: E731
    novos = [z for par in zip(cria(bons, sul, "N"), cria(maus, norte, "S")) for z in par] + cria(maus, norte, "S")[len(bons):]
    var = [("bd_battle", 42), *((f"bd_battle_team{k}", 0) for k in range(1, 7))]
    return [(1500, " ".join(E(f'SetGlobal("{n}","GLOBAL",{x})') for n, x in var)), (500, f"uvVao({CAMPO[0]},{CAMPO[1] + 60})"), (4000, VESTE),
            *((250, " ".join(novos[k:k + 10])) for k in range(0, len(novos), 10)), (500, f"uvLog('postos {len(bons)} {len(maus)}')")]


def ler(save):
    """{hora, equipe, gente, sujo, mortes}: a ficha de cada um, com os usos [(tipo, segundo)], e o contador de mortes do motor (SPRITE_IS_DEADnome)"""
    g = v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    s = {"hora": struct.unpack_from("<I", g, 8)[0], "equipe": {}, "gente": {}, "sujo": b"UVSUJO" in g, "mortes": {}}
    ov, nv = struct.unpack_from("<II", g, 0x38)
    for x in (g[ov + 84 * i:ov + 84 * (i + 1)] for i in range(nv)):
        if (q := res(x[:32]).upper()).startswith(MORREU):
            s["mortes"][q[len(MORREU):]] = struct.unpack_from("<i", x, 40)[0]
    for r in (g[o + 352 * i:o + 352 * (i + 1)] for i in range(n)):
        vaga, co, ct = struct.unpack_from("<HII", r, 2)
        if vaga < 6:
            f = g[co:co + ct]
            s["equipe"]["EU" if vaga == 0 else res(f[0x280:0x2A0]).upper()] = ef.ler_ficha(f, struct.unpack_from("<HH", r, 0x20))
    a = pas.ler_sav(pas.arquivo(save, "baldur.sav").read_bytes()).get(f"{AREA}.ARE")
    if a:
        o, n = struct.unpack_from("<IH", a, 0x54)
        for i in range(n):
            co, ct = struct.unpack_from("<II", a, o + 272 * i + 0x88)
            if ct:
                f = a[co:co + ct]
                s["gente"][f"{res(f[0x280:0x2A0]).upper()}#{i}"] = ef.ler_ficha(f)
    return s


def vivos_por_nome(s):
    return collections.Counter(q.split("#")[0] for q, f in s["gente"].items() if not f["estado"] & ef.MORTO)


def perdidos(antes, depois):
    """{nome: quantos}: vivos no primeiro save que nao estao vivos no segundo e cuja morte o motor nao contou. O segundo e gravado uns 10 s de jogo depois da recarga, com a luta
    correndo: cair ali e da guerra (02/01/2027: 87 viraram 80, com 7 corpos novos e 7 mortes contadas, os mesmos nomes). Invocado que expira apareceria aqui; nos dois casos nao houve"""
    mortes = collections.Counter({q: n - antes["mortes"].get(q, 0) for q, n in depois["mortes"].items()})
    return dict(vivos_por_nome(antes) - vivos_por_nome(depois) - +mortes)


def usos(s):
    """[(lado, pessoa, tipo, segundo do jogo)]: o marcador diz a hora em que vence, e ela menos DURA e a do uso"""
    out = []
    for q, f in [*s["equipe"].items(), *s["gente"].items()]:
        # o motor nao grava o nome do efeito no campo da fonte: ele esta no de recurso (ler_ficha guarda a fonte), por isso o tipo sai de `marcas`
        out += [("inimigo" if f["ea"] >= 200 else "aliado", q, TIPOS[t], vence // ef.BATIDAS - DURA) for t, vence in f["marcas"]]
    return sorted(out, key=lambda x: x[3])


def com_os_caidos(cedo, meio):
    """os usos de `meio` mais os de quem agiu ate o save de cedo e ja nao esta la. A mesma pessoa conta uma vez: quem tem o mesmo nome e os mesmos usos ate a hora do save de cedo e ela; na duvida, a de mesmo nome"""
    ate, hora, sobra, quem = usos(cedo), cedo["hora"], {}, {}
    de = lambda us: {q: (q.split("#")[0], sorted(u[2:] for u in us if u[1] == q and u[3] <= hora)) for q in sorted({u[1] for u in us})}  # noqa: E731
    for q, x in de(ate).items():
        sobra.setdefault(x[0], []).append((q, x[1]))
    depois = usos(meio)
    for q, (nome, antes) in de(depois).items():
        if antes and (ha := sobra.get(nome)):
            quem[q] = ha.pop(next((k for k, (_, x) in enumerate(ha) if x == antes), 0))[0]
    ja = {}
    for u in ate:
        ja.setdefault(u[1], []).append(u[2:])
    novo = lambda q, t, s: s > hora or s == hora and (t, s) not in ja.get(quem.get(q, q), ())  # noqa: E731  no segundo do save, o que ele nao tem veio depois dele
    nome = lambda q: quem.get(q, f"{q} depois" if "#" in q else q)  # noqa: E731  so quem e da area tem numero que muda; o da equipe e um so
    return sorted([*ate, *((lado, nome(q), t, s) for lado, q, t, s in depois if novo(q, t, s))], key=lambda x: x[3])


def melhor(us, janela):
    """(quando, {lado: {pessoas}}, {lado: Counter dos tipos}) da janela com mais gente do lado que tem menos"""
    best = (-1, 0, {}, {})
    for _, _, _, t0 in us:
        d = [u for u in us if t0 <= u[3] < t0 + janela]
        quem = {q: {u[1] for u in d if u[0] == q} for q in ("aliado", "inimigo")}
        k = min(map(len, quem.values()))
        if k > best[0]:
            best = (k, t0, quem, {q: collections.Counter(u[2] for u in d if u[0] == q) for q in quem})
    return best[1:]


def quadros(log):
    """{trecho: [(quadros por segundo, maior buraco em ms)]} e [(trecho, ms)] dos saltos"""
    out = collections.defaultdict(list)
    for t, q, pior in re.findall(r"UVREF quadros (\w+) ([\d.]+) (\d+)", log):
        out[t].append((float(q), int(pior)))
    return dict(out), [(t, int(ms)) for t, ms in re.findall(r"UVREF salto (\w+) (\d+)", log)]


def totais(log):
    """{tipo: vezes na partida inteira}, dos dois lados, contando quem ja morreu"""
    ult = re.findall(r"UVREF contas \d+ (.*)", log)
    return {TIPOS[k]: int(x) for k, x in re.findall(r"(\w+)=(\d+)", ult[-1])} if ult else {}


def julgar(caso, snaps, log, minimo, cedo=None):
    """([defeitos], [linhas do relatorio])"""
    ruim, diz = [], []
    meio, voltou, acabou, depois = (snaps[k] for k in SNAPS)
    estados = [int(x) for x in re.findall(r"UVREF estado (\d+)", log)]
    diz.append("estados da batalha: " + " ".join(map(str, estados)))
    if "UVREF venceu" not in log:
        ruim.append(f"a batalha nao foi vencida: parou no estado {estados[-1] if estados else '?'}")
    if perdeu := sorted({13, 23, 33, 27, 37} & set(estados)):
        diz.append(f"uma onda passou pela equipe (estados {perdeu}), e a batalha seguiu pelo caminho da retirada")
    us = usos(meio)
    if cedo:
        so_vivos, us = {u[1] for u in us}, com_os_caidos(cedo, meio)
        diz.append(f"agiram ate gravar: {len({u[1] for u in us})} pessoas, contra {len(so_vivos)} que o save do meio ainda guarda")
    for janela, exige in ((JANELA, caso == "tudo"), (RODADA, False)):
        quando, quem, tipos = melhor(us, janela)
        for q in ("aliado", "inimigo"):
            n, t = len(quem.get(q, ())), tipos.get(q, {})
            diz.append(f"melhores {janela} s, lado {q}: {n} pessoas; " + ", ".join(f"{k} {x}" for k, x in t.items()))
            if exige and n < DEZENAS:
                ruim.append(f"so {n} pessoas do lado {q} agiram nos melhores {janela} s; o pedido e de dezenas ({DEZENAS})")
            if exige and (falta := [k for k in PEDIDOS if not t.get(k)]):
                ruim.append(f"lado {q}, nos melhores {janela} s, sem: {', '.join(falta)}")
    if perdidas := re.findall(r"UVREF sem_(sopro|garras)", log):
        diz.append("sem foto na hora certa: " + ", ".join(perdidas))
    tot = totais(log)
    diz.append("usos na partida inteira: " + ", ".join(f"{k} {x}" for k, x in tot.items()))
    ruim += [f"ninguem usou {k} na partida inteira" for k in PEDIDOS if not tot.get(k)]
    # o pedido e usar na luta, com foto: quem prova e a batalha do jogo (`historia`). No `tudo` o discipulo fica debaixo de dezenas de golpes, e dano interrompe o sopro
    if falta := [k for k in ("sopro", "garras e mordida") if not tot.get(k)]:
        (diz if caso == "tudo" else ruim).append("ninguem usou " + " nem ".join(falta) + " na partida inteira" + (": quem prova e a historia" if caso == "tudo" else ""))
    if DISCIPULO in meio["equipe"] and not any(e[5] == APOTEOSE for e in meio["equipe"][DISCIPULO]["efeitos"]):
        ruim.append("o discipulo de dragao esta sem a apoteose na ficha")
    if AVARIEL not in meio["equipe"] or not any(u[1] == AVARIEL for u in us):
        ruim.append("a avariel nao lutou")
    if mais := {q for s in (meio, voltou, acabou) for q, f in {**s["equipe"], **s["gente"]}.items() if sum(m[0] == "UVGCONTI" for m in f["marcas"]) > 1}:
        ruim.append(f"contingencia disparou mais de uma vez em {len(mais)} pessoa(s): a da prova nao e como a do livro")
    # gravar e reler no meio da luta
    if voltou["sujo"]:
        ruim.append("a recarga nao aconteceu")
    if mudou := [q for q, f in meio["equipe"].items() if q not in voltou["equipe"] or ef.outra_ficha(f, voltou["equipe"][q], True, (meio["hora"], voltou["hora"]))]:
        ruim.append("a equipe recarregada nao e a mesma que se gravou: " + ", ".join(mudou))
    vivos = lambda s: sum(vivos_por_nome(s).values())  # noqa: E731
    if some := perdidos(meio, voltou):
        ruim.append("gente que o save guardava viva e a recarga perdeu, sem morte contada: " + ", ".join(f"{q} {n}" for q, n in sorted(some.items())))
    diz.append(f"vivos na area: {vivos(meio)} ao gravar, {vivos(voltou)} depois de recarregar, {vivos(acabou)} no fim; quem caiu entre os dois primeiros o motor contou como morto" + (", menos os do defeito" if some else ""))
    for nome, s in (("fim", acabou), ("depois", depois)):
        if falta := set(meio["equipe"]) - set(s["equipe"]):
            ruim.append(f"{nome}: sumiu da equipe: {sorted(falta)}")
    if depois["hora"] - acabou["hora"] < 9000:
        ruim.append(f"o relogio andou so {depois['hora'] - acabou['hora']} s depois da luta")
    ruim += [f"efeito preso: {r or '(sem nome)'} efeito {op} venceu e ficou em {n} pessoa(s)" for (r, op), n in ef.presos(depois).most_common()]
    ruim += [f"{q} ficou com estado {f['estado']:#x} depois da luta" for q, f in depois["equipe"].items() if f["estado"] & ~meio["equipe"].get(q, f)["estado"] & (ef.MORTO | 0xC0)]
    # desempenho
    qs, saltos = quadros(log)
    todos = [x for xs in qs.values() for x in xs]
    if not todos:
        ruim.append("nenhum quadro medido")
    else:
        for t, xs in sorted(qs.items()):
            diz.append(f"quadros por segundo, {t}: minimo {min(x[0] for x in xs):.0f}, medio {sum(x[0] for x in xs) / len(xs):.0f}, maior espera {max(x[1] for x in xs)} ms, {len(xs)} s medidos")
        media = sum(x[0] for x in todos) / len(todos)
        if media < minimo:
            ruim.append(f"media de {media:.0f} quadros por segundo, abaixo de {minimo:.0f}")
        if (pior := max(x[1] for x in todos)) >= PIOR:
            ruim.append(f"o jogo ficou {pior} ms sem quadro novo")
    if saltos:
        (ruim if caso == "tudo" else diz).append("buraco de mais de 1,5 s sem quadro: " + ", ".join(f"{t} {ms} ms" for t, ms in saltos))
    return ruim, diz


MORREU = "SPRITE_IS_DEAD"
SNAPS = ("gravou1", "gravou2", "gravou3", "fim")


def com_marcas(ficha_original):
    """ef.ler_ficha mais `marcas`: [(marcador, batida em que vence)], pelo campo de recurso do efeito 206"""
    def ler_ficha(f, pos=None):
        x = ficha_original(f, pos)
        o, n = struct.unpack_from("<II", f, 0x2C4)
        x["marcas"] = [(res(f[z + 0x28:z + 0x30]).upper(), struct.unpack_from("<I", f, z + 0x20)[0]) for z in range(o, o + 264 * n, 264)
                       if struct.unpack_from("<I", f, z + 8)[0] == 206 and res(f[z + 0x28:z + 0x30]).upper() in TIPOS]
        return x
    return ler_ficha


ef.ler_ficha = com_marcas(ef.ler_ficha)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=can.BASE)
    ap.add_argument("--caso", default="historia,tudo")
    ap.add_argument("--minimo", type=float, default=20, help="media de quadros por segundo que se aceita: escolha nossa, o pedido so manda medir; o teto do jogo e 30")
    ap.add_argument("--normal", action="store_true", help="sem o Legado de Bhaal")
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--md", type=Path)
    o = ap.parse_args(argv)
    pior, texto = 0, []
    l = Leitor(o.copia)
    for caso in o.caso.split(","):
        if not o.so_comparar:
            gam, gente = partida(l, o.base)
            base = o.destino / f"base-{caso}"
            shutil.rmtree(base, ignore_errors=True)
            base.mkdir(parents=True)
            for x in o.base.iterdir():
                (base / x.name).write_bytes(gam if x.name.lower() == "baldur.gam" else x.read_bytes())
            prazo = 1400 if caso == "historia" else 420
            cedo = 12000 if caso == "tudo" else 0
            fs = fases([(4000, VESTE)] if caso == "historia" else campo(l), cedo)
            ajuda = extra(l, gente, 22 if caso == "historia" else 42, 25000 if caso == "historia" else 36000, prazo * 1000, caso == "historia", cedo)
            n = int(cedo > 0)
            espera = lambda n, k: f"log:UVREF.{n} " * k  # noqa: E731
            longe = prazo // 40 + 2
            passos = (espera("chegou", 3) + "foto:chegou " + espera("(soprou|sem_sopro)", longe) + "foto:sopro foto:sopro2 " + espera("(garras|sem_garras)", longe) + "foto:garras " + espera("pose", longe) + "foto:avariel " + espera("pose2", 2) + "espera:1 foto:discipulo " + espera("gravou1", 2) + f"saves:gravou1,{1 + n} " + espera("gravou2", 3) + f"saves:gravou2,{2 + n} foto:luta2 "
                      + espera("acabou", longe) + "foto:acabou " + espera("gravou3", 2) + f"saves:gravou3,{3 + n} " + espera("fim", 4) + f"saves:fim,{4 + n} foto:fim")
            r = p.rodar(o.copia, o.destino, {caso: fs}, {caso: passos}, base=base, extra=ajuda, ganchos=ef.CONVERSA, juntos=1, ini=(f"Game Options/BD_NIGHTMARE_MODE={int(not o.normal)}",),
                        prazo=2 * prazo + 300, postos=lambda: postos(o.copia.resolve(), l, [f for _, f in gente]))
            print(*(z for z in r[caso] if z.startswith(("ERRO", "PRAZO", "estado", "nao veio"))), sep="\n")
        log = (o.destino / caso / "jogo.log").read_text(errors="replace")
        print(f"== {caso}")
        if n := ef.passou_do_limite(log):
            print(f"SEM PROVA: passou do limite do motor, {n} vezes com 2000 efeitos visuais vivos")
            pior = 2
            continue
        snaps, ultimo = {}, None
        for nome in SNAPS:
            d = o.destino / caso / nome
            if not (s := pe.novo_em(d, ultimo) if d.is_dir() else None):
                break
            snaps[nome], ultimo = ler(s), d
        if len(snaps) < len(SNAPS):
            print(f"SEM PROVA: a partida nao chegou em '{SNAPS[len(snaps)]}'")
            pior = 2
            continue
        cedo = None
        if "UVREF gravou0" in log:  # o primeiro dos saves rapidos do meio
            cedo = ler(min((o.destino / caso / "gravou1").glob("000000001-*"), key=lambda x: x.name))
        elif caso == "tudo":
            print("aviso: sem o save de cedo, quem agiu e caiu fica fora da conta")
        ruim, diz = julgar(caso, snaps, log, o.minimo, cedo)
        print(*diz, *(f"DEFEITO: {x}" for x in ruim), *([] if ruim else ["tudo certo"]), sep="\n")
        f = o.destino / caso / "rodada.json"
        r = json.loads(f.read_text()) if f.is_file() else {}
        jogada = [f"- jogada em {time.strftime('%d/%m/%Y %H:%M', time.localtime(r['fim']))}, na copia {Path(r['jogo']).name}"] if r else []
        texto += [f"## {caso}", "", *jogada, *(f"- {x}" for x in diz), *(f"- **Defeito:** {x}" for x in ruim), ""]
        pior = max(pior, int(bool(ruim)))
    if o.md and texto:
        o.md.write_text("# A guerra do Dragonspear (P303)\n\nGerado por `ferramentas/provar_guerra.py`; o que a prova muda e por que está no começo dele.\n\n" + "\n".join(texto), encoding="utf-8")
    return pior


if __name__ == "__main__":
    sys.exit(main())
