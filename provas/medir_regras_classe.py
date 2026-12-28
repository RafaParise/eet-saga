#!/usr/bin/env python3
"""medir_regras_classe.py - P276, numa COPIA: seis regras de classe, carga e raca do Player's Handbook que ainda nao tinham medida, lidas nos saves de uma partida so (setima rodada, 28/12/2026).

Escrito pelo Duet, lido no PC em 28/12; a PARTIDA AINDA NAO RODOU: precisa do jogo, da copia _prova-*, do save da equipe e da tela. So rodei o comparar(), as fichas, os arquivos de prova, o Lua e os passos gerados,
pelo test_medir_regras_classe.py, numa copia do pacote de 28/12. Nao li o executavel nem as tabelas do jogo: o que depende deles vai marcado [Palpite] ou [Provavel].

Os cinco criados entram com fichas de prova (provar_classes.nua: sem itens, efeitos nem magias, humanos, corpo de guerreiro humano 0x6100, Forca, Inteligencia e
Constituicao 10): UVT0 ladrao 9, UVT1 ladrao 10, UVT2 guerreiro/mago 1/1, UVT3 ladrao 24, UVT4 guerreiro 1 com Inteligencia 19. O alvo e o ogro da medida de combate,
parado, com 1 de vida no minimo e 1000 a mais: o que cada um tira dele, lido no save, conta o que saiu. Cada caso tem controle ao lado:
  1. silenciado: a maga lanca duas magias de livro feitas para a prova, uma de 7 de dano (com componente verbal) e uma de 11 com a marca de "pode lancar silenciado"
     ([Provavel] bit 25 das marcas da magia, so nas EE). Controle: as duas, sem silencio, tiram 18. Silenciada, o dano diz qual saiu (0, 7, 11 ou 18).
  2. pergaminho de mago: o 1o pergaminho do jogo (SCRL*) que lanca magia de 1o circulo, com a magia trocada por uma de 1 de dano; VEZES usos por leitor, um por vez.
     Controle: a maga le todos. Livro: no 9o nao le; do 10o em diante, 25% de falha (folga de 3 desvios).
  3. guerreiro/mago: ganha XP_MULTI de uma vez e sobe pela tela (como o provar_progressao.py), com "Maximum HP" ligado. Livro: a experiencia vai metade para cada classe
     (niveis pela tabela XPLEVEL com metade do XP) e a vida e a media do que cada classe daria (tabelas HP* da copia, dado cheio). A outra conta (sem dividir) aparece ao lado.
  4. carga: andar em linha reta pelo mesmo tempo, vazio, com peso igual ao limite da Forca 10 (STRMOD) e com 1 acima. Livro: no limite anda como vazio; acima perde um
     terco (2/3; leitura da linha do livro "um terco do deslocamento por faixa").
  5. raca: o mesmo, com corpo de anao (0x6102) e de halfling (0x6103) postos pelo efeito 53 ([Palpite] a velocidade vem do corpo). Livro: anao e halfling andam a metade.
     Controle dos dois: a mesma caminhada antes, todos com corpo humano e vazios, tem de dar o mesmo caminho (10% de folga); senao ha obstaculo e nada se mede.
  6. Inteligencia 19 e ilusao: a 1a magia de mago de 1o circulo da escola das ilusoes (5) que deixa um estado na ficha, nos dois com salvamento 40 (nunca passam).
     Controle: o de Inteligencia 10 fica com o efeito. Livro: o de 19 e imune.
Saidas, como os moldes: 0 = tudo medido (a linha diz se e igual ao livro); 2 = alguma regra ficou sem medida, ou a leitura veio vazia. O 1 e do regras_na_final.py.
Para o regras_na_final.py julgar esta medida, ele precisa de MINIMO["classe"] = 12 (linha a por no PC; este arquivo nao muda o programa existente).
Uso: python3 medir_regras_classe.py COPIA_DO_JOGO DESTINO [--so-comparar]   (~15 min)
"""
import argparse
import contextlib
import math
import re
import struct
import sys
from pathlib import Path

import medir_regras_combate as mc
from medir_regras_golpe import separa
import medir_regras_vida as mv
import provar_classes as pc
import provar_dupla as du

d, p, r, v, luta, des = mc.d, mc.p, mc.r, mc.v, mc.luta, mv.des
ALVO, ONDE, MAGA = mc.ALVO, mc.ONDE, "DYNAHEIR"
LADRAO, GUERREIRO, MAGO, GM = 4, 2, 1, du.GUERREIRO_MAGO  # CLASS.IDS
# vaga do criado: (o que e, classe, niveis, Inteligencia)
FICHAS = {0: ("ladrao 9", LADRAO, (9, 0), 10), 1: ("ladrao 10", LADRAO, (10, 0), 10), 2: ("guerreiro/mago", GM, (1, 1), 10), 3: ("ladrao 24", LADRAO, (24, 0), 10),
          4: ("guerreiro, Inteligencia 19", GUERREIRO, (1, 0), 19)}
FORCA, CORPO = 10, 0x6100  # guerreiro humano (ferramentas/provar_corpos.py); anao 0x6102 e halfling 0x6103, do mesmo arquivo
LEITORES = (("maga", MAGA), ("9", "UVT0"), ("10", "UVT1"), ("24", "UVT3"))
VEZES, PASSO, FALHA = 24, 4000, 0.25  # usos de pergaminho por leitor, ms entre um e outro (o uso leva tempo de lancar), falha do livro do 10o em diante
FALA, MUDA = 7, 11  # dano das duas magias do silencio: a soma de qualquer parte delas diz quem saiu
SILENCIADO = 1 << 25
SUBIDA = 3  # retrato do UVT2 (como no provar_progressao.py: UVTn e o retrato n + 1)
NIVEL_ALVO = 5  # o guerreiro/mago recebe XP para o 5o nivel nas duas, contando metade para cada
ANDA, LONGE, ANDA_MS = (1000, 420), 800, 3000  # [Palpite] trecho de rua da area da prova: a caminhada de controle diz se ha obstaculo (conferir na foto "calibra")
ANDAM = ("UVT4", "UVT0", "UVT1", "UVT3", "UVT2")  # controle, no limite, acima, anao, halfling: uma fileira cada
STATES = {74: "cegueira", 24: "panico", 39: "sono", 45: "atordoar", 5: "encanto", 128: "confusao", 76: "mente fraca"}
PARADAS = ("s0", "maga", "9", "10", "24", "voz0", "voz1", "multi", "cal0", "cal1", "and0", "and1", "ilus")
TELA = "--[[tela]] "  # fase fora do mundo (a tela de subida): sem o PRONTO, que a seguraria
INI = ("Game Options/Maximum HP=1",)  # [Certo] chave do jogo (ferramentas/dificuldade_bg1.py): vida cheia ao subir
LEVA = """
uvTickLeva = uvTick
function uvTick()
  local t = Infinity_GetClockTicks()
  if uvLeva and uvLeva > 0 and uvC and t > (uvLevaT or 0) and e:GetActiveEngine() == worldScreen then
    uvLevaT = t + %d
    uvLeva = uvLeva - 1
    uvC:Eval('ActionOverride("' .. uvQuem .. '",UseItem("UVRPERG","%s"))')
    if uvLeva == 0 then uvLog('LEVA ' .. uvQuem) end
  end
  return uvTickLeva()
end
""" % (PASSO, ALVO)
ESPERA = "if (uvLeva or 0) > 0 then uvN = uvN - 1 uvQ = Infinity_GetClockTicks() + 1000 return end "  # a fase seguinte espera a leva de pergaminhos acabar


def ficha(vaga, b):
    """a ficha de prova da vaga, feita da ficha do criado"""
    nome, classe, niveis, inteligencia = FICHAS[vaga]
    f = bytearray(pc.nua(b, classe, 0, niveis))
    struct.pack_into("<I", f, 0x28, CORPO)
    f[0x238], f[0x239], f[0x23A], f[0x23D] = FORCA, 0, inteligencia, 10
    return bytes(f)


def magia_livro(dano, calada):
    """magia de mago de 1o circulo, de `dano` no alvo dado; calada = com a marca de quem pode lancar silenciado"""
    b = bytearray(luta.no_alvo(des.magia(12, dano, 0)))
    struct.pack_into("<H", b, 0x1C, 1)  # de mago: o silencio so vale para magia de livro
    struct.pack_into("<I", b, 0x34, 1)
    struct.pack_into("<H", b, 0x72 + 0xE, 30)  # alcance: lanca de onde esta
    b[0x9A + 0xC] = 1
    if calada:
        struct.pack_into("<I", b, 0x18, struct.unpack_from("<I", b, 0x18)[0] | SILENCIADO)
    return bytes(b)


def magias():
    salva40 = {f"UVRSAL{i}": des.magia(op, 40, 1) for i, op in enumerate((33, 34, 35, 36, 37))}  # os cinco salvamentos em 40: nunca passam
    um = bytearray(luta.no_alvo(des.magia(12, 1, 0)))
    um[0x9A + 0xC] = 1
    return {"UVRVIVE": mc.magias()["UVRVIVE"], "UVRCVIDA": luta.no_alvo(des.magia(18, 1000, 0)), "UVRFALA": magia_livro(FALA, False), "UVRMUDA": magia_livro(MUDA, True),
            "UVRCALA": des.magia(38, 0, 0), "UVRPING": bytes(um), "UVRANAO": des.magia(53, 0x6102, 0), "UVRHALF": des.magia(53, 0x6103, 0), **salva40}


def tabela(texto):
    """{linha: {coluna: valor}} de um 2DA"""
    ls = [x.split() for x in texto.splitlines() if x.strip()]
    return {x[0].upper(): dict(zip((c.upper() for c in ls[2]), x[1:])) for x in ls[3:]}


def nivel(limiares, xp):
    """o nivel que `xp` da numa linha da XPLEVEL (limiar do 1o, 2o... nivel)"""
    return sum(1 for q in limiares if q <= xp)


def pergaminho(itens):
    """(nome, magia, bytes) do 1o pergaminho de mago (tipo 11, SCRL*) que lanca magia de 1o circulo, com a magia trocada pela UVRPING; None se nao ha. itens = {nome: bytes}"""
    for n in sorted(x for x in itens if x.upper().startswith("SCRL")):
        b = itens[n]
        if b[:4] != b"ITM " or struct.unpack_from("<H", b, 0x1C)[0] != 11:
            continue
        oa, na = struct.unpack_from("<IH", b, 0x64)
        oe = struct.unpack_from("<I", b, 0x6A)[0]
        for h in range(oa, oa + 0x38 * na, 0x38):
            ne, pe = struct.unpack_from("<HH", b, h + 0x1E)
            for z in range(oe + 48 * pe, oe + 48 * (pe + ne), 48):
                res = b[z + 0x14:z + 0x1C].split(b"\0")[0].decode("latin-1").upper()
                if struct.unpack_from("<H", b, z)[0] in (146, 148) and res.startswith("SPWI1"):
                    novo = bytearray(b)
                    novo[z + 0x14:z + 0x1C] = b"UVRPING\0"
                    return n.upper(), res, bytes(novo)
    return None


def ilusao(magias_do_jogo):
    """(nome, estado) da 1a magia de mago de 1o circulo da escola das ilusoes que deixa um estado lido na ficha; None se nao ha. magias_do_jogo = {nome: bytes}"""
    for n in sorted(x for x in magias_do_jogo if re.fullmatch(r"SPWI1\d\d", x.upper())):
        b = magias_do_jogo[n]
        if b[:4] != b"SPL " or struct.unpack_from("<H", b, 0x1C)[0] != 1 or b[0x25] != 5:
            continue
        oe = struct.unpack_from("<I", b, 0x6A)[0]
        ops = [struct.unpack_from("<H", b, z)[0] for z in range(oe, len(b) - 47, 48)]
        if est := next((STATES[o] for o in ops if o in STATES), None):
            return n.upper(), est
    return None


def peso(base, quanto):
    """um item de prova (copia da adaga do jogo) que pesa `quanto`"""
    b = bytearray(base)
    struct.pack_into("<I", b, 0x4C, quanto)
    return bytes(b)


def fases(xp=40000, magia_ilusao=None):
    return separa(fases_juntas(xp, magia_ilusao))


def fases_juntas(xp=40000, magia_ilusao=None):
    ev = r.eval_

    def salva(nome):
        return (12000, f"uvLog('PARADA {nome}') " + ev("SaveGame(1)"))

    def em(quem, *acoes):
        return " ".join(ev(f'ActionOverride("{quem}",{a})') for a in acoes)

    def no_alvo(*spl):
        return em("UVT0", *(f'ApplySpellRES("{s}","{ALVO}")' for s in spl))

    def para(*quem):
        return " ".join(em(q, "ClearActions(Myself)") for q in quem)
    x, y = ONDE
    cria, vira = d.fases()[1:3]
    parado = [f'ChangeAIScript("",{n})' for n in ("OVERRIDE", "CLASS", "RACE", "GENERAL", "DEFAULT")]
    alvo = f"C:CreateCreature('OGRE01') {em(ALVO, *parado, f'JumpToPoint([{x}.{y}])', 'ChangeEnemyAlly(Myself,NEUTRAL)')} {no_alvo('UVRVIVE', 'UVRCVIDA')} " + ev(f"MoveViewPoint([{x}.{y}],INSTANT)")
    perto = " ".join(em(q, "ClearActions(Myself)", f"JumpToPoint([{x + dx}.{y + 70}])") for q, dx in zip((MAGA, "UVT0", "UVT1", "UVT3"), (-90, -30, 30, 90)))
    leva = []
    for nome, quem in LEITORES:
        leva += [(3000, f"uvQuem = '{quem}' uvLeva = {VEZES}"), (PASSO + 3000, f"uvLog('leva {nome}')"), salva(nome)]
    lanca = " ".join(em(MAGA, f'SpellNoDecRES("{s}","{ALVO}")', "Wait(3)") for s in ("UVRFALA", "UVRMUDA"))  # [Palpite] SpellNoDec nao pede a magia memorizada, mas passa pelo silencio
    sobe = [(300, ev(f'AddXPObject("UVT2",{xp})')), (500, "uvLog('xp')"), (800, f"{TELA}uvVai({SUBIDA})"),
            (1000, f"{TELA}uvLog('sobe ' .. tostring(characterScreen:IsLevelUpButtonClickable())) characterScreen:OnLevelUpButtonClick()"), (600, f"{TELA}uvAnda()"),
            (800, f"{TELA}uvVai({SUBIDA})"), (400, f"{TELA}uvMede('multi', {SUBIDA})"), (1200, f"{TELA}e:SelectEngine(worldScreen)"), salva("multi")]
    ax, ay = ANDA

    def caminhada(antes, depois, extra=""):
        pula = " ".join(em(q, "ClearActions(Myself)", f"JumpToPoint([{ax}.{ay + 40 * i}])") for i, q in enumerate(ANDAM))
        vai = " ".join(em(q, f"MoveToPoint([{ax + LONGE}.{ay + 40 * i}])") for i, q in enumerate(ANDAM))
        return [(3000, f"{extra} {pula} " + ev(f"MoveViewPoint([{ax + LONGE // 2}.{ay + 80}],INSTANT)")), salva(antes), (ANDA_MS, f"uvLog('ANDA {antes}') {vai}"), (1500, para(*ANDAM)), salva(depois)]
    pesa = em("UVT0", 'CreateItem("UVRPESOL",1,0,0)') + " " + em("UVT1", 'CreateItem("UVRPESOA",1,0,0)') + " " + em("UVT3", 'ApplySpellRES("UVRANAO",Myself)') + " " + em("UVT2", 'ApplySpellRES("UVRHALF",Myself)')
    alvos = ("UVT4", "UVT0")
    return [(cria[0], cria[1]), (vira[0], vira[1]), (4000, "if game:GetPartyAI() then game:ToggleAI() end " + alvo),
            (3000, " ".join(em(q, f'CreateItem("UVRPERG",{VEZES},0,0)') for _, q in LEITORES) + " " + perto), salva("s0"),
            *leva,
            (3000, para(MAGA) + " " + lanca), (6000, "uvLog('falou')"), salva("voz0"),
            (3000, em(MAGA, 'ApplySpellRES("UVRCALA",Myself)')), (3000, lanca), (6000, "uvLog('calada')"), salva("voz1"),
            *sobe,
            *caminhada("cal0", "cal1"), *caminhada("and0", "and1", pesa),
            (3000, " ".join(em(q, "ClearActions(Myself)", *(f'ApplySpellRES("UVRSAL{i}",Myself)' for i in range(5))) for q in alvos)),
            (6000, " ".join(em(MAGA, f'ForceSpellRES("{magia_ilusao}","{q}")', "Wait(3)") for q in alvos) if magia_ilusao else "uvLog('sem ilusao')"), (3000, "uvLog('iludiu')"), salva("ilus"),
            (1000, "uvLog('fim')")]


def lua(xp=40000, magia_ilusao=None):
    corpo = "".join(f"  {{{ms}, function() {ESPERA}{x[len(TELA):] if x.startswith(TELA) else p.PRONTO + x} end}},\n" for ms, x in fases(xp, magia_ilusao))
    return r.MOTOR + du.GASTA + pc.AJUDA + LEVA + "uvP = {\n" + corpo + "}\n"


def passos(xp=40000, magia_ilusao=None):
    fs = fases(xp, magia_ilusao)
    marcas = [(i, f"pula:UVREF.fase.{i}[.] espera:2 foto:{'calibra' if 'cal0' in x else 'anda'}") for i, (_, x) in enumerate(fs, 1) if "uvLog('ANDA" in x]
    marcas += [(i, f"pula:UVREF.fase.{i}[.] espera:3 saves:{nome},1") for nome, i in zip(PARADAS, (i for i, (_, x) in enumerate(fs, 1) if "SaveGame" in x))]
    return (v.ABRE + " ".join(z for _, z in sorted(marcas)) + f" pula:UVREF.fase.{len(fs)}[.]").split()


def ler(save):
    """{vida: do ogro, lugar, niveis, max, xp: {UVTn: ...}, efeitos: {UVTn: {recursos dos efeitos gravados}}}"""
    x = luta.ler(save)
    s = {"vida": x["inimigos"].get(ALVO), "lugar": {}, "niveis": {}, "max": {}, "xp": {}, "efeitos": {}}
    g = v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    for e in range(o, o + 352 * n, 352):
        co, ct = struct.unpack_from("<II", g, e + 4)
        f = v.c.ler_cre(g[co:co + ct])
        q = f["interno"].upper()
        s["lugar"][q], s["niveis"][q], s["max"][q], s["xp"][q] = struct.unpack_from("<HH", g, e + 0x20), f["niveis"][:2], f["vida max"], f["xp"]
        s["efeitos"][q] = {rec for (_, _, rec) in (*f["efeitos"], *f["passageiros"])}
    return s


def dist(a, b):
    return math.dist(a, b) if a and b else 0


def comparar(s, log, ctx):
    """[(regra, livro, medido, igual?)]; medido None = sem medida. s = {parada: ler(save)}, log = o registro da partida;
    ctx = {xp, xplevel: {FIGHTER, MAGE: [limiar por nivel]}, vida: {FIGHTER, MAGE: [vida cheia por nivel]}, ilusao: (magia, estado) ou None, pergaminho: nome ou None}"""
    out = []

    def vida(parada):
        return (s.get(parada) or {}).get("vida")

    def tirou(a, b):
        return vida(a) - vida(b) if vida(a) is not None and vida(b) is not None else None
    # 1. silencio
    controle, calada = tirou("24", "voz0"), tirou("voz0", "voz1")
    ok = controle == FALA + MUDA and calada in (0, FALA, MUDA, FALA + MUDA)
    for nome, dano, livro in (("com", FALA, "nao lanca"), ("sem", MUDA, "lanca")):
        saiu = ok and calada in (dano, FALA + MUDA)
        out.append((f"silenciado lanca magia {nome} componente verbal", livro, ("lancou" if saiu else "nao lancou") + f" (tirou {calada}; sem silencio, {controle})" if ok else None,
                    ok and saiu == (livro == "lanca")))
    # 2. pergaminho
    feitas = log.count("UVREF LEVA ")
    maga = tirou("s0", "maga")
    certo = ctx.get("pergaminho") and feitas == len(LEITORES) and maga is not None and maga >= VEZES * 0.9
    esperado, folga = round(VEZES * (1 - FALHA)), math.ceil(3 * math.sqrt(VEZES * FALHA * (1 - FALHA)))
    for antes, nome in (("maga", "9"), ("9", "10"), ("10", "24")):
        n = tirou(antes, nome)
        livro = f"0 de {VEZES}" if nome == "9" else f"{esperado} de {VEZES}, folga {folga}"
        out.append((f"ladrao de {nome}o nivel le pergaminho de mago", livro, f"{n} de {VEZES} (a maga: {maga})" if certo and n is not None else None,
                    bool(certo) and n is not None and (n == 0 if nome == "9" else abs(n - esperado) <= folga)))
    # 3. guerreiro/mago
    antes, depois = (s.get(z, {}) for z in ("s0", "voz1"))
    multi = s.get("multi", {})
    niveis, xl = multi.get("niveis", {}).get("UVT2"), ctx.get("xplevel", {})
    xp = ctx.get("xp", 0)
    livro = tuple(nivel(xl.get(c, ()), xp // 2) for c in ("FIGHTER", "MAGE"))
    inteiro = tuple(nivel(xl.get(c, ()), xp) for c in ("FIGHTER", "MAGE"))
    subiu = niveis and tuple(niveis) != (1, 1)
    out.append(("guerreiro/mago: a experiencia vai metade para cada classe", f"niveis {livro} com {xp}", f"niveis {tuple(niveis)} (sem dividir seriam {inteiro})" if subiu else None,
                bool(subiu) and tuple(niveis) == livro))
    tab = ctx.get("vida", {})
    medido = igual = None
    if subiu and tab.get("FIGHTER") and tab.get("MAGE") and antes.get("max", {}).get("UVT2") is not None:
        f, m = niveis
        soma = sum(tab["FIGHTER"][1:f]) + sum(tab["MAGE"][1:m])
        ganho = multi["max"]["UVT2"] - (depois.get("max") or antes["max"])["UVT2"]
        if abs(ganho - soma / 2) <= 1 or abs(ganho - soma) <= 1:
            medido, igual = f"ganhou {ganho} do 1/1 ao {f}/{m} (media {soma // 2}, soma {soma})", abs(ganho - soma / 2) <= 1
        else:
            print(f"vida do guerreiro/mago: ganhou {ganho}, nem a media ({soma // 2}) nem a soma ({soma}): a vida cheia ao subir nao pegou?")
    out.append(("guerreiro/mago: a vida sobe pela media das classes", "media dos dados das duas classes", medido, bool(igual)))
    # 4 e 5. caminhadas
    andou = {}
    for a, b in (("cal0", "cal1"), ("and0", "and1")):
        la, lb = (s.get(z, {}).get("lugar", {}) for z in (a, b))
        andou[a] = {q: dist(la.get(q), lb.get(q)) for q in ANDAM}
    cal, real = andou["cal0"], andou["and0"]
    base = cal.get(ANDAM[0])
    livre = base and all(abs(cal[q] / base - 1) <= 0.1 for q in ANDAM)
    if base and not livre:
        print(f"caminhada de controle desigual {cal}: obstaculo no caminho; nada de carga e raca se mede")
    razao = {q: real[q] / real[ANDAM[0]] for q in ANDAM} if livre and real.get(ANDAM[0]) else None
    for q, regra, livro, faixa in ((ANDAM[1], "carregado no limite da Forca anda como vazio", 1, (0.9, 1.1)), (ANDAM[2], "carregado 1 acima do limite perde um terco", "2/3", (0.59, 0.75)),
                                   (ANDAM[3], "anao anda a metade do humano", "1/2", (0.42, 0.58)), (ANDAM[4], "halfling anda a metade do humano", "1/2", (0.42, 0.58))):
        x = round(razao[q], 2) if razao else None
        out.append((regra, livro, x, x is not None and faixa[0] <= x <= faixa[1]))
    # 6. ilusao
    il = ctx.get("ilusao")
    ef = s.get("ilus", {}).get("efeitos", {})
    pegou = {q: il[0] in ef.get(q, set()) for q in ("UVT4", "UVT0")} if il else {}
    ok = bool(il) and pegou.get("UVT0")
    out.append(("Inteligencia 19: imune a ilusao do 1o circulo", "imune", f"{il[0]} ({il[1]}): {'pegou' if pegou['UVT4'] else 'nao pegou'} com 19; pegou com 10" if ok else None,
                bool(ok) and not pegou["UVT4"]))
    return out


def linha(regra, livro, medido, igual):
    return " ".join(("SEM MEDIDA" if medido is None else "igual    " if igual else "DIFERENTE", "|", str(regra), "| livro:", str(livro), "| jogo:", str(medido)))


def contexto(copia):
    """o que se le da copia antes de jogar: tabelas, pergaminho, ilusao, o peso do limite e os arquivos de prova"""
    from chave_jogo import K
    k = K(copia)
    ov = {z.name[:-4].upper(): z for z in (copia / "override").iterdir() if z.suffix.lower() in (".itm", ".spl")}

    def todos(ext, tipo, filtro):
        nomes = {n for n, t in k.r if t == tipo and filtro(n)} | {n for n, z in ov.items() if z.suffix.lower() == ext and filtro(n)}
        return {n: k.pega(n, tipo) for n in nomes}
    xp = tabela(k.pega("XPLEVEL", 0x3F4).decode("latin-1"))
    hpc = tabela(k.pega("HPCLASS", 0x3F4).decode("latin-1"))

    def cheia(classe):
        t = tabela(k.pega(hpc[classe]["TABLE"], 0x3F4).decode("latin-1"))
        out = []
        for _, l in sorted(((n, l) for n, l in t.items() if n.isdigit()), key=lambda z: int(z[0])):
            lados, dados, mais = (int(z) for z in list(l.values())[:3])  # lados, dados, soma: a ordem que o provar_progressao.py usa
            out.append(lados * dados + mais)
        return out
    linhas = {c: [int(z) for z in xp[c].values()] for c in ("FIGHTER", "MAGE")}
    total = 2 * max(linhas[c][NIVEL_ALVO - 1] for c in ("FIGHTER", "MAGE"))
    perg = pergaminho(todos(".itm", 0x3ED, lambda n: n.startswith("SCRL")))
    limite = int(tabela(k.pega("STRMOD", 0x3F4).decode("latin-1"))[str(FORCA)]["WEIGHT_ALLOWANCE"])
    adaga = k.pega("DAGG01", 0x3ED)
    arquivos = {"UVRPESOL.ITM": peso(adaga, limite), "UVRPESOA.ITM": peso(adaga, limite + 1), **({"UVRPERG.ITM": perg[2]} if perg else {})}
    return {"xp": total, "xplevel": linhas, "vida": {c: cheia(c) for c in ("FIGHTER", "MAGE")}, "ilusao": ilusao(todos(".spl", 0x3EE, lambda n: n.startswith("SPWI1"))),
            "pergaminho": perg[0] if perg else None, "arquivos": arquivos, "limite": limite}


@contextlib.contextmanager
def com_prova(copia, arquivos):
    """fichas de prova no lugar dos criados, os itens de prova no override, a subida pela tela e a vida cheia ao subir; tudo volta na saida"""
    normal, ganchos, ini = v.criados, r.GANCHOS, mv.INI
    postos = [copia / "override" / n for n in arquivos]
    try:
        v.criados = lambda gam: [(reg, ficha(i, f)) if i in FICHAS else (reg, f) for i, (reg, f) in enumerate(normal(gam))]
        r.GANCHOS, mv.INI = pc.GANCHOS, (*mv.INI, *INI)
        for z, (_, b) in zip(postos, arquivos.items()):
            z.write_bytes(b)
        yield
    finally:
        v.criados, r.GANCHOS, mv.INI = normal, ganchos, ini
        for z in postos:
            z.unlink(missing_ok=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar and not (a.copia / "override").is_dir():
        print("SEM PROVA: a copia nao tem override")
        return 2
    ctx = contexto(a.copia) if (a.copia / "chitin.key").exists() else {}
    print({k: x for k, x in ctx.items() if k != "arquivos"})
    if not a.so_comparar:
        if any((a.copia / "override" / n).exists() for n in ctx["arquivos"]):
            print("SEM PROVA: ha arquivo de prova no override (outra medida em curso?)")
            return 2
        il = ctx["ilusao"][0] if ctx["ilusao"] else None
        with com_prova(a.copia, ctx["arquivos"]):
            if not mv.jogar(a, magias(), lua(ctx["xp"], il), passos(ctx["xp"], il)):
                return 2
    arq = a.destino / "partida/jogo.log"
    log = arq.read_text(encoding="utf-8", errors="replace") if arq.exists() else ""
    if "UVREF PARADA" not in log:
        print("SEM PROVA: o registro da partida veio vazio")
        return 2
    print(*re.findall(r"UVREF ERRO.*", log), sep="\n")
    s = {}
    for nome in PARADAS:
        x = v.ultimo(a.destino / "partida" / nome)
        s[nome] = ler(x) if x else {}
    linhas = comparar(s, log, ctx)
    for z in linhas:
        print(linha(*z))
    return 2 if any(z[2] is None for z in linhas) else 0


if __name__ == "__main__":
    sys.exit(main())
