#!/usr/bin/env python3
"""medir_regras_golpe.py - P276, numa COPIA: sete regras de golpe do Player's Handbook que ainda nao tinham medida, lidas na conta que o motor escreve de cada golpe (setima rodada, 28/12/2026).

Escrito pelo Duet, lido no PC em 28/12; a partida rodou em 28/12 e a prova foi consertada duas vezes: precisa do jogo, da copia _prova-*, do save da equipe e da tela. So rodei o comparar(), o Lua e os passos gerados, pelo test_medir_regras_golpe.py,
numa copia do pacote de 28/12 (com o medir_regras_combate.py de em-obra/). Tambem nao li o executavel nem as tabelas do jogo: o que depende deles vai marcado [Palpite].

Uma partida so, com "Extra Feedback" ligado (o registro da tela e lido pelo medir_regras_combate.py, por import). O alvo e o ogro da medida de combate, parado e sem roteiro.
Cada caso tem o seu controle ao lado, na mesma partida:
  1. pelas costas com Forca 18: o ladrao (UVT1), invisivel e atras do alvo, contra o mesmo ladrao de frente (etapa "frente"), que da o resto fixo da conta do dano.
     Livro: o multiplicador vale para o dado e o bonus magico; a Forca entra depois. Cada golpe pelas costas diz qual das duas contas fecha com um k inteiro de 2 para cima.
  2. alvo dormindo: blindado e dormindo, contra blindado e acordado (etapa "blindado", que tem de errar alguma vez). Livro: acerta sempre.
  3. atacar por tras sem furtividade: o total da jogada de costas menos o de frente, mesma arma e mesmo atacante. Livro: +2.
  4. atacante cego: o total da jogada cego menos o de frente (a soma das partes de cima da conta, sem o dado), e nao a parte "Invisible Target". Livro: -4.
  5. punho: o ogro perde o efeito que o mantinha com 1 de vida, fica com VIDA_SOCO e apanha so de punho; depois a adaga, que tem de matar (o controle). Livro: derruba sem matar.
  6. magia de toque: a maga lanca Aperto Chocante (SPWI115, o "Toque Chocante"; nome em docs/MAGIAS-IGUAIS.md) e ataca o alvo aberto e o blindado. Livro: jogada de ataque, pode errar.
  7. iniciativa: dois guerreiros recebem a ordem no mesmo instante, um de adaga (velocidade 2) e um de espada de duas maos (velocidade lida na copia); o relogio de cada golpe vem
     da linha HORA, gravada no mesmo instante em que o registro muda. Livro: o menor age antes.
Saidas, como os moldes: 0 = tudo medido (a linha diz se e igual ao livro); 2 = alguma regra ficou sem medida, ou o registro veio vazio. O 1 (diferenca nova) e do regras_na_final.py.
Para o regras_na_final.py julgar esta medida, ele precisa de MINIMO["golpe"] = 7 (linha a por no PC; este arquivo nao muda o programa existente).
Uso: python3 medir_regras_golpe.py COPIA_DO_JOGO DESTINO [--so-comparar]   (~10 min)
"""
import argparse
import re
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

import medir_regras_combate as mc
import medir_regras_vida as mv

d, p, r, v, luta, des = mc.d, mc.p, mc.r, mc.v, mc.luta, mv.des
ALVO, ONDE, ETAPA = mc.ALVO, mc.ONDE, 30000
LADRAO, G1, G2, MAGA = "UVT1", "UVT3", "UVT4", "DYNAHEIR"  # as classes sao as de mc.GENTE: ladrao, guerreiro, guerreiro 2, maga
SUL = {LADRAO: (0, 55), G1: (-55, 45), G2: (55, 45), MAGA: (0, 60)}  # todos ao sul do alvo
FRENTE, COSTAS = 0, 8  # [Palpite] Face(): 0 = sul, 8 = norte. Olhando para o norte, quem esta ao sul fica nas costas dele
ADAGA, LENTA = "DAGG01", "AX1H01"  # adaga e machado (a espada de duas maos nao equipou, 28/12): a velocidade de cada uma e lida na copia (velocidades())
TOQUE = "SPWI115"  # Aperto Chocante (docs/MAGIAS-IGUAIS.md)
OUTRA_MAO = "DAGG01Q"  # a adaga que o guerreiro traz na outra mao: sem tirar, ela mata no meio dos socos (28/12)
VIDA_SOCO = 6  # vida do ogro antes dos socos: o punho (1d2 mais a Forca) passa disso em poucos golpes
VEZES_COSTAS, RODADAS, TOQUES = 8, 8, 6
JANELA = 13000  # ms depois da ordem: o 1o golpe sai de 5 a 7 s depois dela, e com 7 s a etapa fechava antes (28/12)
CEGO_S = 60  # segundos de cegueira; e o efeito sai antes da proxima etapa (UVRVECEG), para nao depender do relogio
PARADAS = ("antes_soco", "soco", "adaga")
ETAPAS = ("frente", "costas", "furtivo", "cego", "iniciativa", "toque_aberto", "blindado", "toque_blindado", "dormindo", "soco", "adaga")
HORA = """
uvTickHora = uvTick
function uvTick()
  local t = worldMessageBoxText or ''
  if t ~= (uvVistoHora or '') then
    uvVistoHora = t
    uvLog('HORA ' .. Infinity_GetClockTicks())
  end
  return uvTickHora()
end
"""  # vem DEPOIS do OUVE: roda antes dele no mesmo quadro, entao cada linha REG tem a sua HORA logo acima
VIRA = """
uvTickVira = uvTick
function uvTick()
  local t = Infinity_GetClockTicks()
  if uvVira and uvC and t > (uvViraT or 0) and e:GetActiveEngine() == worldScreen then
    uvViraT = t + 1000
    uvC:Eval('ActionOverride("%s",Face(' .. uvVira .. '))')
  end
  return uvTickVira()
end
""" % ALVO  # [Palpite] o alvo sem roteiro nao se vira sozinho; mesmo assim a direcao e posta de novo a cada segundo enquanto uvVira vale


def tira(res):
    """SPL que tira os efeitos que vieram da magia `res` (efeito 321), na hora"""
    b = bytearray(des.magia(321, 0, 0))
    b[0x9A + 0xC] = 1
    b[0x9A + 0x14:0x9A + 0x1C] = res.encode().ljust(8, b"\0")
    return bytes(b)


def magias():
    m = mc.magias()
    cego = bytearray(des.magia(74, 0, 0))
    struct.pack_into("<I", cego, 0x9A + 0xE, CEGO_S)
    vida = bytearray(des.magia(17, VIDA_SOCO, 1))  # 17 com parametro 2 = 1 fixa a vida
    vida[0x9A + 0xC] = 1
    return {**{n: m[n] for n in ("UVRSOME", "UVRVIVE", "UVRABRE", "UVRBLIND")},
            "UVRF18": des.magia(44, 18, 1), "UVRF18X": des.magia(97, 0, 1), "UVRCEGOC": bytes(cego), "UVRVECEG": tira("UVRCEGOC"),
            # [Provavel] 39 com parametro 2 = 1: o sono nao acaba com o dano (nas EE)
            **{n: luta.no_alvo(b) for n, b in {"UVRDORME": des.magia(39, 0, 1), "UVRACORD": tira("UVRDORME"), "UVRMORRE": tira("UVRVIVE"), "UVRNU": tira("UVRBLIND"), "UVRVIDA6": bytes(vida)}.items()}}


LIMPA = re.compile(r'uvA\(\[\[ActionOverride\("\w+",ClearActions\(Myself\)\)\]\]\)')


def separa(fs):
    """ClearActions apaga tambem as ordens dadas junto com ele (28/12: a invisibilidade do ladrao se perdia nos 8 golpes): ele vai numa fase so dele, antes"""
    out = []
    for ms, x in fs:
        limpa, resto = LIMPA.findall(x), LIMPA.sub("", x)
        out += [(700, " ".join(limpa)), (ms, resto)] if limpa and resto.strip() else [(ms, x)]
    return out


def fases():
    return separa(fases_juntas())


def fases_juntas():
    ev = r.eval_
    salva = (12000, ev("SaveGame(1)"))

    def em(quem, *acoes):
        return " ".join(ev(f'ActionOverride("{quem}",{a})') for a in acoes)

    def no_alvo(*spl):
        return em("UVT0", *(f'ApplySpellRES("{s}","{ALVO}")' for s in spl))
    x, y = ONDE
    cria, vira = d.fases()[1:3]
    parado = [f'ChangeAIScript("",{n})' for n in ("OVERRIDE", "CLASS", "RACE", "GENERAL", "DEFAULT")]
    alvo = f"C:CreateCreature('OGRE01') {em(ALVO, *parado, f'JumpToPoint([{x}.{y}])')} {no_alvo('UVRVIVE', 'UVRABRE')} " + ev(f"MoveViewPoint([{x}.{y}],INSTANT)")

    def olha(lado):
        return f"uvVira = {lado} " + em(ALVO, "ClearActions(Myself)", f"Face({lado})")

    def perto(*quem):
        return " ".join(em(q, "ClearActions(Myself)", f"JumpToPoint([{x + SUL[q][0]}.{y + SUL[q][1]}])") for q in quem)

    def pega(q, item):
        return em(q, f'XEquipItem("{item}",Myself,SLOT_WEAPON0,EQUIP)', "SelectWeaponAbility(SLOT_WEAPON0,0)")

    def bate(*quem):
        return " ".join(em(q, f'Attack("{ALVO}")') for q in quem)

    def para(*quem):
        return " ".join(em(q, "ClearActions(Myself)") for q in quem)

    def etapa(nome, quem, antes="", lado=FRENTE, ms=ETAPA):
        return [(3000, f"{antes} {olha(lado)} {perto(*quem)}"), (ms, f"uvLog('ETAPA {nome}') " + bate(*quem))]

    furtivo = []
    norte = em(LADRAO, "ClearActions(Myself)", f"JumpToPoint([{x}.{y - 55}])")
    for i in range(VEZES_COSTAS):  # a invisibilidade acaba no 1o golpe: cada volta e um golpe pelas costas. Metade de cada lado do alvo, para nao depender do numero da direcao
        furtivo += [(2500, (f"{olha(FRENTE)} {norte} " if i % 2 else f"{olha(COSTAS)} {perto(LADRAO)} ") + em(LADRAO, 'ApplySpellRES("UVRSOME",Myself)')), (5000, "uvLog('ETAPA furtivo') " + bate(LADRAO))]
    inicia = []
    for _ in range(RODADAS):
        inicia += [(3000, f"{olha(FRENTE)} {perto(G1, G2)}"), (JANELA, "uvLog('ETAPA iniciativa') uvLog('ORDEM ' .. Infinity_GetClockTicks()) " + bate(G1, G2))]

    def toque(nome):
        out = []
        for _ in range(TOQUES):
            out += [(3500, f"{perto(MAGA)} " + em(MAGA, f'ForceSpellRES("{TOQUE}",Myself)')), (JANELA, f"uvLog('ETAPA {nome}') " + bate(MAGA))]
        return out
    sem_arma = [f'XEquipItem("{i}",Myself,SLOT_WEAPON0,UNEQUIP)' for i in (ADAGA, LENTA)] + [f'XEquipItem("{OUTRA_MAO}",Myself,SLOT_SHIELD,UNEQUIP)', "SelectWeaponAbility(SLOT_FIST,0)"]  # [Palpite] o golpe sai do punho
    return [(cria[0], cria[1]), (vira[0], vira[1]), (4000, "if game:GetPartyAI() then game:ToggleAI() end " + alvo),
            (3000, " ".join(em(q, f'CreateItem("{ADAGA}",1,0,0)') for q in (LADRAO, G1, G2)) + " " + em(G2, f'CreateItem("{LENTA}",1,0,0)') + " "
             + em(LADRAO, 'ApplySpellRES("UVRF18",Myself)', 'ApplySpellRES("UVRF18X",Myself)')),
            (4000, " ".join(pega(q, ADAGA) for q in (LADRAO, G1, G2))),
            *etapa("frente", (LADRAO, G1, G2)), *etapa("costas", (LADRAO, G1, G2), lado=COSTAS), *furtivo,
            *etapa("cego", (G1, G2), para(LADRAO) + " " + " ".join(em(q, 'ApplySpellRES("UVRCEGOC",Myself)') for q in (G1, G2))),
            (3000, para(G1, G2) + " " + " ".join(em(q, 'ApplySpellRES("UVRVECEG",Myself)') for q in (G1, G2)) + " " + pega(G2, LENTA)), *inicia,
            *toque("toque_aberto"), (3000, para(MAGA) + " " + no_alvo("UVRBLIND")), *etapa("blindado", (G1, G2)), *toque("toque_blindado"),
            *etapa("dormindo", (G1, G2), para(MAGA) + " " + no_alvo("UVRDORME")),
            (4000, "uvVira = nil " + para(LADRAO, MAGA, G1, G2) + " " + no_alvo("UVRACORD", "UVRMORRE", "UVRNU") + " " + " ".join(em(q, *sem_arma) for q in (G1, G2))),
            (3000, no_alvo("UVRVIDA6")), salva,
            (3000, perto(G1, G2)), (ETAPA, "uvLog('ETAPA soco') " + bate(G1, G2)), (1500, para(G1, G2)), salva,
            (3000, perto(LADRAO)), (ETAPA, "uvLog('ETAPA adaga') " + bate(LADRAO)), (1500, para(LADRAO)), salva,  # a ladra, que nunca largou a adaga: o guerreiro nao a empunha de novo (28/12)
            (1000, "uvLog('ETAPA fim') uvLog('fim')")]


def lua():
    return r.MOTOR + mc.OUVE + HORA + VIRA + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in fases()) + "}\n"


def passos():
    fs = fases()
    marcas = []
    vistas = set()
    for i, (_, x) in enumerate(fs, 1):
        if (m := re.search(r"uvLog\('ETAPA (\w+)'\)", x)) and m[1] in ETAPAS and m[1] not in vistas:
            vistas.add(m[1])
            marcas.append(f"pula:UVREF.fase.{i}[.] espera:20 foto:{m[1]}")
    salvas = [i for i, (_, x) in enumerate(fs, 1) if "SaveGame" in x]
    marcas += [f"pula:UVREF.fase.{i}[.] espera:3 saves:{nome},1" for nome, i in zip(PARADAS, salvas)]
    ordem = sorted(marcas, key=lambda z: int(re.search(r"fase\.(\d+)", z)[1]))
    return (v.ABRE + " ".join(ordem) + f" pula:UVREF.fase.{len(fs)}[.]").split()


def topo(log):
    """o mesmo log sem o que esta entre parenteses: a conta fica so com as partes de cima, cuja soma (menos o dado) e o total da jogada"""
    return re.sub(r"\([^)]*\)", "", log)


def total(conta):
    return sum(n for k, n in conta.items() if k != "Roll")


def causados(log, quem):
    """{(etapa, classe): [dano que saiu, em ordem]}: o "X causou N de dano" que o motor escreve depois da conta do dano"""
    out, onde = defaultdict(list), None
    for x in log.splitlines():
        if m := re.search(r"UVREF ETAPA (\w+)", x):
            onde = m[1]
        elif onde and (m := re.search(r"UVREF REG (.*)", x)):
            for y in re.sub(r"\^0x[0-9A-Fa-f]{8}|\^-", "", m[1]).split("//"):
                if c := re.search(r"(?:^|: )([^:]+?) causou (\d+) de dano", y.strip()):
                    if c[1] in quem:
                        out[(onde, quem[c[1]])].append(int(c[2]))
    return out


def acertos(golpes, causa, etapa, classe):
    """[(conta do dano, dano que saiu)] dos golpes que acertaram; [] se as duas listas nao casam"""
    certos = [g[4] for g in golpes if g[0] == etapa and g[1] == classe and g[3]]
    saiu = causa.get((etapa, classe), [])
    return list(zip(certos, saiu)) if len(certos) == len(saiu) else []


def instantes(log, quem):
    """({classe: [s da ordem ao 1o golpe]}, {classe: [s entre golpes seguidos]}) na etapa iniciativa"""
    primeiro, entre, ordem, hora, onde, vistos, ultimo = defaultdict(list), defaultdict(list), None, None, None, set(), {}
    for x in log.splitlines():
        if m := re.search(r"UVREF ETAPA (\w+)", x):
            onde = m[1]
        elif m := re.search(r"UVREF ORDEM (\d+)", x):
            ordem, vistos = int(m[1]), set()
        elif m := re.search(r"UVREF HORA (\d+)", x):
            hora = int(m[1])
        elif onde == "iniciativa" and ordem is not None and hora is not None and "UVREF REG" in x:
            for g in mc.registro(f"UVREF ETAPA x\n{x}", quem):
                if "Roll" not in g[2]:
                    continue
                c = g[1]
                if c not in vistos:
                    vistos.add(c)
                    primeiro[c].append((hora - ordem) / 1000)
                if ultimo.get(c, (None,))[0] == ordem and hora > ultimo[c][1]:
                    entre[c].append((hora - ultimo[c][1]) / 1000)
                ultimo[c] = (ordem, hora)
    return primeiro, entre


def mediana(xs):
    xs = sorted(xs)
    return xs[len(xs) // 2] if xs else None


def moda(xs):
    return Counter(xs).most_common(1)[0][0] if xs else None


def costas_furtivo(golpes, causa):
    """(medido, igual) do golpe pelas costas; None se faltou golpe ou controle"""
    controle = [n - dn.get("Roll", 0) - dn.get("Strength", 0) for e in ("frente", "costas") for dn, n in acertos(golpes, causa, e, "ladrao")]
    resto = set(controle)
    certos = acertos(golpes, causa, "furtivo", "ladrao")
    if len(resto) != 1 or not certos:
        return None, None
    resto, conta = resto.pop(), Counter()
    for dn, n in certos:
        dado, forca = dn.get("Roll"), dn.get("Strength", 0)
        if dado is None or not forca:
            continue
        base = dado + resto
        if n == base + forca or base <= 0:  # golpe comum (a invisibilidade ja tinha acabado)
            continue
        livro, jogo = (n - forca) / base, n / (base + forca)
        conta["livro" if livro >= 2 and livro == int(livro) else "jogo" if jogo >= 2 and jogo == int(jogo) else "nenhuma"] += 1
    t = sum(conta.values())
    if not t:
        return None, None
    return (f"Forca fora do multiplicador em {conta['livro']} de {t}; multiplicada em {conta['jogo']}; nenhuma conta fecha em {conta['nenhuma']} (resto fixo da conta: {resto})",
            conta["livro"] == t)


def diferenca(topos, etapa, controle, classes):
    """{classe: moda do total na etapa menos a moda no controle}"""
    out = {}
    for c in classes:
        a = [total(g[2]) for g in topos if g[0] == etapa and g[1] == c and "Roll" in g[2]]
        b = [total(g[2]) for g in topos if g[0] == controle and g[1] == c and "Roll" in g[2]]
        if a and b:
            out[c] = moda(a) - moda(b)
    return out


def socos_do_log(log, quem):
    """[(dano, foi do punho?, "Inconsciente" | "Morreu" | "")] de cada golpe da etapa soco que tirou vida.
    A conta do dano traz "Fist bonus" nos golpes das DUAS maos; a pericia (Proficiency diferente de 0) so entra no da arma: em 28/12 quem matou foi a adaga da outra mao"""
    out, dentro = [], False
    for x in log.splitlines():
        if m := re.search(r"UVREF ETAPA (\w+)", x):
            dentro = m[1] == "soco"
        elif dentro and (m := re.search(r"UVREF REG (.*)", x)):
            conta = None
            for y in (z.strip() for z in re.sub(r"\^0x[0-9A-Fa-f]{8}|\^-", "", m[1]).split("//")):
                if y.partition(": ")[0] in quem and "+DamageMod" in y:
                    conta = y
                elif conta and (c := re.search(r" causou (\d+) de dano", y)):
                    out.append([int(c[1]), "Fist bonus" in conta and "Proficiency 0" in conta, ""])
                    conta = None
                elif out and (c := re.search(r": (Inconsciente|Morreu)$", y)):
                    out[-1][2] = out[-1][2] or c[1]
    return [tuple(x) for x in out]


def comparar(log, quem, s, vel):
    """[(regra, livro, medido, igual?)]; medido None = sem medida. log = registro da partida; quem = {nome na tela: classe};
    s = {parada: vida do ogro no save (0 = morto; None = nao estava)}; vel = {item: velocidade lida na copia}"""
    golpes, topos, causa, out = mc.registro(log, quem), mc.registro(topo(log), quem), causados(log, quem), []
    medido, igual = costas_furtivo(golpes, causa)
    out.append(("pelas costas com Forca 18: o multiplicador", "dado e bonus magico; a Forca entra depois", medido, igual))

    def da(etapa, classe="", maga=False):
        return [g for g in golpes if g[0] == etapa and (g[1] == "maga") == maga and (not classe or g[1] == classe)]
    acordado, dormindo = da("blindado"), da("dormindo")
    errou = sum(not g[3] for g in acordado)
    medido = f"{sum(g[3] for g in dormindo)} de {len(dormindo)} golpes acertaram ({sum('Roll' not in g[2] for g in dormindo)} sem jogada); acordado e blindado, {errou} de {len(acordado)} erraram"
    direto = [g for g in dormindo if "Roll" not in g[2]]  # com dado: o golpe ja vinha quando o sono pegou
    out.append(("alvo dormindo acerta sempre", "acerta sempre", medido if len(direto) >= 3 and errou else None, len(direto) >= 0.8 * len(dormindo) and all(g[3] for g in direto)))
    x = diferenca(topos, "costas", "frente", ("guerreiro", "guerreiro 2", "ladrao"))
    out.append(("atacar por tras, sem furtividade", 2, x or None, bool(x) and all(n == 2 for n in x.values())))
    x = diferenca(topos, "cego", "frente", ("guerreiro", "guerreiro 2"))
    # o registro nao traz o TAC0: a cegueira soma 4 nele (lido em CGameEffectBlindness::ApplyEffect, 28/12). Aqui so se cobra que ela nao apareca TAMBEM no total
    out.append(("atacante cego: -4 no TAC0 (executavel) e nada a mais no total da jogada", "-4 ao todo", x or None, bool(x) and all(n == 0 for n in x.values())))
    socos = socos_do_log(log, quem)
    punhos = [x for x in socos if x[1]]
    dano, tombos, mortes = sum(x[0] for x in punhos), sum(x[2] == "Inconsciente" for x in punhos), sum(x[2] == "Morreu" for x in punhos)
    antes, depois, controle = (s.get(z) for z in PARADAS)
    if not punhos or not antes or depois is None:
        medido = None
    elif mortes:
        medido = f"o punho matou, com {dano} de dano (tinha {antes})"
    elif dano >= antes and tombos and 0 in (depois, controle):
        medido = f"derrubou {tombos} vez(es) sem matar, com {dano} de dano de soco (tinha {antes}); a arma matou"
    else:
        medido = None  # pouco dano, ou a arma tambem nao matou: o ogro ainda nao podia morrer
    out.append(("punho derruba sem matar", "derruba sem matar", medido, medido is not None and not mortes))
    aberto, blindado = da("toque_aberto", maga=True), da("toque_blindado", maga=True)
    toques = aberto + blindado
    sem = sum("Roll" not in g[2] for g in toques)
    medido = f"aberto: {sum(g[3] for g in aberto)} de {len(aberto)} acertos; blindado: {sum(not g[3] for g in blindado)} de {len(blindado)} erros; {sem} sem jogada"
    out.append(("magia de toque (Aperto Chocante) pede jogada e pode errar", "jogada de ataque contra a armadura", medido if aberto and blindado else None,
                bool(aberto and blindado) and not sem and any(not g[3] for g in blindado) and any(g[3] for g in aberto)))
    primeiro, entre = instantes(log, quem)
    rapida, lenta = (mediana(primeiro.get(c, ())) for c in ("guerreiro", "guerreiro 2"))
    rodada = mediana([z for c in ("guerreiro", "guerreiro 2") for z in entre.get(c, ())])
    va, vl = vel.get(ADAGA), vel.get(LENTA)
    if rapida is None or lenta is None or va is None or vl is None or va == vl:
        medido = None
    else:
        medido = f"velocidade {va}: golpe {rapida:.1f} s depois da ordem; velocidade {vl}: {lenta:.1f} s" + (f" (rodada de {rodada:.1f} s)" if rodada else "")
    out.append((f"velocidade {va} contra {vl}: quem golpeia antes na rodada", "o menor age antes", medido, medido is not None and (rapida < lenta) == (va < vl)))
    return out


def linha(regra, livro, medido, igual):
    return " ".join(("SEM MEDIDA" if medido is None else "igual    " if igual else "DIFERENTE", "|", str(regra), "| livro:", str(livro), "| jogo:", str(medido)))


def velocidades(copia):
    """{item: fator de velocidade da 1a habilidade} lido na copia"""
    from chave_jogo import K
    import regras_livro as rl
    k = K(copia)
    return {i: rl.item(k.pega(i, 0x3ED)).get("velocidade") for i in (ADAGA, LENTA)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar and not mv.jogar(a, magias(), lua(), passos()):
        return 2
    arq = a.destino / "partida/jogo.log"
    log = arq.read_text(encoding="utf-8", errors="replace") if arq.exists() else ""
    if "UVREF REG" not in log:
        print("SEM PROVA: o registro da partida veio vazio")
        return 2
    print(*re.findall(r"UVREF ERRO.*", log), sep="\n")
    quem = mc.nomes(v.gam_de(mc.ida.equipe()).read_bytes())
    s = {}
    for nome in PARADAS:
        x = v.ultimo(a.destino / "partida" / nome)
        s[nome] = luta.ler(x)["inimigos"].get(ALVO) if x else None
        print(nome, "vida do ogro:", s[nome])
    linhas = comparar(log, quem, s, velocidades(a.copia))
    for z in linhas:
        print(linha(*z))
    return 2 if any(z[2] is None for z in linhas) else 0


if __name__ == "__main__":
    sys.exit(main())
