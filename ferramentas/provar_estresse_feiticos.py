#!/usr/bin/env python3
"""provar_estresse_feiticos.py - P180, numa COPIA so desta prova: dois exercitos de conjuradores lancam 100% dos feiticos do jogador, dos dois lados, ao mesmo tempo.

A lista sai dos dados (auditar_feiticos.do_jogador: pergaminhos, faixas de sacerdote e poderes de classe). `armar` poe em cada feitico da COPIA dois efeitos 265 (variavel global):
UVF<n> em quem lanca e UVH<n> em quem recebe. Assim o jogo mesmo diz quais sairam, por lado, e quais acertaram alguem; nada mais no feitico muda. `desarmar` devolve os arquivos.
A cada onda, o lado A (aliado) e o lado B (inimigo) recebem feiticos DIFERENTES que ainda nao sairam do lado deles, ate acabar a lista. Depois o lado B morre, passa mais de um dia,
grava, RECARREGA e grava de novo. Se a equipe anda depois da luta, quem diz e o `andar`.
Uso: python3 provar_estresse_feiticos.py armar|desarmar|listar COPIA
     python3 provar_estresse_feiticos.py provar COPIA DESTINO --resto [--pesadelo]     mais uma partida, so com os feiticos que nessa dificuldade ainda nao sairam dos dois lados
     python3 provar_estresse_feiticos.py andar COPIA DESTINO [--parte normal-3de8,...]     recarrega a ultima gravacao de cada partida ja jogada e manda a equipe andar; ~1 min cada
     python3 provar_estresse_feiticos.py soltar COPIA DESTINO     mata os inimigos: quem ficou no Labirinto sai, e quem ficou parado anda? So as partidas com alguem assim; ~3 min cada
     python3 provar_estresse_feiticos.py cobertura COPIA DESTINO     quantos sairam dos dois lados em cada dificuldade, e quais faltam (0 = nenhum)
     python3 provar_estresse_feiticos.py provar COPIA DESTINO --parte K/N [--gente 45] [--ondas 20] [--semente 180] [--pesadelo] [--so-comparar]     uma partida com 1/N da lista, ~4 min; --pesadelo = Legado de Bhaal
Limite do MOTOR (26/12, lido no executavel e em duas quedas): so cabem 2000 efeitos visuais vivos ao mesmo tempo (CGameObjectArray::Add, numeros 0 a 1999, valendo depois de 15.000 objetos criados na sessao).
Cheio, ele da a um novo o numero de um vivo, e o jogo cai no CGameArea::AIUpdate ou em endereco solto. 190 conjuradores juntos passam disso; partida de verdade nao chega perto. Por isso 45 de cada lado e a lista em partes.
Saida 0 = tudo certo; 1 = feitico que nao saiu, efeito vencido que ficou, gente presa, save que muda ao recarregar; 2 = a partida nao acabou (queda ou trava: ver jogo.log).
"""
import argparse
import collections
import json
import random
import re
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_feiticos as af  # noqa: E402
import posicoes_livres as pl  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_cancoes as can  # noqa: E402
import provar_estresse_itens as pe  # noqa: E402
import provar_passagem as pas  # noqa: E402
import provar_volta as v  # noqa: E402
from lojas_itens import Leitor, res  # noqa: E402

E, AREA, SPL = p.r.eval_, pe.AREA, af.a.SPL
NIVEL, VIDA, ONDA = 20, 3000, 6500
ASSENTA = 25000  # depois do salto de relogio o mundo ainda se atualiza: com 11 s ate gravar, 38 pessoas tinham efeito vencido na ficha e ninguem andava; recarregando, sumia tudo (26/12)
GUARDA = "uv180-antes"  # dentro da copia: os feiticos como eram
QUADRO = 15             # quadros por segundo do relogio do jogo
# a equipe nao pode morrer de vez, porque sem o protagonista o jogo nao grava: imune a morte direta, pedra, prisao, desintegrar, labirinto e palavra de matar. Os 190 da multidao nao tem nada disso.
# 216 e os seis atributos: quem chega a nivel ou atributo zero morre, tenha a vida que tiver. O dano para no 1 de vida pelo efeito 208 (em 26/12 o protagonista morreu com 3018 de vida e a partida acabou na onda 4)
IMUNE = (13, 55, 134, 209, 211, 213, 238, 216, 10, 15, 19, 44, 49, 97)
VIDA_MINIMA = 208
FORA = {"SPCL342": "familiar: provar_familiar.py", "SPWI123": "familiar: provar_familiar.py", "SPWI722": "abre conversa com quem lanca: so a equipe", "IDWI517": "abre conversa com quem lanca: so a equipe",
        "SPWI424": "abre o mapa (efeito 239) e para o mundo", "SPPR415": "abre o mapa (efeito 239) e para o mundo"}  # as duas ultimas: aviso do nucleo, censo do P179
# sequenciador (257) e contingencia (234) abrem a tela de magias de quem lanca; quem nao e da equipe nao tem ficha nela, e em 26/12 (03h23) o menu derrubou o jogo
FORA |= dict.fromkeys(("OHPMYS6", "SPWI420", "SPWI710", "SPWI809", "SPWI617", "SPWI908"), "abre a tela de magias de quem lanca: so a equipe")
# o efreeti que um dos feiticos chama abre conversa e o mundo para ate a resposta (26/12, parte 4 presa na onda 4): responde a ultima, "volte para onde veio"
CONVERSA = {"name 'WORLD_DIALOG_CONFIRM'": "uvFala()"}
ENCARCERADO = 211       # quem esta encarcerado fica fora do tempo: os efeitos dele nao vencem, e e assim que o feitico funciona
LABIRINTO = 213         # o mesmo, mas acaba sozinho: enquanto dura o motor soma um 213 e um 312 por rodada, e nada vence (26/12)
# no Labirinto de tempo fixo (tipo 1) quem solta e o 212, e o motor le o combate da area antes: em luta e com mais de 3 criaturas ativas ele poe outro 213 de 4 s, quantas vezes for preciso (CGameEffectFreedom::ApplyEffect, 28/12)
LIBERDADE = 212
MORTO = 0x800
UMA_VEZ = {12, 146, 172, 174, 326}  # dano, lancar feitico, tirar feitico, som, lancar se: disparam e saem da ficha; em 15.848 fichas gravadas nenhum ficou permanente, com 7.730 esperando a hora (30/12)
BATIDAS = 15             # por segundo: a hora de vencer de um efeito esta em batidas, a do save em segundos
SNAPS = ("comeco", "lutou", "venceu", "recarregou")
ESTADO = 0x20           # estados gravados na ficha (morto, pedra, congelado...)


def marca(b, i):
    """o feitico com UVF<i> em quem lanca e UVH<i> em quem recebe, em toda habilidade; o resto igual byte a byte"""
    b = bytes(b)
    oh, nh, oe = struct.unpack_from("<IHI", b, 0x64)
    ng = struct.unpack_from("<H", b, 0x70)[0]
    jg = struct.unpack_from("<H", b, 0x6E)[0]
    total = (len(b) - oe) // 48
    efs = [b[oe + 48 * k:oe + 48 * (k + 1)] for k in range(total)]

    def conta(alvo, nome):
        return struct.pack("<HBBiIBBIBB8sIIiII", 265, alvo, 0, 1, 0, 1, 0, 0, 100, 0, nome.encode(), 0, 0, 0, 0, 0)
    novos, cab = [], bytearray(b[:oe])
    glob = efs[jg:jg + ng]
    struct.pack_into("<HH", cab, 0x6E, 0, ng)
    novos += glob
    for k in range(nh):
        z = oh + 40 * k
        n, j = struct.unpack_from("<HH", cab, z + 0x1E)
        meus = [conta(1, f"UVF{i:04d}"), conta(2, f"UVH{i:04d}"), *efs[j:j + n]]
        struct.pack_into("<HH", cab, z + 0x1E, len(meus), len(novos))
        novos += meus
    return bytes(cab) + b"".join(novos)


def lista(copia):
    """[(feitico, alvo da habilidade no nivel 20, hostil)] na ordem do numero dele"""
    x, out = af.Feiticos(copia), []
    for n in sorted(x.do_jogador()):
        if n in FORA or not x.tem(n, SPL):
            continue
        b = x.k.pega(n, SPL)
        o, c = struct.unpack_from("<IH", b, 0x64)
        if c:
            z = max((o + 40 * k for k in range(c) if struct.unpack_from("<H", b, o + 40 * k + 0x10)[0] <= NIVEL), default=o)
            out.append((n, b[z + 0xC], bool(struct.unpack_from("<I", b, 0x18)[0] & 0x400)))
    return out


def armar(copia):
    if not copia.name.startswith("_prova"):
        sys.exit("so numa copia chamada _prova-*")
    guarda, over = copia / GUARDA, copia / "override"
    if guarda.exists():
        desarmar(copia)
    x, ls = af.Feiticos(copia), lista(copia)
    tem = {f.name.upper(): f for f in over.iterdir() if f.suffix.lower() == ".spl"}
    guarda.mkdir()
    (guarda / "lista.json").write_text(json.dumps(ls))
    novos = []
    for i, (n, *_) in enumerate(ls):
        b, f = x.k.pega(n, SPL), tem.get(f"{n}.SPL")
        if f:
            (guarda / f.name).write_bytes(f.read_bytes())
        else:
            f = over / f"{n.lower()}.spl"
            novos.append(f.name)
            (guarda / "novos.json").write_text(json.dumps(novos))
        f.write_bytes(marca(b, i))
    print(f"{len(ls)} feiticos marcados, {len(FORA)} de fora")
    return 0


def desarmar(copia):
    guarda = copia / GUARDA
    if not guarda.exists():
        return 0
    for f in guarda.glob("*.[sS][pP][lL]"):
        f.replace(copia / "override" / f.name)
    novos = guarda / "novos.json"
    for n in json.loads(novos.read_text()) if novos.exists() else []:
        (copia / "override" / n).unlink(missing_ok=True)
    for f in guarda.iterdir():
        f.unlink()
    guarda.rmdir()
    return 0


def imune(op):
    """efeito 101 permanente"""
    return permanente(101, 0, op)


def permanente(op, p1, p2):
    """efeito permanente em si mesmo, no formato da ficha"""
    e = bytearray(264)
    struct.pack_into("<IIIiII", e, 8, op, 1, 0, p1, p2, 9)
    struct.pack_into("<HH", e, 0x24, 100, 0)
    return bytes(e)


def conjurador(ficha, nome, ea, efeitos=()):
    """a ficha como mago/clerigo 20/20, sem item nem roteiro, com vida de sobra para lancar mais de uma vez"""
    f = bytearray(pe.vestir(ficha, [], nome, ea) if ea is not None else pe.vestir(ficha, [], nome))
    f[0x234:0x237] = bytes((NIVEL, NIVEL, 1))
    f[0x273] = 14
    struct.pack_into("<HH", f, 0x24, VIDA, VIDA)
    f[0x238], f[0x23A], f[0x23B], f[0x23C], f[0x23D], f[0x23E] = (18,) * 6
    struct.pack_into("<II", f, 0x2C4, len(f), len(efeitos))
    return bytes(f) + b"".join(efeitos)


def montar(base, l, gente, sorte):
    """{arquivo: conteudo} da partida: a equipe, o lado A a esquerda e o lado B a direita dela"""
    g = v.gam_de(base).read_bytes()
    o, _ = struct.unpack_from("<II", g, 0x20)
    x0, y0 = struct.unpack_from("<HH", g, o + 0x20)
    eu, escudo = can.equipe(base)[1], [*(imune(z) for z in IMUNE), permanente(VIDA_MINIMA, 1, 0)]
    reg = g[o:o + 352]
    novo = bytearray(v.montar(g, [(reg, conjurador(eu, None, None, escudo))] * 5))
    no, _ = struct.unpack_from("<II", novo, 0x20)
    meu = conjurador(eu, None, None, escudo)
    struct.pack_into("<II", novo, no + 4, len(novo), len(meu))
    novo += meu
    sav = pas.arquivo(base, "baldur.sav").read_bytes()
    are = pas.ler_sav(sav)[f"{AREA}.ARE"]
    livres, alcanca = pl.candidatas(pl.ler_busca(l.ler(f"{AREA}sr".lower(), "bmp")), pl.ler_area(are))[:2]
    perto = sorted((pl.dist(pl.centro(c), (x0, y0)), pl.centro(c)) for c in set(livres) & set(alcanca) if (c[0] + c[1]) % 2 == 0)
    postos = [c for d, c in perto if d > 140][:2 * gente]
    if len(postos) < 2 * gente:
        sys.exit(f"so cabem {len(postos)} pessoas em {AREA}")
    postos.sort()  # da esquerda para a direita: a linha de frente fica no meio
    lados = [sorte.sample(z, gente) for z in (postos[:gente], postos[gente:])]
    multidao = [(conjurador(eu, f"UV{q}{k:03d}", ea), *c) for q, ea, cs in (("A", 4, lados[0]), ("B", 255, lados[1])) for k, c in enumerate(cs)]
    return {"BALDUR.gam": bytes(novo), "BALDUR.SAV": pas.por_no_sav(pe.tirar_do_sav(sav, f"{AREA}.ARE"), f"{AREA}.ARE", pe.povoar(are, multidao))}


LUA = r"""
uvJanelas = 0
-- sequenciador e contingencia abrem a janela deles seja quem for que lance, e com ela aberta o mundo para: cancelar, como o jogador faria
function uvFecha()
  if Infinity_IsMenuOnStack('MAGE_CHOOSE_CONTINGENCY') then
    Infinity_PopMenu() mageScreen:CancelSequencingSpells() e:SelectEngine(worldScreen)
    uvJanelas = uvJanelas + 1
    uvLog('janela ' .. uvJanelas)
  end
end
function uvPoe(nome, x) uvA('SetGlobal("' .. nome .. '","GLOBAL",' .. x .. ')') end
-- le o que saiu na onda passada e manda a proxima: nunca o mesmo feitico nos dois lados da mesma onda, senao a variavel nao diria de quem foi
function uvOnda(k)
  for i, lado in pairs(uvOrdem) do
    if uvLe(string.format('UVF%04d', uvS[i][4])) > 0 then uvFeito[lado][i] = k uvPoe(string.format('UVF%04d', uvS[i][4]), 0) end
  end
  uvOrdem = {}
  local falta = {}
  for _, lado in ipairs({'A', 'B'}) do
    local quer, outro = {}, uvOrdem
    for z = 0, #uvS do
      local i = lado == 'A' and z or #uvS - z
      if uvS[i] and not uvFeito[lado][i] and not outro[i] and #quer < uvGente then quer[#quer + 1] = i end
    end
    falta[lado] = 0
    for i = 0, #uvS do if not uvFeito[lado][i] then falta[lado] = falta[lado] + 1 end end
    -- acabando a lista, o mesmo feitico vai para varias pessoas: quem dorme ou ja morreu nao lanca
    if #quer > 0 then for n = 0, uvGente - 1 do
      local i = quer[(n + k) % #quer + 1]
      local s = uvS[i]
      local quem = string.format('UV%s%03d', lado, n)
      local alvo = quem
      if s[2] ~= 5 and s[2] ~= 7 then
        local la = (s[3] or s[2] == 4) and (lado == 'A' and 'B' or 'A') or lado
        alvo = string.format('UV%s%03d', la, (n + k * 7 + 1) % uvGente)
      end
      uvOrdem[i] = lado
      if #quer < uvGente or k > 8 then uvA('ActionOverride("' .. quem .. '",ClearActions(Myself))') end
      uvA('ActionOverride("' .. quem .. '",ForceSpellRES("' .. s[1] .. '","' .. alvo .. '"))')
    end end
  end
  uvLog('onda ' .. k .. ' falta A ' .. falta.A .. ' B ' .. falta.B)
end
function uvConta()
  for _, lado in ipairs({'A', 'B'}) do
    local t = {}
    for i = 0, #uvS do if not uvFeito[lado][i] then t[#t + 1] = uvS[i][1] end end
    for i = 1, #t, 12 do uvLog('faltou ' .. lado .. ' ' .. table.concat(t, ' ', i, math.min(i + 11, #t))) end
  end
  local t = {}
  for i = 0, #uvS do if uvLe(string.format('UVH%04d', uvS[i][4])) == 0 then t[#t + 1] = uvS[i][1] end end
  for i = 1, #t, 12 do uvLog('sem alvo ' .. table.concat(t, ' ', i, math.min(i + 11, #t))) end
  uvLog('contado')
end
"""


def da_parte(ls, parte):
    """[(numero na lista inteira, feitico, alvo, hostil)] da parte 'K/N': um a cada N, para toda parte ter de todo nivel. O numero e o do contador que o `armar` pos no arquivo"""
    k, n = map(int, parte.split("/"))
    if not 1 <= k <= n:
        sys.exit(f"parte {parte}: K vai de 1 a N")
    return [(i, *z) for i, z in enumerate(ls)][k - 1::n]


def passou_do_limite(log):
    """quantas vezes o motor deu a um efeito visual o numero de outro ainda vivo"""
    return len(re.findall(r"we had to search 2000 entries", log))


def destinos(casas, multidao, eu, quantos=4):
    """pontos para a equipe andar depois da luta: centro de casa, a 60 ou mais da multidao e do comeco, separados entre si, do mais perto ao mais longe"""
    out = []
    for q in sorted((pl.centro(c) for c in casas), key=lambda q: (pl.dist(q, eu), q)):
        if pl.dist(q, eu) >= 60 and all(pl.dist(q, z) >= 60 for z in multidao) and all(pl.dist(q, z) >= 100 for z in out):
            out.append(q)
            if len(out) == quantos:
                break
    return out


def extra(ls, gente):
    """ls: a saida de da_parte"""
    s = ",".join(f"[{k}]={{'{n.lower()}',{alvo},{'true' if h else 'false'},{i}}}" for k, (i, n, alvo, h) in enumerate(ls))
    return LUA + f"uvS, uvGente, uvOrdem, uvFeito = {{{s}}}, {gente}, {{}}, {{A={{}}, B={{}}}}\n"


def fases(gente, ondas):
    salva = E("SaveGame(1)")
    fs = [(1500, "uvA('ClearActions(Player1)')"), (4500, salva), (500, "uvLog('comeco')")]
    for k in range(1, ondas + 1):
        fs += [(500, f"uvOnda({k})")] + [(500, "")] * (ONDA // 500 - 1)  # olha a janela do sequenciador a cada meio segundo
    fs += [(500, "uvOnda(99) uvOrdem = {}"), (500, "uvConta()"), (6000, salva), (500, "uvLog('lutou')"),
           (3000, f"for n = 0, {gente - 1} do for _, q in ipairs({{'A','B'}}) do uvA('ActionOverride(\"UV'..q..string.format('%03d', n)..'\",ClearActions(Myself))') end end"),
           (5000, f"for n = 0, {gente - 1} do uvA('ActionOverride(\"UVB'..string.format('%03d', n)..'\",Kill(Myself))') end"),
           # UM salto so: dois seguidos (ou dois descansos) deixam efeito vencido em gente da area mesmo sem luta; um, nao. Esse caso se prova a parte, em provar_tempo_parado.py (26/12)
           (5000, ""), (ASSENTA, E("AdvanceTime(9000)")), (ASSENTA, ""), (9000, ""), (5000, salva), (500, "uvLog('venceu')"),
           (1000, E('SetGlobal("UVSUJO","GLOBAL",1)')), (12000, "loadScreen:LoadGame('000000001-(Abdel)-Gravação-Rápida-3')"), (5000, salva), (500, "uvLog('fim')")]
    return [(ms, "uvFecha() " + pe.SOLTA + x) for ms, x in fs]


def ler_ficha(f, pos=None):
    o, n = struct.unpack_from("<II", f, 0x2C4)
    es = []
    for z in range(o, o + 264 * n, 264):
        op, _, _, p1, p2, modo, vence = struct.unpack_from("<IIIiIII", f, z + 8)
        es.append((op, p1, p2, modo, vence, res(f[z + 0x8C:z + 0x94]).upper()))
    return {"efeitos": es, "estado": struct.unpack_from("<I", f, ESTADO)[0], "vida": struct.unpack_from("<H", f, 0x24)[0], "ea": f[0x270], "pos": pos}


def ler(save):
    g = v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    equipe = {}
    for r in (g[o + 352 * i:o + 352 * (i + 1)] for i in range(n)):
        vaga, co, ct = struct.unpack_from("<HII", r, 2)
        if vaga < 6:
            f = g[co:co + ct]
            equipe["EU" if vaga == 0 else res(f[0x280:0x2A0]).upper()] = ler_ficha(f, struct.unpack_from("<HH", r, 0x20))
    a = pas.ler_sav(pas.arquivo(save, "baldur.sav").read_bytes())[f"{AREA}.ARE"]
    o, n = struct.unpack_from("<IH", a, 0x54)
    gente, outros = {}, collections.Counter()
    for i in range(n):
        co, ct = struct.unpack_from("<II", a, o + 272 * i + 0x88)
        if ct:
            f = a[co:co + ct]
            nome = res(f[0x280:0x2A0]).upper()
            if re.fullmatch(r"UV[AB]\d{3}", nome):
                gente[nome] = ler_ficha(f)
            else:
                outros[nome or res(a[o + 272 * i + 0x80:o + 272 * i + 0x88]).upper()] += 1
    return {"hora": struct.unpack_from("<I", g, 8)[0], "equipe": equipe, "gente": gente, "outros": outros}


def presos(s, folga=60):
    """{(feitico, efeito): quantas pessoas} de efeito com hora de vencer que ja passou e continua na ficha"""
    c = collections.Counter()
    for f in [*s["equipe"].values(), *s["gente"].values()]:
        if any(e[0] in (ENCARCERADO, LABIRINTO) for e in f["efeitos"]):
            continue
        c.update({(r, op) for op, _, _, modo, vence, r in f["efeitos"] if modo in (0, 0x1000) and 0 < vence < (s["hora"] - folga) * QUADRO})
    return c


def para_sempre(s, antes):
    """{feitico: efeitos} do que ficou sem hora de vencer e nao havia no comeco: e o que o texto do feitico tem de avisar"""
    out = {}
    for q, f in [*s["equipe"].items(), *s["gente"].items()]:
        tinha = {(op, r) for op, _, _, _, _, r in {**antes["equipe"], **antes["gente"]}[q]["efeitos"]}
        for op, _, _, modo, _, r in f["efeitos"]:
            if modo not in (0, 0x1000) and (op, r) not in tinha:
                out.setdefault(r, set()).add(op)
    return out


def no_labirinto(s):
    return {q for q, f in [*s["equipe"].items(), *s["gente"].items()] if any(e[0] == LABIRINTO for e in f["efeitos"])}


def solta_marcada(f, hora):
    """o motor ja marcou a hora de tirar esta pessoa do Labirinto?"""
    return any(e[0] == LIBERDADE and e[4] > hora * BATIDAS for e in f["efeitos"])


def em_paz(antes, saves):
    """(saida, frase) do `soltar`. saves: duas gravacoes depois de matar os inimigos e duas depois de mandar andar (o jogo so guarda quatro gravacoes rapidas e gira). Equipe morta, relogio parado ou vida que cai entre as duas = nao houve paz, e a partida nao prova"""
    if len(saves) != 4:
        return 2, f"SEM PROVA, gravou {len(saves)} de 4 vezes"
    um, dois = saves[:2]
    if mortos := sorted(q for s in saves for q, f in s["equipe"].items() if f["estado"] & MORTO or not 0 < f["vida"] < 0x8000):
        return 2, f"SEM PROVA, morreu gente da equipe: {' '.join(sorted(set(mortos)))}"
    if dois["hora"] - um["hora"] < 10:
        return 2, "SEM PROVA, o relogio do jogo parou"
    if apanhou := sorted(q for q, f in um["equipe"].items() if q in dois["equipe"] and dois["equipe"][q]["vida"] < f["vida"]):
        return 2, f"SEM PROVA, o combate nao acabou: ainda batiam em {' '.join(apanhou)}"
    estavam, ruim = no_labirinto(antes), []
    if ficou := estavam & no_labirinto(dois):
        ruim.append(f"nao saiu do Labirinto: {' '.join(sorted(ficou))}")
    if presos_ := parados(dois["equipe"], [s["equipe"] for s in saves[2:]]):
        ruim.append(f"nao andou: {' '.join(presos_)}")
    return (1, "em paz, " + "; ".join(ruim)) if ruim else (0, f"em paz, a equipe inteira andou; {len(estavam)} de {len(estavam)} sairam do Labirinto")


def outra_ficha(a, b, luta=False, janela=(0, 0)):
    """a ficha `b`, de segundos depois da recarga, contradiz a `a` gravada? Sumir o que tem fim (hora marcada, ou as batidas contadas do 333) e o mundo andando; surgir efeito, sumir permanente ou mudar de estado nao. luta: ha inimigo de pe, entao a vida pode cair, e so cair, e golpe novo deixa efeito com hora de acabar: outra hora, porque o que estava no save volta com a mesma"""
    golpe = [e for e in b["efeitos"] if luta and e[3] in (0, 0x1000) and e not in a["efeitos"]]
    horas = {e[4:] for e in golpe}  # o som (ou outro disparo) do fim do golpe novo chega com ele, marcado para a mesma hora
    golpe += [e for e in b["efeitos"] if e[0] in UMA_VEZ and e[3] == 7 and e[4:] in horas and e not in a["efeitos"]]
    if luta:  # a Flecha Acida deixa um dano marcado para cada rodada, cada um com a sua hora: vale o feitico, se ele chegou agora com efeito de prazo (guerra, 02/01/2027)
        novos = {e[5] for e in golpe if e[3] in (0, 0x1000) and e[5]} - {e[5] for e in a["efeitos"]}
        golpe += [e for e in b["efeitos"] if e[0] == 12 and e[3] == 7 and e[5] in novos and e not in golpe]
        # a barreira de tempo 1 entra na ficha quando a condicao vale e sai quando deixa de valer; o motor refaz a pergunta a cada magia (provar_barreira_gravada.py, 02/01/2027)
        a, b = ({**f, "efeitos": [e for e in f["efeitos"] if not (e[0] in (318, 324) and e[3] == 1)]} for f in (a, b))
    tem = lambda f: collections.Counter(e[:4] + e[5:] for e in f["efeitos"])  # noqa: E731
    # o que dispara uma vez so, marcado para o fim do feitico (modo 7), dispara e sai; janela: (hora de gravar, hora de reler). Outro efeito desse modo teria de ficar
    tocou = collections.Counter(e[:4] + e[5:] for e in a["efeitos"] if e[0] in UMA_VEZ and e[3] == 7 and janela[0] * BATIDAS < e[4] <= (janela[1] + 1) * BATIDAS)
    sumiu = [e for e in (tem(a) - tem(b) - tocou).elements() if e[3] not in (0, 0x1000) and e[0] != 333]
    if luta:  # dissipado no meio da luta (inquisidor inimigo, 30/12): os efeitos com hora do feitico saem todos, e o som do fim dele junto. Se sobrou algum, o som tinha de ficar
        tinha, tem_ainda = ({e[4:] for e in f["efeitos"] if e[3] in (0, 0x1000)} for f in (a, b))  # (hora, feitico): o que nao se dissipa vence noutra hora
        foi = collections.Counter(e[:4] + e[5:] for e in a["efeitos"] if e[0] == 174 and e[3] == 7 and e[4:] in tinha - tem_ainda)
        sumiu = list((collections.Counter(sumiu) - foi).elements())
    fogo = any(e[0] == 333 or e[3] in (0, 0x1000) for e in tem(a))
    return bool(sumiu or tem(b) - tem(a) - tem({"efeitos": golpe}) or a["estado"] != b["estado"] or a["vida"] != b["vida"] and not (fogo or luta and b["vida"] < a["vida"]))


def jogadas(destino, dif, ls):
    """[(nomes da lista daquela partida, texto do log)] de uma dificuldade so: K de N e os restos"""
    out = []
    for f in sorted(destino.glob(f"{dif}-*/jogo.log")):
        if m := re.fullmatch(dif + r"-(\d+)de(\d+)", f.parent.name):
            nomes = {n for _, n, *_ in da_parte(ls, f"{m[1]}/{m[2]}")}
        elif re.fullmatch(dif + r"-resto\d*", f.parent.name) and (q := f.parent / "lista.txt").exists():
            nomes = set(q.read_text().split())
        else:
            continue
        out.append((nomes, f.read_text(errors="replace")))
    return out


def inteiras(js):
    """so as que foram ate a ultima gravacao, sem passar do limite do motor"""
    return [(ns, x) for ns, x in js if "UVREF contado" in x and "UVREF fim" in x and not passou_do_limite(x)]


def do_log(log, q):
    return {n.upper() for m in re.findall(rf"UVREF {q} (.*)", log) for n in m.split()}


def resto(ls, js):
    """[(numero, feitico, alvo, hostil)] do que nao saiu do lado A ou nao saiu do lado B em partida inteira nenhuma. js: a saida de jogadas"""
    saiu = {q: set().union(*(ns - do_log(x, f"faltou {q}") for ns, x in inteiras(js))) for q in "AB"}
    return [(i, *z) for i, z in enumerate(ls) if z[0] not in saiu["A"] & saiu["B"]]


def sem_alvo_nunca(ls, js):
    acertou = set().union(*(ns - do_log(x, "sem alvo") for ns, x in inteiras(js)))
    return [z[0] for z in ls if z[0] not in acertou]


def proximo_resto(destino, dif):
    k = 1
    while (destino / (nome := f"{dif}-resto{k if k > 1 else ''}")).exists() or any((destino / f"{dif}-resto{n}").exists() for n in range(k + 1, k + 9)):
        k += 1
    return nome


def ultimo_resto(destino, dif):
    """(caso, nomes dos feiticos) do ultimo resto jogado, para rejulgar os saves dele; (None, []) se nenhum foi jogado"""
    ks = [(int(m[1] or 1), f.parent) for f in destino.glob(f"{dif}-resto*/lista.txt") if (m := re.fullmatch(dif + r"-resto(\d*)", f.parent.name))]
    return (max(ks)[1].name, (max(ks)[1] / "lista.txt").read_text().split()) if ks else (None, [])


def conferir(snaps, faltou):
    """[problema]"""
    ruim = [f"lado {q}: {len(ns)} feitico(s) nao sairam: {' '.join(ns[:30])}" for q, ns in faltou.items() if ns]
    a, vc, re_ = snaps["comeco"], snaps["venceu"], snaps["recarregou"]
    if (vc["hora"] - snaps["lutou"]["hora"]) < 9000:
        ruim.append(f"o relogio andou so {vc['hora'] - snaps['lutou']['hora']} s depois da luta: o tempo ficou preso, ou a prova nao o fez passar")
    for nome in ("venceu", "recarregou"):
        s = snaps[nome]
        if falta := set(a["equipe"]) - set(s["equipe"]):
            ruim.append(f"{nome}: sumiu da equipe: {sorted(falta)}")
        ruim += [f"{nome}: {r or '(sem nome)'} efeito {op} venceu e ficou em {n} pessoa(s)" for (r, op), n in presos(s).most_common()]
        for q, f in s["equipe"].items():
            if q in a["equipe"] and f["estado"] & ~a["equipe"][q]["estado"]:
                ruim.append(f"{nome}: {q} com estado {f['estado']:#x} que nao tinha no comeco")
    luta = any(f["ea"] >= 200 and not f["estado"] & MORTO for f in vc["gente"].values())
    # com o combate andando o motor segura no Labirinto quem ele mesmo ja marcou para soltar: esse se cobra no `soltar`, sem luta
    ficou = {q for q in no_labirinto(snaps["lutou"]) & no_labirinto(vc) if not (luta and solta_marcada({**vc["equipe"], **vc["gente"]}[q], vc["hora"]))}
    if ficou:
        ruim.append(f"entrou no Labirinto na luta e nao voltou: {sorted(ficou)}")
    if mudou := [q for q, f in vc["equipe"].items() if q in re_["equipe"] and outra_ficha(f, re_["equipe"][q], luta, (vc["hora"], re_["hora"]))]:
        ruim.append("recarregou: a equipe nao e a mesma que se gravou: " + ", ".join(mudou))
    return ruim


def ordens(pontos, nomes, rodadas=3):
    """a equipe inteira anda junta, cada um para um ponto: com uma pessoa so, o protagonista parado na boca de um beco da muralha a prendia (26/12). Grava depois de cada ordem"""
    quem = ["Player1" if q == "EU" else f'"{q}"' for q in nomes]
    fs = [(3000, "uvLog('comeca')")]
    for k in range(rodadas):
        fs.append((10000, " ".join(E(f"ActionOverride({q},{z})") for m, q in enumerate(quem)
                                   for z in ("ClearActions(Myself)", "MoveToPoint([{}.{}])".format(*pontos[(k + m) % len(pontos)])))))
        fs.append((5000, E("SaveGame(1)")))
    return [*fs, (500, "uvLog('fim')")]


def parados(antes, saves, perto=50):
    """quem nao saiu do lugar em nenhuma das gravacoes. Quem julga e a posicao no save: o MoveToPoint nunca se da por encerrado, nem com gente sa parada no ponto exato (26/12).
    Todo destino fica a 60 ou mais do comeco de todos: 50 separa quem andou (e talvez voltou) de quem so se mexeu no canto (27/12)"""
    return sorted(q for q, f in antes.items() if not any(q in s and pl.dist(f["pos"], s[q]["pos"]) >= perto for s in saves))


def pares(antes, presos):
    """[(lugar de quem andou, lugar do parado)]; None = falta gente que andou para trocar com todos. Troca com quem esta MAIS LONGE dos parados:
    em 28/12 o protagonista foi para o lugar de quem so tinha se mexido dentro do mesmo corredor sem saida, e a troca nao provou nada"""
    livres = sorted((q for q in antes if q not in presos), key=lambda q: -min((pl.dist(antes[q]["pos"], antes[x]["pos"]) for x in presos), default=0))
    return [(antes[a]["pos"], antes[b]["pos"]) for a, b in zip(livres, presos)] if len(livres) >= len(presos) else None


def trocar(save, ps):
    """na gravacao, quem esta num lugar do par vai para o outro; nada mais muda"""
    f = v.gam_de(save)
    g = bytearray(f.read_bytes())
    vai = {x: y for a, b in ps for x, y in ((a, b), (b, a))}
    o, n = struct.unpack_from("<II", g, 0x20)
    for r in range(o, o + 352 * n, 352):
        pos = struct.unpack_from("<HH", g, r + 0x20)
        if struct.unpack_from("<H", g, r + 2)[0] < 6 and pos in vai:
            struct.pack_into("<HH", g, r + 0x20, *vai[pos])
    f.write_bytes(g)


def veredito(antes, depois):
    """(saida, frase): parados na primeira ida e na ida com os lugares trocados (None = nao houve ou nao gravou)"""
    if depois is None:
        return 2, f"SEM PROVA, nao sairam do lugar e a troca nao foi jogada: {' '.join(antes)}"
    if dele := sorted(set(antes) & set(depois)):
        return 1, f"nao sairam do lugar, nem noutro lugar: {' '.join(dele)}"
    return 0, f"a equipe inteira andou; {' '.join(antes)} so depois de trocar de lugar: e o ponto do mapa, nao a pessoa" + (f" (la ficou {' '.join(depois)})" if depois else "")


def pontos_livres(livre, save, eq, n):
    """seis destinos para a equipe naquela gravacao"""
    are = pl.ler_area(pas.ler_sav(pas.arquivo(save, "baldur.sav").read_bytes())[f"{AREA}.ARE"])
    livres, alcanca = pl.candidatas(livre, are)[:2]
    pts = destinos(set(livres) & set(alcanca), [*are["gente"], *(z["pos"] for z in eq.values())], eq["EU"]["pos"], 6)
    if not pts:
        sys.exit(f"{n}: sem lugar livre em {AREA} para a equipe andar")
    return pts


def andar(copia, destino, so=()):
    """a equipe anda depois de cada luta ja jogada? Recarrega a ultima gravacao dela, com os inimigos que sobraram, e da tres ordens a cada um. ~1 min por partida, e mais 1 se alguem ficar parado"""
    l, d, bases, pts = Leitor(copia), destino / "andar", {}, {}
    livre = pl.ler_busca(l.ler(f"{AREA}sr".lower(), "bmp"))
    for f in sorted(destino.glob("*-*/jogo.log")):
        n = f.parent.name
        if not re.fullmatch(r"(normal|pesadelo)-(\d+de\d+|resto\d*)", n) or so and n not in so or not inteiras([((), f.read_text(errors="replace"))]):
            continue
        bases[n] = d / "base" / n
        shutil.rmtree(bases[n], ignore_errors=True)
        shutil.copytree(pe.novo_em(f.parent / "fim", f.parent / "venceu"), bases[n])
        pts[n] = pontos_livres(livre, bases[n], ler(bases[n])["equipe"], n)
    if not bases:
        print("SEM PROVA: nenhuma partida inteira em", destino)
        return 2

    def jogar(base):
        """{partida: parados, ou None se nao gravou as tres vezes}"""
        casos = {n: ordens(pts[n.removesuffix("-troca")], ler(b)["equipe"]) for n, b in base.items()}
        p.rodar(copia, d, casos, dict.fromkeys(casos, "log:UVREF.fim " * 4 + "saves:s,3 foto:fim"), base=base, extra=extra([], 0), ganchos=CONVERSA, juntos=1, prazo=240)
        saves = {n: sorted((d / n / "s").glob("000000001-*")) for n in base}
        return {n: parados(ler(b)["equipe"], [ler(s)["equipe"] for s in saves[n]]) if len(saves[n]) >= 3 else None for n, b in base.items()}

    um, trocas = jogar(bases), {}
    for n, ruim in um.items():
        if ruim and (ps := pares(ler(bases[n])["equipe"], ruim)):
            trocas[f"{n}-troca"] = b = d / "base" / f"{n}-troca"
            shutil.rmtree(b, ignore_errors=True)
            shutil.copytree(bases[n], b)
            trocar(b, ps)
    dois, pior = jogar(trocas) if trocas else {}, 0
    for n, ruim in um.items():
        s, frase = (2, "SEM PROVA, nao gravou") if ruim is None else veredito(ruim, dois.get(f"{n}-troca")) if ruim else (0, "a equipe inteira andou")
        print(f"{n}:", frase)
        pior = max(pior, s)
    return pior


def encanto(f, hora):
    """segundos ate a pessoa voltar a mandar em si: encantada (5), ela toma os amigos por inimigos"""
    return max([0, *(-(-e[4] // BATIDAS) - hora for e in f["efeitos"] if e[0] == 5 and e[3] in (0, 0x1000))])


def paz(antes, gente=45, vezes=8):
    """espera o encanto da equipe passar, mata os inimigos, menos quem esta no Labirinto, e grava duas vezes: a primeira com o combate da area ja vencido (10 s sem golpe) e a outra depois de mais tres voltas de 4 s do motor"""
    fora, hora = no_labirinto(antes), antes["hora"]
    espera = min(120, max(encanto(f, hora) for f in antes["equipe"].values()) + 5)
    # so mata quem ate la estiver em si: em 28/12 a equipe encantada matou os proprios colegas e o jogo acabou
    mata = [*("Player1" if q == "EU" else f'"{q}"' for q in antes["equipe"]),
            *(f'"{q}"' for q, f in antes["gente"].items() if q not in fora and f["ea"] < 200 and not f["estado"] & MORTO and not encanto(f, hora))]
    golpe = " ".join(E(f"ActionOverride({q},Kill(NearestEnemyOf(Myself)))") for q in mata)
    fs = [(3000, "uvLog('comeca')"), (espera * 1000, ""), (500, " ".join(E(f'ActionOverride("UVB{k:03d}",Kill(Myself))') for k in range(gente) if f"UVB{k:03d}" not in fora))]
    return [*fs, *[(1500, golpe)] * vezes, (15000, ""), (5000, E("SaveGame(1)")), (12000, ""), (5000, E("SaveGame(1)"))]


def nao_andou(texto):
    """as partidas que o `andar` nao aprovou, pelo que ele imprimiu"""
    return set(re.findall(r"^(\S+): (?:SEM PROVA, )?nao sairam do lugar", texto, re.M))


def soltar(copia, destino):
    """sem inimigos, quem ficou no Labirinto sai e quem ficou parado anda? So joga as partidas em que ficou alguem, ou que o `andar` (andar.txt) nao aprovou"""
    l, d, antes, bases, casos = Leitor(copia), destino / "soltar", {}, {}, {}
    livre, pior = pl.ler_busca(l.ler(f"{AREA}sr".lower(), "bmp")), 0
    faltam = nao_andou((destino / "andar.txt").read_text(errors="replace")) if (destino / "andar.txt").exists() else set()
    for f in sorted(destino.glob("*-*/jogo.log")):
        n = f.parent.name
        if re.fullmatch(r"(normal|pesadelo)-(\d+de\d+|resto\d*)", n) and inteiras([((), f.read_text(errors="replace"))]):
            s = pe.novo_em(f.parent / "fim", f.parent / "venceu")
            if n in faltam or no_labirinto(ler(s)):
                bases[n], antes[n] = d / "base" / n, ler(s)
                shutil.rmtree(bases[n], ignore_errors=True)
                shutil.copytree(s, bases[n])
                casos[n] = [*paz(antes[n]), *ordens(pontos_livres(livre, s, antes[n]["equipe"], n), antes[n]["equipe"], 2)]
    if not bases:
        print("ninguem ficou no Labirinto nem parado: nada a jogar")
        return 0
    p.rodar(copia, d, casos, dict.fromkeys(casos, "log:UVREF.fim " * 8 + "saves:s,4 foto:fim"), base=bases, extra=extra([], 0), ganchos=CONVERSA, juntos=1, prazo=400)
    for n, a in antes.items():
        s, frase = em_paz(a, [ler(x) for x in sorted((d / n / "s").glob("000000001-*"))])
        print(f"{n}:", frase)
        pior = max(pior, s)
    return pior


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("acao", choices=("armar", "desarmar", "listar", "provar", "cobertura", "andar", "soltar"))
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path, nargs="?")
    ap.add_argument("--base", type=Path, default=can.BASE)
    ap.add_argument("--gente", type=int, default=45, help="de cada lado")
    ap.add_argument("--ondas", type=int, default=20)
    ap.add_argument("--parte", default="1/1", metavar="K/N", help="so 1/N da lista de feiticos")
    ap.add_argument("--resto", action="store_true", help="so os que faltaram nas partes ja jogadas em DESTINO; com --so-comparar, rejulga o ultimo resto jogado")
    ap.add_argument("--semente", type=int, default=180)
    ap.add_argument("--pesadelo", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    if o.acao in ("armar", "desarmar"):
        return globals()[o.acao](o.copia)
    if o.acao == "soltar":  # nao lanca feitico: serve em copia ja desarmada
        return soltar(o.copia, o.destino)
    if o.acao == "listar":
        ls = lista(o.copia)
        print(len(ls), "feiticos;", *(n for n, *_ in ls))
        print(*(f"fora: {n}: {m}" for n, m in FORA.items()), sep="\n")
        return 0
    caso = ("pesadelo" if o.pesadelo else "normal") + ("" if o.parte == "1/1" else "-" + o.parte.replace("/", "de"))
    rejulgar = o.acao == "provar" and o.resto and o.so_comparar  # so le os saves: serve em copia ja desarmada
    if not rejulgar and not (o.copia / GUARDA / "lista.json").exists():
        sys.exit("copia sem os contadores: rode `armar` antes")
    todos = [] if rejulgar else json.loads((o.copia / GUARDA / "lista.json").read_text())
    if o.acao == "cobertura":
        falta = 0
        for dif in ("normal", "pesadelo"):
            js = jogadas(o.destino, dif, todos)
            r = resto(todos, js)
            falta += len(r)
            print(f"{dif}: {len(todos) - len(r)} de {len(todos)} feiticos sairam dos dois lados, em {len(inteiras(js))} partidas inteiras (de {len(js)})")
            print("  faltam:", *(z[1] for z in r[:60]))
            print("  lancados sem acertar ninguem, sempre:", *sem_alvo_nunca(todos, js))
        return int(bool(falta))
    if o.acao == "andar":
        return andar(o.copia, o.destino, () if o.parte == "1/1" else o.parte.split(","))
    dif = "pesadelo" if o.pesadelo else "normal"
    if rejulgar:
        caso, ls = ultimo_resto(o.destino, dif)
        if not caso:
            print("SEM PROVA: nenhum resto jogado para rejulgar")
            return 2
        print(f"{caso}: rejulgado, sem jogar")
    elif o.resto:
        ls = resto(todos, js := jogadas(o.destino, dif, todos))
        caso = proximo_resto(o.destino, dif)
        print(f"{caso}: {len(ls)} feiticos ainda por sair de algum lado, de {len(inteiras(js))} partidas inteiras (de {len(js)})")
        if not ls:
            return 0
    else:
        ls = da_parte(todos, o.parte)
    partida = o.destino / f"partida-{caso}"
    if not o.so_comparar:
        l = Leitor(o.copia)
        arquivos = montar(o.base, l, o.gente, random.Random(o.semente))
        partida.mkdir(parents=True, exist_ok=True)
        for x in o.base.iterdir():
            (partida / x.name).write_bytes(arquivos.get(x.name) or x.read_bytes())
        ajuda, fs = extra(ls, o.gente), fases(o.gente, o.ondas)
        espera = lambda n, k: f"log:UVREF.{n} " * max(4, 2 + o.ondas * ONDA // 40000) + f"saves:{n},{k} "  # noqa: E731
        passos = espera("comeco", 1) + "log:UVREF.onda.3 foto:luta1 log:UVREF.onda.6 foto:luta2 " + "log:UVREF.lutou " * 7 + espera("lutou", 2) + "log:UVREF.venceu " * 5 + espera("venceu", 3) + "foto:venceu " + espera("fim", 4)
        r = p.rodar(o.copia, o.destino, {caso: fs}, {caso: passos}, base=partida, extra=ajuda, ganchos=CONVERSA, ini=(f"Game Options/BD_NIGHTMARE_MODE={int(o.pesadelo)}",), prazo=1100)
        (o.destino / caso / "lista.txt").write_text(" ".join(z[1] for z in ls))
        print(*(z for z in r[caso] if z.startswith(("ERRO", "onda"))), sep="\n")
    log = (o.destino / caso / "jogo.log").read_text(errors="replace")
    linhas = lambda q: sorted({n.upper() for m in re.findall(rf"UVREF {q} (.*)", log) for n in m.split()})  # noqa: E731
    if n := passou_do_limite(log):
        print(f"SEM PROVA: passou do limite do motor, {n} vezes com 2000 efeitos visuais vivos; uma queda aqui nao e defeito do jogo. Menos gente ou mais partes")
        return 2
    snaps, ultimo = {}, None
    for nome, pasta in zip(SNAPS, ("comeco", "lutou", "venceu", "fim")):
        d = o.destino / caso / pasta
        s = pe.novo_em(d, ultimo) if d.is_dir() else None
        if not s:
            print(f"SEM PROVA: a partida nao chegou em '{nome}'")
            return 2
        snaps[nome], ultimo = ler(s), d
        if nome == "recarregou" and b"UVSUJO" in v.gam_de(s).read_bytes():
            print("SEM PROVA: a recarga nao aconteceu")
            return 2
    if "UVREF contado" not in log:
        print("SEM PROVA: a partida nao contou os feiticos")
        return 2
    faltou, sem = {q: linhas(f"faltou {q}") for q in "AB"}, linhas("sem alvo")
    vivos = {n: (len(s["gente"]), sum(q[2] == "B" for q in s["gente"])) for n, s in snaps.items()}
    print(f"{len(ls)} feiticos; sairam do lado A {len(ls) - len(faltou['A'])}, do lado B {len(ls) - len(faltou['B'])}; {len(sem)} sem ninguem atingido")
    print("vivos na area (todos, inimigos):", vivos, "| relogio:", *(s["hora"] for s in snaps.values()))
    print("sem alvo:", *sem)
    fica = para_sempre(snaps["venceu"], snaps["comeco"])
    print("fica para sempre:", *(f"{r or '-'}:{'/'.join(map(str, sorted(z)))}" for r, z in sorted(fica.items())))
    a_mais = snaps["venceu"]["outros"] - snaps["comeco"]["outros"]
    print("gente que a luta deixou na area:", dict(a_mais))
    ruim = conferir(snaps, faltou)
    print(*ruim or ["tudo certo"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
