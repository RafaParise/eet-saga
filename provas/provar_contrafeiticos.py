#!/usr/bin/env python3
"""provar_contrafeiticos.py - P179, numa COPIA: cada contrafeitico contra cada protecao e cada estado que um feitico do jogador deixa, EM JOGO (univo-core, 25/12/2026).

  censo     cada feitico do jogador aplicado sozinho num bicho; o save diz que efeitos ficaram, com nivel, escola, tipo e se se dissipa (censo.json)
  nada      os mesmos bichos sem contrafeitico nenhum: o CONTROLE. O que some sozinho nao conta para ninguem
  SPWI513.. um caso por contrafeitico: os bichos do censo levam o contrafeitico do protagonista; antes e depois, lidos no save
A regra do motor (lida no executavel em 25/12):
  58        um sorteio de 0 a 99 por criatura; sai o efeito que se dissipa (bit 0) se o sorteio passa de 50 + 5 x (nivel dele - nivel de quem dissipa), ou 50 + 10 x a diferenca quando ele e maior. 0 nunca tira.
            Igual: 49%. Dez acima: 99%. Cinco abaixo: NUNCA (o texto do jogo promete 1%).
  220, 221  tiram todos os da escola ou do tipo com nivel ate o parametro 1, menos os de duracao permanente (modo 9)
  229, 230  escolhem o de MAIOR nivel (nivel 0 nunca) ate o parametro 1 e tiram tudo o que veio da mesma magia
  337       tira todos daquele numero de efeito
  200, 201, 259   seguram o contrafeitico do nivel que citam e perdem esse tanto de niveis (Desvio 12 vira 7 com um Fender, nivel 5); em 0 a magia inteira cai. Nivel 10 (Golpe de Feitico) passa
  226       segura um e cai (Escudo de Feitico)
  204       (Imunidade: Abjuracao) segura o contrafeitico da escola dela e nao se gasta; o Golpe de Feitico, de poder 10, passa (os dois vistos em jogo)
  tipo 4    (ataque magico: SPWI321, SPWI419) nem gasta 200, 201 e 259 nem para no 204: ele existe para tirar essas protecoes. So o Escudo de Feitico (226) o segura
Uso: python3 provar_contrafeiticos.py COPIA DESTINO --casos censo
     python3 provar_contrafeiticos.py COPIA DESTINO --casos niveis      (o Remover Magia de seis niveis contra magia de nivel 20)
     python3 provar_contrafeiticos.py COPIA DESTINO --casos nada,SPPR403 --feiticos SPPR650,SPWI116 --vezes 40      (poucos feiticos, muitas criaturas: separa o acaso da regra)
     python3 provar_contrafeiticos.py COPIA DESTINO [--casos nada,SPWI513] [--so-comparar] [--listar]
Saida 0 = tudo como a regra; 1 = algo diferente; 2 = falta prova.
"""
import argparse
import collections
import json
import os
import re
import struct
import sys
import time
from pathlib import Path

import provar_resistencias as pr

r = pr.r
a, af, p, v, mm, E = r.a, r.af, r.p, r.v, r.mm, r.E
CONTRA = ["SPPR303", "SPWI302", "SPWI326", "SPCL231", "SPWI321", "SPWI322", "SPWI419", "SPWI513", "SPWI515", "SPWI608", "SPWI609", "SPPR505", "SPWI704", "SPWI705", "SPWI805", "SPWI903",
          "SPPR309", "SPWI203", "SPWI630", "SPPR403", "SPPR350", "ILMENDU"]
# o ApplySpellRES usa sempre a 1a forma do feitico. A do Dissipar do clerigo (SCS) so o relanca em area a partir do alvo: 160 areas juntas derrubaram o jogo 3 vezes, e nada saiu.
# Lancado de verdade ele funciona em todo nivel (provar_dissipar_clerigo.py). Contrafeitico de varias formas entra por uma copia so com a ultima
SEM_FORMA_1 = {n: "UV" + n[2:] for n in ("SPPR303", "SPCL231", "SPWI608", "SPWI805", "SPWI630", "SPPR403", "ILMENDU")}
EM_SI = {"SPWI630"}  # o Escudo Antimagia so age em quem o lanca: cada criatura o lanca nela mesma
TIRA = {58, 220, 221, 229, 230, 337}
# efeito que cura: os que ele tira, todos. Sono, veneno, atordoamento, cegueira, loucura, doenca, surdez, invisibilidade, medo, paralisia (lida no executavel) e confusao
CURA = {2: (39,), 11: (25,), 46: (45,), 75: (74,), 77: (76,), 79: (78,), 81: (80,), 116: (20,), 161: (24,), 162: (109, 175), 242: (128,)}
PELO_NOME = 321  # tira tudo o que veio daquele feitico
ICONE = 240  # tira o icone (efeito 142) daquele numero; fora de TIRA para nao mudar os grupos da prova
# abrem janela, criam gente, mudam de area ou param o tempo: nao cabem num bicho parado
NAO_CABE = {67: "invoca", 127: "invoca", 151: "invoca", 331: "invoca", 236: "imagem projetada", 260: "sequenciador", 257: "sequenciador", 258: "sequenciador", 214: "abre a escolha", 310: "para o tempo",
            186: "leva embora", 211: "aprisiona", 213: "labirinto", 124: "teleporta", 13: "mata", 238: "desintegra", 134: "petrifica", 209: "mata", 122: "cria item",
            239: "abre o mapa e para o mundo"}
SEM_TIPO = {6, 8}  # invocacao e sequenciador
# quem tem um destes vai sozinho no bicho: ou muda o que entra depois, ou tira a pessoa de acao
SOZINHO = {100, 101, 102, 197, 198, 199, 200, 201, 202, 203, 204, 205, 206, 207, 212, 223, 226, 227, 228, 259, 292, 318, 321, 324, 326, 5, 24, 39, 45, 74, 76, 109, 128, 135, 154, 157, 158, 175, 185, 241, 20, 166, 53, 335,
           17, 18, 12, 25, 78, 216, *TIRA}
GASTA = {200, 201, 259}
VISAO = (328, 72)  # a marca da Visao Verdadeira: ela apaga as ilusoes do proprio bicho de rodada em rodada (28/12: a Imagem Refletida do mesmo grupo sumiu no controle), entao tambem vai sozinha
ATAQUE = 4  # tipo secundario "ataque magico"
AZAR = 7  # o Dissipar falha 1 vez em 100 mesmo com 39 niveis de vantagem: ate 7 de 260 criaturas e acaso (3 desvios)
# uma protecao por cima de outra: a de dentro cai?
DENTRO, CAMADAS = ["SPWI408", "SPWI406"], ["SPWI590", "SPWI519", "SPWI522", "SPWI701", "SPWI318", "SPWI618", "SPWI902", "SPWI406", "SPWI602", "SPWI630", "SPPR701", "SPWI606"]
POR_JOGO, NO_GRUPO, VIDA = 160, 6, 5000
QUEM, NIVEL = "uvquem", 40  # quem lanca os contrafeiticos
NIVEIS, DELE, VEZES, ALVO = (15, 16, 18, 20, 24, 30), 20, 26, "SPWI102"  # caso `niveis`: quem dissipa, quem lancou, criaturas por nivel, o que se dissipa


def nome(x, n):
    return x.texto(struct.unpack_from("<i", x.k.pega(n, a.SPL), 8)[0])


def estados(x):
    """([feiticos que cabem na prova], {feitico: por que ficou fora})"""
    bons, fora = [], {}
    todos = set(x.do_jogador())
    for n in sorted(todos):  # a Imunidade a Feiticos e outras abrem uma escolha: entram as opcoes dela
        if x.tem(n, a.SPL):
            for op, _, _, _, _, rec in r.efeitos(x.k.pega(n, a.SPL), 40):
                if op == 214 and rec and x.tem(rec, a.DOISDA):
                    for linha in x.k.pega(rec, a.DOISDA).decode("latin1").upper().split("\n")[3:]:
                        todos |= {z for z in linha.split()[1:] if x.tem(z, a.SPL)}
    for n in sorted(todos):
        if not x.tem(n, a.SPL):
            fora[n] = "sem arquivo"
            continue
        b = x.k.pega(n, a.SPL)
        ops = [e[0] for e in r.efeitos(b, pr.NIVEL_ALVO)]
        ruim = next((NAO_CABE[z] for z in ops if z in NAO_CABE), None)
        if b[0x27] in SEM_TIPO:
            fora[n] = "invocacao ou sequenciador"
        elif ruim:
            fora[n] = ruim
        else:
            bons.append(n)
    return bons, fora


def bicho(molde, nome, nivel=0):
    """o ogro neutro; com nivel, um clerigo/mago daquele nivel nas duas classes (e dele que sai o nivel de quem lancou)"""
    b = bytearray(pr.bicho(molde, nome))
    struct.pack_into("<HH", b, 0x24, VIDA, VIDA)
    b[0x234:0x237] = bytes([nivel or 1, nivel or 1, 1])
    if nivel:
        b[0x273] = 14
    return bytes(b)


def efeitos(f):
    """[(op, poder, p1, p2, modo, fim, escola, dissipa?, nivel de quem lancou, tipo, fonte, recurso)] da ficha no save"""
    o, n = struct.unpack_from("<II", f, 0x2C4)
    out = []
    for z in range(o, o + 264 * n, 264):
        g = lambda t, z=z: struct.unpack_from("<I", f, z + t)[0]  # noqa: E731
        out.append((g(8), g(0x10), struct.unpack_from("<i", f, z + 0x14)[0], g(0x18), g(0x1C), g(0x20), g(0x44), g(0x54) & 1, g(0xC0), g(0xC8), v.c.txt(f[z + 0x8C:z + 0x94]).upper(), v.c.txt(f[z + 0x28:z + 0x30]).upper()))
    return out


def remocoes(x, n, fundo=0, nivel=pr.NIVEL_ALVO):
    """[(op, p1, p2, poder)] das remocoes que o contrafeitico poe no ALVO, tambem as que vem por outra magia chamada (146, 326)"""
    b = x.k.pega(n, a.SPL)
    h, *_ = r.forma(b, nivel)
    o, = struct.unpack_from("<I", b, 0x6A)
    q, j = struct.unpack_from("<HH", b, h + 0x1E)
    jg, ng = struct.unpack_from("<HH", b, 0x6E)
    out = []
    for z in [*range(o + 48 * jg, o + 48 * (jg + ng), 48), *range(o + 48 * j, o + 48 * (j + q), 48)]:
        op, alvo, poder, p1, p2, modo = struct.unpack_from("<HBBiIB", b, z)
        rec = r.TEXTO(b[z + 0x14:z + 0x1C]).upper()
        if alvo == 1 and b[h + 0xC] != 5 or modo not in (0, 1):
            continue
        if op in TIRA or op == ICONE:
            out.append((op, p1, p2, poder))
        elif op in CURA:
            out += [(337, -1, z, poder) for z in CURA[op]]
        elif op == PELO_NOME and rec and rec != n:  # o proprio feitico sai e volta: nada muda
            out.append((op, rec, 0, poder))
        elif op in (146, 326) and fundo < 3 and rec and x.tem(rec, a.SPL):
            # 146 com nivel escrito: o clerigo de nivel 1 relanca o Dissipar como se fosse de nivel 20
            out += [(58, p1, 2, z[3]) if op == 146 and p1 > 0 and z[0] == 58 and z[2] & 0xFFFF == 1 else z for z in remocoes(x, rec, fundo + 1, p1 if op == 146 and p1 > 0 else nivel)]
    return out


def forcas(b):
    """as forcas (niveis de poder, sem o 0) dos efeitos que o feitico manda ao alvo"""
    h, *_ = r.forma(b, NIVEL)
    o, = struct.unpack_from("<I", b, 0x6A)
    q, j = struct.unpack_from("<HH", b, h + 0x1E)
    return {b[z + 3] for z in range(o + 48 * j, o + 48 * (j + q), 48) if b[z + 2] == 2} - {0}


def sobra(efs, tira, nivel, sorteio=99):
    """o que fica na ficha depois das remocoes, pela regra do motor"""
    efs = list(efs)
    for op, p1, p2, _ in tira:
        if op == 58:
            modo = p2 & 0xFFFF
            d = {0: None, 1: nivel}.get(modo, p1)

            def sai(e, d=d):
                teto = -1 if d is None else 50 + (e[8] - d) * (10 if e[8] > d else 5)
                return e[7] and (d is None or sorteio > max(0, teto))
            efs = [e for e in efs if not sai(e)]
        elif op in (220, 221):
            efs = [e for e in efs if not (e[6 if op == 220 else 9] == p2 and e[1] <= p1 and e[4] != 9)]
        elif op in (229, 230):
            cabe = [e for e in efs if e[6 if op == 229 else 9] == p2 and 0 < e[1] <= p1]
            if cabe:
                fonte = max(cabe, key=lambda e: e[1])[10]  # max devolve o 1o entre iguais, como o jogo
                efs = [e for e in efs if not (e[6 if op == 229 else 9] == p2 and e[1] <= p1 and e[10] == fonte)]
        elif op == 337:
            efs = [e for e in efs if not (e[0] == p2 and p1 in (-1, e[3]))]
        elif op == PELO_NOME:
            efs = [e for e in efs if e[10] != p1]
        elif op == ICONE:
            efs = [e for e in efs if not (e[0] == 142 and e[3] == p2)]
    return efs


def barra(e, tira, contra):
    """o efeito e da ficha barra aquela remocao? contra = (nome, escola, tipo) do contrafeitico"""
    op, _, p1, p2, *_ = e
    _, escola, tipo = contra
    alvo_op, _, _, pw = tira
    fura = tipo == ATAQUE
    return op == 101 and p2 == alvo_op or op == 102 and p1 == pw or op in GASTA and p2 == pw and not fura or op in (205, 226) and p2 == tipo or op == 223 and p2 == escola or op == 204 and p2 == escola and pw < 10 and not fura


def gastar(efs, tira, contra):
    """a ficha depois de uma protecao segurar o contrafeitico: o que ela perdeu"""
    pw = max((z[3] for z in tira), default=0)
    out = list(efs)
    for op, quanto in ((200, pw), (201, pw), (259, pw), (226, 1), (223, 1)):
        if op in GASTA and contra[2] == ATAQUE:
            continue
        fontes = {e[10] for e in efs if e[0] == op and e[3] == (pw if op in GASTA else contra[2] if op == 226 else contra[1])}
        for f in fontes:
            sobra_ = max(e[2] for e in efs if e[0] == op and e[10] == f) - quanto
            out = [e for e in out if e[10] != f] if sobra_ <= 0 else [(*e[:2], e[2] - quanto, *e[3:]) if e[0] == op and e[10] == f else e for e in out]
    return out


def grupos(censo):
    """[[feiticos]]: quem muda o resultado dos outros vai so; os demais, de NO_GRUPO em NO_GRUPO"""
    ha = {n: z for n, z in censo.items() if z}
    isola = lambda z: any(e[0] in SOZINHO or (e[0], e[3]) == VISAO for e in z)  # noqa: E731
    so = [[n] for n, z in ha.items() if isola(z)]
    resto = [n for n, z in ha.items() if not isola(z)]
    pares = [[d, c] for d in DENTRO for c in CAMADAS if c != d and d in ha and c in ha]
    return so + pares + [resto[i::-(-len(resto) // NO_GRUPO)] for i in range(-(-len(resto) // NO_GRUPO))]


def fases(gente, contra):
    """gente: [(bicho, [feiticos])]"""
    junto = lambda xs, n, ms: [(ms, " ".join(xs[i:i + n])) for i in range(0, len(xs), n)]  # noqa: E731
    out = [(800, "uvLog('comeca')")]
    quem = [f"uvn{z}" for z in NIVEIS] if contra == "niveis" else [QUEM] if contra else []
    out += [(300, " ".join(E(f'ActionOverride(Player1,CreateCreature("{z}",[{700 + 45 * i}.380],0))') for i, z in enumerate(quem)))] if quem else []
    out += junto([E(f'ActionOverride(Player1,CreateCreature("{g}",[{700 + 45 * (i % 20)}.{420 + 45 * (i // 20)}],0))') for i, (g, _) in enumerate(gente)], 12, 250)
    out += [(2500, "uvLog('criados')")] + junto([E(f'ActionOverride("{g}",ApplySpellRES("{s}",Myself))') for g, ss in gente for s in ss], 12, 200)
    out += [(2500, "uvLog('postos')"), (3000, E("SaveGame(1)"))]
    if contra:
        de = {g: (quem[i // VEZES], "SPWI302") if contra == "niveis" else (QUEM, SEM_FORMA_1.get(contra, contra)) for i, (g, _) in enumerate(gente)}
        lanca = junto([E(f'ActionOverride("{g if contra in EM_SI else de[g][0]}",ApplySpellRES("{de[g][1]}",{"Myself" if contra in EM_SI else f'"{g}"'}))') for g, _ in gente], 12, 200)
        # o controle espera o mesmo tempo: sem isto o efeito curto so vencia na prova
        out += [(ms, "uvLog('nada')") for ms, _ in lanca] if contra == "nada" else lanca
        out += [(3000, "uvLog('lancado')"), (3000, E("SaveGame(1)"))]
    return out + [(800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def hora(save):
    return struct.unpack_from("<I", v.gam_de(save).read_bytes(), 8)[0]


def sem_forma_1(b):
    """o feitico so com a ultima forma dele, valendo do nivel 1 em diante"""
    b = bytearray(b)
    h, n, _, jg, ng = struct.unpack_from("<IHIHH", b, 0x64)
    b[h:h + 40] = b[h + 40 * (n - 1):h + 40 * n]
    struct.pack_into("<H", b, h + 0x10, 1)
    struct.pack_into("<H", b, 0x68, 1)
    return bytes(b)


def partes(caso, gente):
    n = -(-len(gente) // POR_JOGO)
    return {f"{caso}-{i}": gente[i * POR_JOGO:(i + 1) * POR_JOGO] for i in range(n)}


def jogar(o, casos):
    """casos: {parte: (gente, contra)}"""
    molde = mm.alvo(mm.gm.Leitor(o.copia), "a")
    arq = {g + ".cre": bicho(molde, g, DELE * (contra == "niveis")) for gente, contra in casos.values() for g, _ in gente}
    arq |= {QUEM + ".cre": bicho(molde, QUEM, NIVEL), **{f"uvn{z}.cre": bicho(molde, f"uvn{z}", z) for z in NIVEIS}}
    arq |= {SEM_FORMA_1[c] + ".spl": sem_forma_1(mm.gm.Leitor(o.copia).ler(c.lower(), "spl")) for _, c in casos.values() if c in SEM_FORMA_1}
    base = o.destino / "base"
    r.shutil.rmtree(base, ignore_errors=True)
    r.shutil.copytree(p.BASE, base)
    gam = v.gam_de(base)
    gam.write_bytes(mm.forte(gam.read_bytes()))
    try:
        for n, b in arq.items():
            (o.copia / "override" / n).write_bytes(b)
        passos = {c: "log:UVREF.postos foto:antes" + (" log:UVREF.lancado foto:depois" if contra else "") + " log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim" for c, (_, contra) in casos.items()}
        for i, (c, z) in enumerate(casos.items()):
            if i:
                time.sleep(0 if os.environ.get("EET_VAGA_DENTRO") else 15)  # solta a vaga: o limite de partidas e das sessoes somadas
            for y in p.rodar(o.copia, o.destino, {c: fases(*z)}, passos, base=base, juntos=1)[c]:
                if y.startswith(("ERRO", "nao")):
                    print(f"{c}: {'QUEDA DO JOGO: ' if 'o jogo morreu' in y else ''}{y}", flush=True)  # queda nao e "sem prova": e defeito a investigar
    finally:
        for n in arq:
            (o.copia / "override" / n).unlink(missing_ok=True)


def saves(pasta):
    out = {hora(s): s for s in Path(pasta).glob("s0/000000001-*")}
    return [(t, pr.por_nome(out[t])) for t in sorted(out)]


def ler_censo(o, gente):
    censo, falta = {}, []
    for c, z in partes("censo", gente).items():
        ss = saves(o.destino / c)
        for g, (s,) in z:
            f = ss[-1][1].get(g) if ss else None
            if f is None:
                falta.append(s)
            else:
                censo[s] = efeitos(f)
    return censo, falta


def dura_ate(e, relogio):
    """o efeito ainda vale no 2o save? O relogio do save conta segundos e a hora de vencer, quadros (15 por segundo); 2 s de folga"""
    return e[4] in (1, 2, 9) or e[5] > (relogio + 2) * 15


def apagados(efs, relogio):
    """{feitico} que um 321 agendado (modo 7, esperando a hora) ja tera apagado no 2o save: a Mao Esmagadora de Bigby se apaga aos 12 s, com o efeito permanente dela junto (28/12)"""
    return {e[11] for e in efs if e[0] == PELO_NOME and e[4] == 7 and e[11] and e[5] <= (relogio + 2) * 15}


def julgar(x, contra, gente, ss, solto=()):
    """[(certo?, bicho, feiticos, texto)] e o quadro {feitico: (efeitos antes, efeitos depois)}. solto: {(feitico, op)} que some sozinho no controle"""
    out, quadro = [], {}
    if len(ss) != 2:
        return [(None, "-", [], f"{len(ss)} saves de 2")], quadro
    (_, antes), (t, depois) = ss
    b = x.k.pega(contra, a.SPL) if contra != "nada" else None
    tira = remocoes(x, contra, nivel=NIVEL if contra in SEM_FORMA_1 else pr.NIVEL_ALVO) if b else []
    eu = (contra, b[0x25], b[0x27]) if b else None
    for g, sp in gente:
        if g not in antes or g not in depois:
            out.append((None, g, sp, "nao estava no save"))
            continue
        # efeito com prazo vencido no 2o save nao prova nada
        ea = efeitos(antes[g])
        some = apagados(ea, t)
        fa = [e for e in ea if dura_ate(e, t) and e[10] not in some]
        fd = efeitos(depois[g])
        chave = lambda e: (e[0], e[2], e[3], e[10])  # noqa: E731
        si = contra in EM_SI  # lancado em si mesmo nao acha protecao pela frente, nem gasta nenhuma (visto em jogo)
        if si and not any(e[10] == SEM_FORMA_1.get(contra, contra) for e in fd):
            continue  # com medo, encantada ou confusa, nao lancou: nao prova nada
        passa = tira if si else [z for z in tira if not any(barra(e, z, eu) for e in fa)]
        fg = gastar(fa, tira, eu) if eu and not si else fa
        for pw in forcas(b) - {z[3] for z in tira} if b and not si else ():
            # o Favor de Ilmater tem forca 9 e 1: a 1 gasta um nivel do Desvio Menor, que nao cobre a 9. Quem ja se gastou com a 9 nao se gasta de novo (os dois vistos em jogo)
            ja = {e[10] for e in fa if e[0] in GASTA and any(e[3] == z[3] for z in tira)}
            fg = [e for e in fg if e[10] in ja] + gastar([e for e in fg if e[10] not in ja], [(0, 0, 0, pw)], eu)
        quer = sobra(fg, passa, NIVEL)
        cf, cd, cq = (collections.Counter(map(chave, z)) for z in (fa, fd, quer))
        for s in sp:
            quadro.setdefault(s, [sum(n for k, n in z.items() if k[3] == s) for z in (cf, cd)])  # vale a linha em que ele esta sozinho; nos pares, a outra protecao cai no lugar dele
        ficou = [k for k in cf if min(cf[k], cd[k]) > cq[k]]
        sumiu = [k for k in cf if cd[k] < cq[k] and (k[3], k[0]) not in solto]
        if any(z[0] == 58 for z in tira) and ficou and all(cd[k] >= cf[k] for k in ficou) and len(ficou) == len([k for k in cf if cq[k] < cf[k]]):
            out.append((True, g, sp, "AZAR: nada saiu (1 em 100)"))
            continue
        diz = "; ".join([f"FICOU {k[3]} op {k[0]}" for k in ficou[:6]] + [f"SUMIU {k[3]} op {k[0]}" for k in sumiu[:None if contra == "nada" else 6]])
        out.append((not diz, g, sp, diz or f"{sum(cf.values())} efeitos, {sum((cf - cq).values())} tirados"))
    return out, quadro


def da_cena(js, feitico, minimo=20):
    """js: o julgamento da partida isolada (--feiticos). True = ali o mesmo feitico seguiu a regra em todas, em criaturas bastantes: a diferenca foi da cena cheia"""
    dele = [ok for ok, _, sp, diz in js if sp == [feitico] and not diz.startswith(("0 efeitos", "AZAR"))]
    return len(dele) >= minimo and all(dele)


def julgar_niveis(ss):
    """[(certo?, texto)]: quantas criaturas de cada nivel perderam a magia, contra a conta do motor"""
    if len(ss) != 2:
        return [(None, f"niveis: {len(ss)} saves de 2")]
    out, tem = [], lambda f: [e for e in efeitos(f) if e[10] == ALVO and e[7]]
    for i, n in enumerate(NIVEIS):
        antes = [g for g in (f"uvl{z:04}" for z in range(i * VEZES, (i + 1) * VEZES)) if g in ss[0][1] and tem(ss[0][1][g]) and g in ss[1][1]]
        saiu = sum(not tem(ss[1][1][g]) for g in antes)
        dele = {e[8] for g in antes for e in tem(ss[0][1][g])}
        d = DELE - n
        chance = max(0, min(99, 99 - max(0, 50 + d * (10 if d > 0 else 5)))) / 100
        folga = 3 * (len(antes) * chance * (1 - chance)) ** 0.5
        ok = None if len(antes) < VEZES * 0.8 or dele != {DELE} else abs(saiu - len(antes) * chance) <= folga + (chance > 0)
        out.append((ok, f"quem dissipa {n}, quem lancou {sorted(dele)}: sairam {saiu} de {len(antes)}; a regra da {100 * chance:.0f}%, folga {folga:.1f}"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--casos", default=",".join(["nada", *CONTRA]))
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--listar", action="store_true")
    ap.add_argument("--feiticos", default="", help="so estes, cada um sozinho em --vezes criaturas, sem o resto da cena por perto (use outro DESTINO)")
    ap.add_argument("--vezes", type=int, default=40)
    ap.add_argument("--livre", type=Path, help="DESTINO de uma partida --feiticos: desempata o que so difere na cena cheia")
    o = ap.parse_args(argv)
    o.copia, o.destino = o.copia.resolve(), o.destino.resolve()
    if not o.copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    x = af.Feiticos(o.copia)
    arquivo = o.destino / "censo.json"
    bons, fora = estados(x)
    if o.listar:
        for n in CONTRA:
            print(n, nome(x, n), remocoes(x, n))
        print(len(bons), "feiticos na prova;", len(fora), "fora:", dict(collections.Counter(fora.values())))
        return 0
    if o.casos == "censo":
        gente = [(f"uvc{i:04}", [n]) for i, n in enumerate(bons)]
        if not o.so_comparar:
            jogar(o, {c: (z, None) for c, z in partes("censo", gente).items()})
        censo, falta = ler_censo(o, gente)
        arquivo.write_text(json.dumps({"censo": censo, "falta": falta, "fora": fora}, ensure_ascii=False, indent=0))
        print(f"{len(censo)} lidos, {sum(map(bool, censo.values()))} deixam efeito, {len(falta)} sem prova: {' '.join(falta)[:600]}")
        return 2 if falta else 0
    gs = [[s] for s in o.feiticos.upper().split(",") for _ in range(o.vezes)] if o.feiticos else grupos(json.loads(arquivo.read_text())["censo"])
    gente = [(f"uvk{i:04}", g) for i, g in enumerate(gs)]
    if o.feiticos:
        (o.destino / "gente.json").write_text(json.dumps(gente))
    livre = [(g, sp) for g, sp in json.loads((o.livre / "gente.json").read_text())] if o.livre else []
    casos = o.casos.split(",")
    if "niveis" in casos:
        if not o.so_comparar:
            jogar(o, {"niveis-0": ([(f"uvl{i:04}", [ALVO]) for i in range(len(NIVEIS) * VEZES)], "niveis")})
        js = julgar_niveis(saves(o.destino / "niveis-0"))
        print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'ERRO'} {z}" for ok, z in js), sep="\n")
        return 2 if any(ok is None for ok, _ in js) else int(not all(ok for ok, _ in js))
    if not o.so_comparar:
        jogar(o, {c: (z, k) for k in casos for c, z in partes(k, gente).items()})
    solto, conta, tabela, azar = set(), collections.Counter(), {}, collections.Counter()
    for k in ["nada"] * ("nada" not in casos) + sorted(casos, key=lambda z: z != "nada"):
        for c, z in partes(k, gente).items():
            js, quadro = julgar(x, k, z, saves(o.destino / c), solto)
            if k == "nada":
                for *_, diz in js:
                    solto |= {(m[1], int(m[2])) for m in map(re.compile(r"SUMIU (\S*) op (\d+)").match, diz.split("; ")) if m}
                if "nada" not in casos:
                    continue
            tabela[k] = {**quadro, **tabela.get(k, {})}
            for ok, g, sp, diz in js:
                if ok is False and k != "nada" and len(sp) == 1 and livre and da_cena([j for c2, z2 in partes(k, livre).items() for j in julgar(x, k, z2, saves(o.livre / c2))[0]], sp[0]):
                    print(f"DA CENA {k} {g} [{sp[0]}] sozinho segue a regra; aqui: {diz}")
                    ok = True
                conta[ok] += 1
                azar[k] += diz.startswith("AZAR")
                if not ok:
                    print(f"{'SEM PROVA' if ok is None else 'ERRO'} {k} {g} [{' '.join(sp)}] {diz}")
    (o.destino / "quadro.json").write_text(json.dumps(tabela, ensure_ascii=False))
    for k, n in azar.items():
        if n:
            print(f"{k}: {n} criatura(s) no azar de 1%, {'dentro' if n <= AZAR else 'ACIMA'} do acaso")
            conta[False] += n > AZAR
    print(f"{conta[True]} como a regra, {conta[False]} diferentes, {conta[None]} sem prova" + (f"; {fora_} sem lancar" if (fora_ := len(casos) * len(gente) - sum(conta.values())) > 0 and casos == ["SPWI630"] else ""))
    return 2 if conta[None] else int(bool(conta[False]))


if __name__ == "__main__":
    sys.exit(main())
