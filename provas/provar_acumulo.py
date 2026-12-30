#!/usr/bin/env python3
"""provar_acumulo.py - P164, numa COPIA: muitas magias na mesma pessoa, a ficha e o save conferidos, e tudo voltando quando vence (pc-linux, 25/12/2026).

Cinco pessoas da equipe: UVT0 recebe as de protecao, UVT1 as de melhora, UVT2 as maldicoes, UVT3 todas juntas; UVT4 e o CONTROLE: lanca so as maldicoes.
As magias saem dos dados: toda magia de jogador que deixa efeito com prazo em alguem, menos as que tiram a pessoa do jogo, mudam o corpo ou desfazem magia (--listar mostra as listas e o motivo das de fora).
Confere: (1) cada efeito dos dados esta na ficha, ou ha outra magia que o barra ou apaga; (2) os seis atributos da tela sao a base mais a soma dos efeitos;
(3) mais de um dia de jogo depois, a tela inteira e a ficha do save sao as de antes, descontado o que mudou tambem no controle.
Uso: python3 provar_acumulo.py COPIA DESTINO [--casos soma,miuda,juntas,forca] [--listar] [--so-comparar]     ~1,5 min por caso.  Saida 0 = tudo certo; 1 = algo diferente; 2 = falta prova.
"""
import argparse
import re
import struct
import sys
from pathlib import Path

import provar_resistencias as pr
import provar_risco as r

a, af, p, v, mm, E, NIVEL = r.a, r.af, r.p, r.v, r.mm, r.E, r.NIVEL
QUEM = {"protecao": f"{v.MARCA}0", "melhora": f"{v.MARCA}1", "maldicao": f"{v.MARCA}2", "todas": f"{v.MARCA}3"}
CONTROLE = f"{v.MARCA}4"
ATRIBUTO = {"str": (44, 0x238), "int": (19, 0x23A), "wis": (49, 0x23B), "dex": (15, 0x23C), "con": (10, 0x23D), "cha": (6, 0x23E)}
DEFESA = {0, 27, 28, 29, 30, 31, 84, 85, 86, 87, 88, 89, 83, 100, 101, 102, 120, 163, 166, 197, 198, 199, 200, 201, 202, 203, 204, 205, 206, 207, 212, 218, 219, 226, 227, 228, 259, 292, 299, 310, 318}
FORA = {"tira a pessoa do jogo": {5, 13, 24, 39, 45, 55, 109, 128, 134, 175, 185, 209, 210, 211, 213, 217, 235, 238, 241, 3, 154, 157, 158}, "muda o corpo ou poe arma na mao": {111, 135, 53, 66, 271},
        "desfaz magia": {58, 220, 221, 222, 223, 224, 229, 230}, "chama ou copia alguem": {67, 127, 331, 236, 151, 68}, "guarda magia ou para o tempo": {232, 231, 234, 257, 258, 260, 261, 265, 109 + 0x1000, 256},
        "abre o mapa e para o jogo": {239}, "muda de lugar": {124, 186, 311}, "tira niveis ou vida": {12, 25, 216, 18, 17}}
VALOR = {6, 10, 15, 19, 44, 49, 22, 23, 27, 28, 29, 30, 31, 33, 34, 35, 36, 37, 325, 166, 73}
VISUAL = {7, 8, 9, 50, 51, 52, 61, 65, 139, 141, 142, 174, 215, 269, 270, 291, 315, 327, 330, 328, 240, 287, 141, 321, 337, 336}
DIA = 9000
DOENCA = "SPPR320"
GRACA = "SPWI225"
FORA_DO_SAVE = {115, 119}  # o caso miuda mostrou: Conhecer Alinhamento e Imagem de Espelho sozinhas tambem nao ficam na lista do save
JUNTAS = ((10, 1, (2,)), (10, 1, (4, -2)), (10, 0, (4, 2, -2)), (17, 1, (2, -2)), (19, 1, (2, -2)))  # (Destreza, com Graca Felina?, outros efeitos de Destreza)
FIXA, PODER, SOMA, DOENTE = (44, 12, 1), (132, 3, 0), (44, 2, 0), (78, 3, 4)
FORCAS = ((FIXA, PODER), (PODER, FIXA), (SOMA, FIXA, DOENTE), (PODER, SOMA), (FIXA, PODER, SOMA, DOENTE))  # com Forca 10: a ordem entre o que fixa e o que soma, longe do teto de 25
CRIA_ITEM = {122}  # poe um item na mochila: nao fica na lista de efeitos
IDS, PRO = 0x3F0, 0x3FD
af.K.EXT.setdefault(IDS, "ids")
af.K.EXT.setdefault(PRO, "pro")
DESTREZAS = (10, 14, 17, 19, 20)
QUADRO = 15  # quadros por segundo do relogio do jogo


def opcodes(x, n, visto=None):
    """todos os opcodes da magia, tambem os das que ela lanca e os dos efeitos externos"""
    visto = visto if visto is not None else set()
    if n in visto or not x.tem(n, a.SPL):
        return set()
    visto.add(n)
    out = set()
    for op, _, _, _, _, rec in r.efeitos(x.k.pega(n, a.SPL), NIVEL):
        out.add(op)
        if op in (146, 148, 326, 232, 333):
            out |= opcodes(x, rec, visto)
        elif op in (177, 283) and x.tem(rec, r.EFF):
            e = x.k.pega(rec, r.EFF)
            out.add(struct.unpack_from("<I", e, 0x10)[0])
            if out & {146, 148, 326}:
                out |= opcodes(x, r.TEXTO(e[0x30:0x38]), visto)
    return out


def separar(x):
    """({grupo: [magia]}, {magia: motivo de ficar fora})"""
    grupos, fora = {g: [] for g in QUEM}, {}
    for n in sorted(x.do_jogador()):
        if not x.tem(n, a.SPL):
            continue
        b = x.k.pega(n, a.SPL)
        es = [e for e in r.efeitos(b, NIVEL) if e[0] not in VISUAL]
        prazo = [e for e in es if e[3] in (0, 10) and 30 <= e[4] < 0xFFFF]
        if not prazo:
            continue
        ops = opcodes(x, n)
        motivo = next((m for m, z in FORA.items() if ops & z), None) or ("lanca outra magia de tempos em tempos" if ops & {183, 272, 333} else None) or ("dura mais de um dia" if any(e[4] >= 7200 or e[3] not in (0, 10, 1) for e in es) else None)
        # efeito que fica para sempre (modo 1) so se for cura ou tirar outro efeito
        motivo = motivo or ("deixa efeito permanente" if any(e[3] == 1 and e[0] in {*DEFESA, 6, 10, 15, 19, 44, 49} for e in es) else None)
        if motivo:
            fora[n] = motivo
            continue
        hostil = struct.unpack_from("<I", b, 0x18)[0] & 0x400 or ops & {40, 74, 76, 78, 80, 38, 60} or any(e[0] in {*VALOR, 0} and e[1] < 0 and e[2] == 0 for e in prazo if e[0] not in (0, 54, 278))
        grupos["maldicao" if hostil else "protecao" if any(e[0] in DEFESA for e in prazo) else "melhora"].append(n)
    return repartir(grupos), fora


def repartir(grupos):
    """a ordem de lancar, que decide o resultado (25/12: os dois mortos da partida das 18h44).
    Causar Doenca tira 5d4 de Forca e Raio de Enfraquecimento a fixa em 5: juntos, Forca zero, e o jogo mata. Por isso a doenca vai para quem esta com a Forca alta (melhora, por ultimo).
    Em 'todas' as maldicoes vem ANTES: depois do Desvio de Feitico elas voltam para quem lancou, e era o controle que morria."""
    ruins = [n for n in grupos["maldicao"] if n != DOENCA]
    bem = [*grupos["protecao"], *grupos["melhora"]]
    return {"protecao": grupos["protecao"], "melhora": [*grupos["melhora"], *[n for n in grupos["maldicao"] if n == DOENCA]], "maldicao": ruins, "todas": [*ruins, *bem]}


def ve(quando):
    out = [(900, "e:SelectEngine(characterScreen)")]
    for i in range(1, 6):
        out += [(900, f"Infinity_OnPortraitLClick({i})"), (900, f"uvD('ficha {quando} {i} ', characters[currentID], 4)")]
    return out + [(500, "e:SelectEngine(worldScreen)"), (200, f"uvLog('visto {quando}.')")]


def projeteis(x):
    """{numero: nome} do PROJECTL.IDS, que escreve em hexadecimal"""
    linhas = (w.split() for w in x.k.pega("PROJECTL", IDS).decode("latin1").splitlines())
    return {int(w[0], 0): w[1].upper() for w in linhas if len(w) > 1 and w[0][:1].isdigit()}


def jeitos(x, grupos):
    """{magia: letra} do jeito de lancar. p = a propria pessoa, em si; m = maldicao, vem do controle; o = o jogo proibe lancar em si (efeito 324, linha 43 do SPLPROT: Exaltacao), vem do controle;
    i = o projetil so pega INIMIGO (bit 0x40 do .pro: Maldicao, Diminuir Velocidade, Maldicao Maior, Palavra de Poder: Cegar): da propria equipe nao pegaria, entao durante a partida a magia da COPIA fica com o projetil comum (sem_mira)"""
    nomes, ruins, out = projeteis(x), {*grupos["maldicao"], DOENCA}, {}
    for n in grupos["todas"] + [DOENCA]:
        b = x.k.pega(n, a.SPL)
        pro = nomes.get(struct.unpack_from("<H", b, r.forma(b, NIVEL)[0] + 0x26)[0] - 1)
        z = x.k.pega(pro, PRO) if pro and x.tem(pro, PRO) else b""
        so_inimigo = len(z) > 0x204 and struct.unpack_from("<I", z, 0x200)[0] & 0x40
        proibe = any(e[0] == 324 and e[2] == 43 for e in r.efeitos(b, NIVEL))
        out[n] = "i" if n in ruins and so_inimigo else "m" if n in ruins else "o" if proibe else "p"
    return out


def lotes(grupos, jeito):
    """{magia de prova: (grupo, [magias])}: cada uma conjura ate 8 das do jogo, na hora e no nivel 20. ApplySpellRES direto usaria a forma de nivel 1, que vence em 6 s"""
    out = {}
    for g, ns in grupos.items():
        for letra in "miop" if g == "todas" else "opmi":
            xs = [n for n in ns if jeito[n] == letra]
            for i in range(0, len(xs), 8):
                out[f"uva{letra}{len(out):03}"] = (g, xs[i:i + 8])
    return out


def sem_mira(b):
    """a magia com o projetil comum em todas as formas; efeitos, prazos e jogadas ficam os dela"""
    b = bytearray(b)
    o, n = struct.unpack_from("<IH", b, 0x64)
    for i in range(n):
        struct.pack_into("<H", b, o + 40 * i + 0x26, 1)
    return bytes(b)


def de_prova(ms):
    """efeito 146 do tipo 2: lanca no nivel ESCRITO. O tipo 1 usa o nivel de quem lanca, e o guerreiro que lanca em si saia com a forma de nivel 1 (25/12: Barreira Elemental de 6 s, vencida antes do save)"""
    return pr.magia([(146, NIVEL, 2, 1, 0, 0, m) for m in ms])


def lanca(nome, grupo):
    """uvap = a propria pessoa lanca nela mesma, porque Armadura, Pele de Pedra e outras so valem em quem lanca (25/12: caiam todas no controle); as outras vem do controle"""
    if nome[3] != "p":
        return E(f'ActionOverride("{CONTROLE}",ApplySpellRES("{nome}","{QUEM[grupo]}"))')
    return E(f'ActionOverride("{QUEM[grupo]}",ApplySpellRES("{nome}",Myself))')


def fases(grupos, jeito):
    salva = (3000, E("SaveGame(1)"))
    out = [(800, "uvLog('comeca')"), salva, *ve("antes")]
    out += [(300, lanca(n, g)) for n, (g, _) in lotes(grupos, jeito).items()]
    out += [(2000, "uvLog('lancadas')"), salva, *ve("com")]
    return out + [(2500, E(f"AdvanceTime({DIA})")), (2500, E(f"AdvanceTime({DIA})")), salva, *ve("depois"), (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


ROTEIRO = {"forca": "log:UVREF.comeca log:UVREF.lancadas log:UVREF.visto.com[.] log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim",
           "soma": "log:UVREF.comeca log:UVREF.visto.antes[.] log:UVREF.lancadas foto:lancadas log:UVREF.visto.com[.] foto:com log:UVREF.visto.depois[.] log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim",
           "juntas": "log:UVREF.comeca log:UVREF.lancadas log:UVREF.visto.com[.] log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim",
           "miuda": "log:UVREF.comeca log:UVREF.lancadas foto:lancadas log:UVREF.visto.com[.] log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim"}


def fases_miudas():
    """Graca Felina em cinco Destrezas, Imagem de Espelho e Conhecer Alinhamento sozinhas: o que o jogo guarda na ficha quando nada as atrapalha"""
    out = [(800, "uvLog('comeca')"), (800, E(f'MoveViewObject("{v.MARCA}0",INSTANT)')), (2500, E("SaveGame(1)"))]
    out += [(300, E(f'ActionOverride("{v.MARCA}{i}",ApplySpellRES("uvag","{v.MARCA}{i}"))')) for i in range(5)]
    out += [(300, E(f'ActionOverride("{v.MARCA}0",ApplySpellRES("uvae",Myself))')), (300, E(f'ActionOverride("{v.MARCA}1",ApplySpellRES("uvac",Myself))'))]
    return out + [(1500, "uvLog('lancadas')"), (3000, E("SaveGame(1)")), *ve("com"), (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def fases_juntas(prova="uvad"):
    out = [(800, "uvLog('comeca')"), (2500, E("SaveGame(1)"))]
    out += [(400, E(f'ActionOverride("{v.MARCA}{i}",ApplySpellRES("{prova}{i}",Myself))')) for i in range(5)]
    return out + [(1500, "uvLog('lancadas')"), (3000, E("SaveGame(1)")), *ve("com"), (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def conferir_juntas(pasta):
    ss, ts, out = dos_saves(pasta), telas((pasta / "jogo.log").read_text(errors="replace")), []
    if len(ss) != 2 or len(ts) != 5:
        return [(None, f"juntas: {len(ss)} saves de 2 e {len(ts)} fichas de 5")]
    for i, (d, g, _) in enumerate(JUNTAS):
        f = ss[1][1][f"{v.MARCA}{i}"]
        tela, quer = int(ts["com", i + 1]["attr.dex.current"]), soma(f, 15, d)
        out.append((tela == quer, f"juntas: Destreza {d}, {'com' if g else 'SEM'} Graca Felina, efeitos {[e[1:3] for e in na_ficha(f) if e[0] == 15]}: tela {tela}, soma {quer}"))
    return out


def conferir_forca(pasta):
    ss, ts, out = dos_saves(pasta), telas((pasta / "jogo.log").read_text(errors="replace")), []
    if len(ss) != 2 or len(ts) != 5:
        return [(None, f"forca: {len(ss)} saves de 2 e {len(ts)} fichas de 5")]
    for i in range(5):
        f = ss[1][1][f"{v.MARCA}{i}"]
        tela, quer = int(ts["com", i + 1]["attr.str.current"]), soma(f, 44, 10)
        out.append((tela == quer, f"forca: Forca 10, efeitos {[e[:3] for e in na_ficha(f) if e[0] in (44, 132, 78)]}: tela {tela}, conta {quer}"))
    return out


def conferir_miudas(pasta):
    ss, ts, out = dos_saves(pasta), telas((pasta / "jogo.log").read_text(errors="replace")), []
    if len(ss) != 2 or len(ts) != 5:
        return [(None, f"miuda: {len(ss)} saves de 2 e {len(ts)} fichas de 5")]
    for i, d in enumerate(DESTREZAS):
        f = ss[1][1][f"{v.MARCA}{i}"]
        tela, dado = int(ts["com", i + 1]["attr.dex.current"]), [e[1:3] for e in na_ficha(f) if e[0] == 15]
        out.append((d < tela <= 20 or tela == d == 20, f"miuda: Graca Felina com Destreza {d}: tela {tela}, guardado {dado} (o texto diz: nunca passa de 20)"))
    for i, (op, nome) in enumerate(((119, "Imagem de Espelho"), (115, "Conhecer Alinhamento"))):
        tem = [e for e in na_ficha(ss[1][1][f"{v.MARCA}{i}"]) if e[0] == op]
        out.append((True, f"miuda: {nome} sozinha: {'fica' if tem else 'NAO fica'} na lista de efeitos do save"))
    return out


def dos_saves(pasta):
    out = {}
    for s in Path(pasta).glob("s0/000000001-*"):
        g = v.gam_de(s).read_bytes()
        out[struct.unpack_from("<I", g, 8)[0]] = {v.c.txt(f[0x280:0x2A0]): f for _, f in v.criados(g)}
    return [(t, out[t]) for t in sorted(out)]


def na_ficha(f):
    """[(op, p1, p2, modo, magia, recurso)] guardados na ficha"""
    t = lambda b: b.split(b"\0")[0].decode("latin1").upper()  # noqa: E731
    o, n = struct.unpack_from("<II", f, 0x2C4)
    return [(struct.unpack_from("<I", f, z + 8)[0], *struct.unpack_from("<iI", f, z + 0x14), struct.unpack_from("<I", f, z + 0x1C)[0], t(f[z + 0x8C:z + 0x94]), t(f[z + 0x28:z + 0x30])) for z in range(o, o + 264 * n, 264)]


def telas(log):
    """{(quando, vaga): {campo: valor}}"""
    out = {}
    for q, i, campo, valor in re.findall(r"UVREF ficha (\w+) (\d) \.?(\S+) = (.*)", log):
        out.setdefault((q, int(i)), {})[campo] = valor.strip()
    return out


def fim(f):
    """[(magia, opcode, quadro do relogio em que vence)] da ficha"""
    o, n = struct.unpack_from("<II", f, 0x2C4)
    return [(f[z + 0x8C:z + 0x94].split(b"\0")[0].decode("latin1").upper(), *struct.unpack_from("<I", f, z + 8), *struct.unpack_from("<I", f, z + 0x20)) for z in range(o, o + 264 * n, 264)]


def morto(f):
    """o jogo guarda o morto com a ficha inteira: sem isto, 'voltou ao que era' passava com a pessoa morta"""
    return bool(struct.unpack_from("<I", f, 0x20)[0] & 0xFC0) or struct.unpack_from("<h", f, 0x24)[0] <= 0


def sumiram(x, ns, f):
    """[(magia, efeitos que os dados mandam e a ficha nao tem, por que)]"""
    tem, out = na_ficha(f), []
    imune = {e[2] for e in tem if e[0] == 101}
    barra = {e[5] for e in tem if e[0] in (206, 318)}
    for i, n in enumerate(ns):
        quer = [e for e in r.efeitos(x.k.pega(n, a.SPL), NIVEL) if e[3] in (0, 10) and 30 <= e[4] < 0xFFFF and e[0] not in VISUAL | {146, 148, 326, 177, 283, 318, 321, 324, 206, 172, 171}]
        falta = [e[0] for e in quer if not any(z[0] == e[0] and z[4] == n for z in tem)]
        if not falta:
            continue
        depois = [m for m in ns[i:] if any(e[0] == 321 and e[5] == n for e in r.efeitos(x.k.pega(m, a.SPL), NIVEL)) and m != n]
        por = f"apagada por {depois}" if depois else "a pessoa ficou imune a esta magia" if n in barra else "imune ao efeito" if set(falta) <= imune else "poe um item na mochila, nao um efeito" if set(falta) <= CRIA_ITEM else "o jogo nao guarda este efeito no save (caso miuda)" if set(falta) <= FORA_DO_SAVE else None
        out.append((n, sorted(set(falta)), por))
    return out


def prazos_errados(x, ns, f, de, ate):
    """[(magia, opcode, segundos na ficha, segundos dos dados)]: o prazo gravado tem de ser o da forma de nivel 20, contado de algum instante entre os dois saves"""
    out = []
    for n, op, vence in fim(f):
        quer = {e[4] for e in r.efeitos(x.k.pega(n, a.SPL), NIVEL) if e[0] == op and e[3] == 0 and e[4]} if n in ns else set()
        if quer and not any(de <= vence / QUADRO - q <= ate for q in quer):
            out.append((n, op, round(vence / QUADRO - ate), str(sorted(quer))))
    return sorted(set(out))


def soma(f, op, base):
    """na ordem da ficha, a que FIXA substitui o que havia, inclusive o Poder Sagrado (132) lancado antes; depois entram todas as que somam, de qualquer posicao, menos a doenca.
    A imbecilidade deixa a Inteligencia em 3"""
    es, tot = na_ficha(f), base
    for e in es:
        if e[0] == op and e[2] == 1:
            tot = e[1]
        elif e[0] == 132 and op in (44, 15, 10):  # Utilizar Poder Sagrado: um efeito so soma em Forca, Destreza e Constituicao
            tot += e[1]
    tot += sum(e[1] for e in es if e[0] == op and e[2] in (0, 3))
    if op == 44:
        tot -= sum(e[1] for e in es if e[0] == 78 and e[2] == 4)
    if op == 19 and any(e[0] == 76 for e in es):
        return 3
    return max(1, min(25, tot))


def conferir(x, grupos, pasta):
    """[(certo?, texto)]"""
    ss, ts, out = dos_saves(pasta), telas((pasta / "jogo.log").read_text(errors="replace")), []
    if len(ss) != 3 or len(ts) != 15:
        return [(None, f"{len(ss)} saves de 3 e {len(ts)} fichas de 15")]
    (t0, antes), (t1, com), (_, depois) = ss
    for q in [*QUEM.values(), CONTROLE]:
        m = [quando for quando, z in (("antes", antes), ("com as magias", com), ("depois", depois)) if morto(z[q])]
        out.append((not m, f"{q}: {'MORREU, visto no save ' + ', '.join(m) if m else 'viva nos tres saves'}"))
    muda = lambda i: {c for c in {*ts["antes", i], *ts["depois", i]} if ts["antes", i].get(c) != ts["depois", i].get(c)}  # noqa: E731
    normal = muda(5)
    cru = lambda f: [e for e in na_ficha(f)]  # noqa: E731
    # as magias de raio alcancam quem esta perto, inclusive o controle: nele so se exige que tudo volte
    vieram = sorted({e[4] for e in cru(com[CONTROLE]) if e not in cru(antes[CONTROLE])})
    out.append((sorted(cru(antes[CONTROLE])) == sorted(cru(depois[CONTROLE])), f"controle: recebeu so de magia de raio ou do que lancou {vieram}; depois de um dia voltou ao que era"))
    for vaga, (g, quem) in enumerate(QUEM.items(), 1):
        ns = grupos[g]
        if morto(com[quem]) or morto(depois[quem]):
            continue  # ja contado como erro: ficha de morto nao prova nada
        novos = [e for e in cru(com[quem]) if e not in cru(antes[quem])]
        out.append((len({e[4] for e in novos}) > len(ns) // 3, f"{g}: {len(ns)} magias lancadas, {len({e[4] for e in novos})} na ficha, {len(novos)} efeitos ao mesmo tempo"))
        for n, falta, por in sumiram(x, ns, com[quem]):
            nome = x.texto(struct.unpack_from("<i", x.k.pega(n, a.SPL), 8)[0])
            out.append((bool(por), f"{g}: {n} {nome}: sem os efeitos {falta}: {por or 'SEM MOTIVO ACHADO'}"))
        z = prazos_errados(x, ns, com[quem], t0, t1)
        out.append((not z, f"{g}: prazo de cada efeito igual ao dos dados no nivel {NIVEL}: {z or 'todos'}"))
        for nome, (op, lugar) in ATRIBUTO.items():
            tela = ts["com", vaga].get(f"attr.{nome}.current")
            quer = soma(com[quem], op, com[quem][lugar])
            out.append((None if tela is None else int(tela) == quer, f"{g}: {nome} na tela {tela}, base {com[quem][lugar]} mais efeitos = {quer}"))
        sobrou = [e for e in cru(depois[quem]) if e not in cru(antes[quem])]
        perdeu = [e for e in cru(antes[quem]) if e not in cru(depois[quem])]
        out.append((not sobrou and not perdeu, f"{g}: depois de vencer sobraram {sobrou} e sumiram {perdeu}"))
        ficha = v.c.diferencas(v.c.ler_cre(antes[quem]), v.c.ler_cre(depois[quem]))
        out.append((not ficha, f"{g}: ficha do save depois de vencer: {ficha or 'igual'}"))
        tela = {c: (ts["antes", vaga].get(c), ts["depois", vaga].get(c)) for c in sorted(muda(vaga) - normal)}
        out.append((not tela, f"{g}: tela depois de vencer: {tela or 'igual'}"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--listar", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--casos", default="soma,miuda,juntas,forca", help="soma = as 134 magias; miuda = Graca Felina, Imagem de Espelho e Conhecer Alinhamento sozinhas")
    o = ap.parse_args(argv)
    o.copia = o.copia.resolve()
    if not o.copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    x = af.Feiticos(o.copia)
    grupos, fora = separar(x)
    nome = lambda n: x.texto(struct.unpack_from("<i", x.k.pega(n, a.SPL), 8)[0])  # noqa: E731
    if o.listar:
        for g in ("protecao", "melhora", "maldicao"):
            print(f"{g} ({len(grupos[g])}):", ", ".join(f"{n} {nome(n)}" for n in grupos[g]))
        for m in sorted(set(fora.values())):
            z = [nome(n) for n in fora if fora[n] == m]
            print(f"FORA, {m} ({len(z)}):", ", ".join(z))
        return 0
    jeito = jeitos(x, grupos)
    quais = o.casos.split(",")
    if not o.so_comparar:
        reg, molde = next(z for z in v.criados(v.gam_de(r.equipe_padrao()).read_bytes()) if z[1][0x273] == 2)
        provas = {n: de_prova(ms) for n, (_, ms) in lotes(grupos, jeito).items()} | {"uvag": de_prova(["SPWI225"]), "uvae": de_prova(["SPWI212"]), "uvac": de_prova(["SPWI208"])}
        provas |= {f"uvad{i}": pr.magia([(146, NIVEL, 2, 1, 0, 0, GRACA)] * g + [(15, n, 0, 0, 600, 0) for n in mais]) for i, (_, g, mais) in enumerate(JUNTAS)}
        provas |= {f"uvaf{i}": pr.magia([(*e, 0, 600, 0) for e in es]) for i, es in enumerate(FORCAS)}
        provas |= {n: sem_mira(x.k.pega(n, a.SPL)) for n in jeito if jeito[n] == "i"}
        arq = {o.copia / "override" / f"{n}.spl": b for n, b in provas.items()}

        era = {f: o.destino.resolve() / "guardadas" / f.name for f in (o.copia / "override").iterdir() if f.name.lower() in {g.name.lower() for g in arq}}
        if [f for f in era if f.name.lower().startswith("uva")]:
            ap.error("sobrou magia de prova de uma partida interrompida na copia")

        def equipe(destreza=None, atributo="dex"):
            z = [bytearray(mm.ficha(molde, 2, (NIVEL, 0))) for _ in range(4)] + [bytearray(mm.ficha(molde, 14, (NIVEL, NIVEL)))]
            for f, d in zip(z, destreza or ()):
                f[ATRIBUTO[atributo][1]] = d
            return [(reg, bytes(f)) for f in z]
        try:
            for f, g in era.items():  # mover, e nao regravar: a impressao da copia conta a data do arquivo
                g.parent.mkdir(parents=True, exist_ok=True)
                r.shutil.move(f, g)
            for f, b in arq.items():
                f.write_bytes(b)
            for c in quais:
                base = o.destino / f"base-{c}"
                r.shutil.rmtree(base, ignore_errors=True)
                r.shutil.copytree(p.BASE, base)
                gam = v.gam_de(base)
                gam.write_bytes(mm.forte(v.montar(gam.read_bytes(), equipe([10] * 5, "str") if c == "forca" else equipe({"miuda": DESTREZAS, "juntas": [z[0] for z in JUNTAS]}.get(c)))))
                f = fases_miudas() if c == "miuda" else fases_juntas() if c == "juntas" else fases_juntas("uvaf") if c == "forca" else fases(grupos, jeito)
                for y in p.rodar(o.copia, o.destino, {c: f}, {c: ROTEIRO[c]}, base=base, juntos=1)[c]:
                    if y.startswith(("ERRO", "nao")) and "attributeItems" not in y:
                        print(y)
        finally:
            for f in arq:
                f.unlink(missing_ok=True)
            for f, g in era.items():
                if g.exists():
                    r.shutil.move(g, f)
    conta = {True: 0, False: 0, None: 0}
    for c in quais:
        for ok, texto in conferir_miudas(o.destino / c) if c == "miuda" else conferir_juntas(o.destino / c) if c == "juntas" else conferir_forca(o.destino / c) if c == "forca" else conferir(x, grupos, o.destino / c):
            conta[ok] += 1
            print(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'ERRO':9} {texto}")
    print(f"{conta[True]} certas, {conta[False]} diferentes, {conta[None]} sem prova")
    return 2 if conta[None] else int(bool(conta[False]))


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
