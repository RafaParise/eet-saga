#!/usr/bin/env python3
"""provar_resistencias.py - P163, numa COPIA: dano e estado contra resistencia natural, de item e de magia, sozinhas e somadas, vistos EM JOGO (pc-linux, 25/12/2026).

  dano     12 tipos de dano x 8 combinacoes de (Natural, Item, Magia): 100 de dano em quem tem 150 de 400 de vida; a perda e lida no save
  estado   cada estado (dormir, medo, paralisia...) x (nada, Natural, Item, Magia, as tres): o efeito ficou na ficha ou nao
  rm       resistencia a magia: 100 magias de 1 de dano em cada combinacao; conta quantas passaram
O item e a magia sao do jogo, escolhidos pelo programa entre os que dao aquela resistencia (--listar mostra quais). A combinacao "nada" e o CONTROLE: tem de levar tudo.
A regra: soma tudo, de 100 para cima nao entra dano, e o que passa de 100 em elemento ou magia CURA, ate 27% (o motor do jogo e assim); o que FIXA o valor (parametro 2 = 1) apaga o que veio antes dele, na ordem natural, item, magia.
Uso: python3 provar_resistencias.py COPIA DESTINO [--casos dano,estado,rm] [--listar] [--so-comparar]      ~1 min por caso
Saida 0 = tudo como a regra; 1 = algo diferente; 2 = falta prova.
"""
import argparse
import struct
import sys
from pathlib import Path

import provar_risco as r

a, af, p, v, mm, E = r.a, r.af, r.p, r.v, r.mm, r.E
VIDA, CHEIA, GOLPE, VEZES, NAT = 150, 400, 100, 100, 20
#      nome: (opcode da resistencia, tipo do dano no opcode 12, lugar na ficha ou None)
DANO = {"fogo": (30, 0x8, 0x59), "frio": (28, 0x2, 0x5A), "eletricidade": (29, 0x4, 0x5B), "acido": (27, 0x1, 0x5C), "fogo magico": (84, 0x200, 0x5E), "frio magico": (85, 0x400, 0x5F),
        "corte": (86, 0x100, 0x60), "esmagamento": (87, 0x0, 0x61), "perfuracao": (88, 0x10, 0x62), "projetil": (89, 0x80, 0x63), "dano magico": (31, 0x40, None), "veneno": (173, 0x20, None)}
#        nome: (opcode, parametro 1, parametro 2, modo)
ESTADO = {"encanto": (5, 0, 3, 0), "medo": (24, 0, 0, 0), "veneno": (25, 1, 2, 0), "silencio": (38, 0, 0, 0), "sono": (39, 0, 0, 0), "lentidao": (40, 0, 0, 0), "atordoar": (45, 0, 0, 0),
          "cegueira": (74, 0, 0, 0), "mente fraca": (76, 0, 0, 0), "doenca": (78, 1, 2, 0), "paralisia (109)": (109, 0, 2, 0), "confusao": (128, 0, 0, 0), "prender (175)": (175, 0, 2, 0),
          "prender (185)": (185, 0, 2, 0), "enredar": (154, 0, 0, 0), "teia": (157, 0, 0, 0), "gordura": (158, 0, 0, 0), "drenar nivel": (216, 1, 0, 9), "petrificar": (134, 0, 0, 1), "morte": (13, 0, 4, 1)}
COMBOS = ("", "N", "I", "M", "NI", "NM", "IM", "NIM")
LUGAR = {0x7: 0, 0x2: 1, 0x6: 3, 0xA: 4, 0x1: 6, 0x3: 7, 0x4: 8, 0x20: 17}  # tipo do item: lugar no corpo
NIVEL_ALVO = 1  # ApplySpellRES usa a forma de nivel 1, seja quem for que lance
REPETE = 5  # bichos por combinacao na resistencia a magia: com 1 so (100 magias) um desvio de 10 pontos passava por acaso
DURA = 60  # segundos: protecao de uma rodada vencia no meio da prova e parecia defeito do jogo (25/12)
CURA = {27, 28, 29, 30, 31, 84, 85}  # elemento e magia: o que passa de 100% vira cura; corte, esmagamento, perfuracao, projetil e veneno param em 0 (medido em 25/12)
TETO = 127  # o motor guarda a resistencia num byte: 100 + 40 e 100 + 50 curam os mesmos 27
SOMEM = 0x800 | 0x40 | 0x80  # morto, congelado, petrificado


def arquivos(x, tipo, ext):
    return sorted({n for n, t in x.k.r if t == tipo} | {n[:-4] for n in x.k.ov if n.endswith("." + ext)})


def dos_itens(x):
    """[(item, lugar, [(op, p1, p2)])] vestiveis, os de menos efeitos primeiro"""
    out = []
    for n in arquivos(x, a.ITM, "ITM"):
        try:
            b = x.k.pega(n, a.ITM)
        except (KeyError, StopIteration, OSError, TypeError):
            continue
        if not b or b[:4] != b"ITM " or struct.unpack_from("<H", b, 0x1C)[0] not in LUGAR:
            continue
        o, = struct.unpack_from("<I", b, 0x6A)
        j, q = struct.unpack_from("<HH", b, 0x6E)
        es = [(struct.unpack_from("<H", b, z)[0], *struct.unpack_from("<iI", b, z + 4), b[z + 0xC]) for z in range(o + 48 * j, o + 48 * (j + q), 48)]
        if not any(e[0] in (318, 324, 326, 177, 183, 283) for e in es):  # efeito com condicao: a conta nao e so somar
            out.append((n, LUGAR[struct.unpack_from("<H", b, 0x1C)[0]], [e[:3] for e in es if e[3] == 2]))
    return sorted(out, key=lambda z: (len(z[2]), z[0]))


def das_magias(x):
    out = []
    for n in sorted(x.do_jogador()):
        if x.tem(n, a.SPL):
            es = list(r.efeitos(x.k.pega(n, a.SPL), NIVEL_ALVO))
            curta = any(e[0] in {101, 166, 173, *CURA, 86, 87, 88, 89} and e[3] in (0, 10) and e[4] < DURA for e in es)
            if not curta and not any(e[0] in (318, 324, 326, 177, 146, 148, 236, 135) for e in es):
                out.append((n, [e[:3] for e in es]))
    return sorted(out, key=lambda z: (len(z[1]), z[0]))


def melhor(lista, op, serve):
    """o 1o da lista que da o opcode uma vez so, com o parametro que serve; prefere o que SOMA (parametro 2 = 0)"""
    bons = [z for z in lista if [serve(e) for e in z[-1] if e[0] == op] == [True]]
    return next((z for z in bons if any(e[0] == op and e[2] == 0 for e in z[-1])), bons[0] if bons and op != 101 else None) if op != 101 else next(iter(bons), None)


def escolher(x):
    """{(caso, nome): (item ou None, magia ou None)}"""
    itens, magias, out = dos_itens(x), das_magias(x), {}
    da = lambda op: lambda e: 9 < e[1] < 80  # noqa: E731  para a soma das tres caber perto de 100
    for nome, (op, *_) in DANO.items():
        out["dano", nome] = melhor(itens, op, da(op)), melhor(magias, op, da(op))
    out["rm", "rm"] = melhor(itens, 166, da(166)), melhor(magias, 166, da(166))
    for nome, (op, *_) in ESTADO.items():
        # magia que tambem CAUSA o estado nao serve de protecao
        out["estado", nome] = tuple(next((z for z in lista if any(e[0] == 101 and e[2] == op for e in z[-1]) and not any(e[0] == op for e in z[-1])), None) for lista in (itens, magias))
    return out


def regra(op, natural, *fontes):
    """a resistencia final: soma, e o parametro 2 = 1 troca o valor"""
    tot = natural
    for es in fontes:
        for e in es:
            if e[0] == op:
                tot = e[1] if e[2] == 1 else tot * e[1] // 100 if e[2] == 2 else tot + e[1]
    return tot


def magia(efs):
    """uma .spl de prova: [(op, p1, p2, modo, prazo, resiste?[, recurso])] em quem a lanca ou no alvo, sem gesto nem jogada de salvamento"""
    b = bytearray(0x72 + 40)
    b[:8] = b"SPL V1  "
    struct.pack_into("<ii", b, 8, -1, -1)
    struct.pack_into("<H", b, 0x1C, 4)
    struct.pack_into("<I", b, 0x34, 9)  # nivel 9: a Egide e os globos barram as de nivel baixo inteiras, e isso nao e resistencia
    struct.pack_into("<IIiI", b, 0x50, 0xFFFFFFFF, 0, -1, 0)
    struct.pack_into("<IHIHH", b, 0x64, 0x72, 1, 0x72 + 40, 0, 0)
    struct.pack_into("<BxB", b, 0x72, 1, 4)
    struct.pack_into("<BBHHH", b, 0x72 + 0xC, 1, 0, 30, 1, 0)
    struct.pack_into("<HH", b, 0x72 + 0x1E, len(efs), 0)
    struct.pack_into("<H", b, 0x72 + 0x26, 1)
    for op, p1, p2, modo, prazo, resiste, *rec in efs:
        b += struct.pack("<HBBiIBBIBB8sIIIII", op, 2, 9, p1, p2, modo, resiste, prazo, 100, 0, rec[0].encode() if rec else b"", 0, 0, 0, 0, 0)
    return bytes(b)


def bicho(molde, nome, ficha=None, efs=(), item=None):
    """o ogro neutro de 150 de 400 de vida, com {lugar: valor}, efeitos permanentes e um item vestido"""
    b = bytearray(molde)
    b[0x59:0x64] = bytes(11)
    struct.pack_into("<HH", b, 0x24, VIDA, CHEIA)
    b[0x23F], b[0x240] = 20, 0  # moral cheia e sem quebra: ferido, o ogro fugia ou entrava em furia e batia no do lado (28/12: 6 linhas erradas, em alvos diferentes a cada vez)
    b[0x270] = 128
    b[0x280:0x2A0] = nome.encode().ljust(32, b"\0")
    for lugar, z in (ficha or {}).items():
        b[lugar] = z
    b[0x33] = 1
    onde = len(b)
    for op, p1, p2 in efs:
        e = bytearray(264)
        struct.pack_into("<IIIiIIIHH", e, 8, op, 1, 0, p1, p2, 9, 0, 100, 0)
        b += e
    struct.pack_into("<II", b, 0x2C4, onde, len(efs))
    slots, = struct.unpack_from("<I", b, 0x2B8)
    b[slots:slots + 76] = b"\xff" * 76
    onde = len(b)
    if item:
        b += item[0].encode().ljust(8, b"\0") + struct.pack("<HHHHI", 0, 0, 0, 0, 1)
        struct.pack_into("<H", b, slots + 2 * item[1], 0)
    struct.pack_into("<II", b, 0x2BC, onde, int(bool(item)))
    return bytes(b)


def montar(x, caso, molde):
    """({arquivo: bytes}, [(nome do bicho, rotulo, combinacao, magia de protecao, magia de prova, o que se espera)])"""
    esc, arq, gente = escolher(x), {}, []

    def poe(rotulo, combo, item, prot, prova, espera, **natural):
        nome = f"uv{caso[0]}{len(gente):03}"
        arq[nome + ".cre"] = bicho(molde, nome, item=item if "I" in combo else None, **natural)
        gente.append((nome, rotulo, combo or "nada", prot[0] if prot and "M" in combo else None, prova, espera))
    if caso == "dano":
        for i, (nome, (op, tipo, lugar)) in enumerate(DANO.items()):
            item, prot = esc[caso, nome]
            arq[f"uvrdan{i:02}.spl"] = magia([(12, GOLPE, tipo << 16, 1, 0, 0)])
            for c in COMBOS:
                if "I" in c and not item or "M" in c and not prot:
                    continue
                nat = {} if "N" not in c else {"ficha": {lugar: NAT}} if lugar else {"efs": [(op, NAT, 0)]}
                tot = regra(op, NAT * ("N" in c), item[2] if "I" in c else [], prot[1] if "M" in c else [])
                poe(nome, c, item, prot, f"uvrdan{i:02}", tot, **nat)
            if item:  # soma acima de 100
                poe(nome, "natural 100 + I", item, prot, f"uvrdan{i:02}", regra(op, 100, item[2]), **({"ficha": {lugar: 100}} if lugar else {"efs": [(op, 100, 0)]}))
    elif caso == "estado":
        for i, (nome, (op, p1, p2, modo)) in enumerate(ESTADO.items()):
            item, prot = esc[caso, nome]
            arq[f"uvrest{i:02}.spl"] = magia([(op, p1, p2, modo, 300, 0)])
            for c in ("", "N", "I", "M", "NIM"):
                if c in ("I", "M") and not {"I": item, "M": prot}[c]:
                    continue
                poe(nome, c, item, prot, f"uvrest{i:02}", not c, **({"efs": [(101, 0, op)]} if "N" in c else {}))
    else:
        item, prot = esc["rm", "rm"]
        arq["uvrrm.spl"] = magia([(12, 1, 0x40 << 16, 1, 0, 1)])
        for c in COMBOS * REPETE:
            poe("resistencia a magia", c, item, prot, "uvrrm", regra(166, NAT * ("N" in c), item[2] if "I" in c else [], prot[1] if "M" in c else []), **({"ficha": {0x5D: NAT}} if "N" in c else {}))
        poe("resistencia a magia 100", "N", item, prot, "uvrrm", 100, ficha={0x5D: 100})
    return arq, gente


def fases(caso, gente):
    junto = lambda xs, n, ms: [(ms, " ".join(xs[i:i + n])) for i in range(0, len(xs), n)]  # noqa: E731
    salva = (3000, E("SaveGame(1)"))
    out = [(800, "uvLog('comeca')")]
    out += junto([E(f'ActionOverride(Player1,CreateCreature("{g[0]}",[{900 + 40 * (i % 14)}.{520 + 40 * (i // 14)}],0))') for i, g in enumerate(gente)], 12, 250)
    out += [(2500, "uvLog('criados')")] + junto([E(f'ActionOverride("{g[0]}",ApplySpellRES("{g[3]}",Myself))') for g in gente if g[3]], 12, 250) + [(2500, "uvLog('protegidos')"), salva]
    quem, vezes = ("Player1", VEZES) if caso == "rm" else (None, 1)
    prova = [E(f'ActionOverride({quem or chr(34) + g[0] + chr(34)},ApplySpellRES("{g[4]}",{chr(34) + g[0] + chr(34) if quem else "Myself"}))') for _ in range(vezes) for g in gente]
    return out + junto(prova, 40 if caso == "rm" else 12, 150) + [(3500, "uvLog('lancado')"), salva, (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def por_nome(save):
    return {v.c.txt(f[0x280:0x2A0]).lower(): f for _, f in r.vivos(save)}


def dos_saves(pasta):
    out = {struct.unpack_from("<I", v.gam_de(s).read_bytes(), 8)[0]: s for s in Path(pasta).glob("s0/000000001-*")}
    return [por_nome(out[t]) for t in sorted(out)]


def tem(f, op):
    """o efeito de prova esta na ficha?"""
    o, n = struct.unpack_from("<II", f, 0x2C4)
    return any(struct.unpack_from("<I", f, z + 8)[0] == op and f[z + 0x8C:z + 0x94].upper().startswith(b"UVREST") for z in range(o, o + 264 * n, 264))


def protecao(f, magia):
    o, n = struct.unpack_from("<II", f, 0x2C4)
    return any(v.c.txt(f[z + 0x8C:z + 0x94]).upper() == magia for z in range(o, o + 264 * n, 264))


def julgar(caso, g, antes, depois):
    """(certo?, texto) de um bicho; None = sem prova"""
    nome, rotulo, combo, prot, _, espera = g
    diz = f"{rotulo} [{combo}]"
    if nome not in antes:
        return None, f"{diz}: nao estava no save"
    if prot and caso != "estado" and not any(protecao(z[nome], prot) for z in (antes, depois) if nome in z):
        return None, f"{diz}: a protecao {prot} nao entrou"
    if prot and caso == "dano" and nome in depois and not protecao(depois[nome], prot):
        return None, f"{diz}: a protecao {prot} venceu no meio da prova"
    f, d = antes[nome], depois.get(nome)
    vida = lambda z: struct.unpack_from("<h", z, 0x24)[0]  # noqa: E731
    if caso == "estado":
        op = ESTADO[rotulo][0]
        pegou = d is None or tem(d, op) or bool(struct.unpack_from("<I", d, 0x20)[0] & SOMEM)
        return pegou == espera, f"{diz}: {'pegou' if pegou else 'nao pegou'}"
    if d is None:
        return False, f"{diz}: morreu ou sumiu"
    perda = vida(f) - vida(d)
    if caso == "rm":
        quer = VEZES * (100 - min(100, espera)) // 100
        return abs(perda - quer) <= (0 if quer in (0, VEZES) else 15), f"{diz}: passaram {perda} de {VEZES}; a regra ({espera}%) da {quer}"
    espera = min(TETO if DANO[rotulo][0] in CURA else 100, espera)
    quer = GOLPE - GOLPE * espera // 100
    return perda == quer, f"{diz}: perdeu {perda}; a regra ({espera}%) da {quer}"


def totais(gente, antes, depois):
    """[(certo?, texto)] da resistencia a magia somando os bichos iguais: a diferenca para a regra tem de caber em 3 desvios"""
    conta = {}
    for nome, _, combo, _, _, espera in gente:
        if nome in antes and nome in depois:
            z = conta.setdefault((combo, espera), [0, 0])
            z[0] += struct.unpack_from("<h", antes[nome], 0x24)[0] - struct.unpack_from("<h", depois[nome], 0x24)[0]
            z[1] += VEZES
    out = []
    for (combo, espera), (passou, de) in conta.items():
        passa = 1 - min(100, espera) / 100
        desvio = (de * passa * (1 - passa)) ** 0.5
        out.append((abs(passou - de * passa) <= 3 * desvio, f"TOTAL [{combo}]: passaram {passou} de {de} ({100 * passou / de:.1f}%); a regra da {100 * passa:.0f}%, com folga de {300 * desvio / de:.1f}"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--casos", default="dano,estado,rm")
    ap.add_argument("--listar", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    o.copia = o.copia.resolve()
    if not o.copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    x = af.Feiticos(o.copia)
    if o.listar:
        for (caso, nome), (i, m) in escolher(x).items():
            print(f"{caso:7} {nome:16} item {i[0] if i else 'NENHUM':10} magia {m[0] + ' ' + x.texto(struct.unpack_from('<i', x.k.pega(m[0], a.SPL), 8)[0]) if m else 'NENHUMA'}")
        return 0
    molde = mm.alvo(mm.gm.Leitor(o.copia), "a")
    quais = o.casos.split(",")
    feitos = {c: montar(x, c, molde) for c in quais}
    if not o.so_comparar:
        arq = {n: b for z, _ in feitos.values() for n, b in z.items()}
        base = o.destino / "base"
        r.shutil.rmtree(base, ignore_errors=True)
        r.shutil.copytree(p.BASE, base)
        gam = v.gam_de(base)
        gam.write_bytes(mm.forte(gam.read_bytes()))
        try:
            for n, b in arq.items():
                (o.copia / "override" / n).write_bytes(b)
            for c, z in p.rodar(o.copia, o.destino, {c: fases(c, feitos[c][1]) for c in quais}, {c: "log:UVREF.protegidos foto:antes log:UVREF.lancado foto:depois log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim" for c in quais}, base=base, juntos=1).items():
                print(*(f"{c}: {y}" for y in z if y.startswith(("ERRO", "nao"))), sep="\n", end="")
        finally:
            for n in arq:
                (o.copia / "override" / n).unlink(missing_ok=True)
    ruim = falta = certo = 0
    for c in quais:
        ss = dos_saves(o.destino / c)
        if len(ss) != 2:
            print(f"SEM PROVA {c}: {len(ss)} saves de 2")
            falta += 1
            continue
        for g in feitos[c][1]:
            ok, texto = julgar(c, g, *ss)
            print(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'ERRO':9} {c} {texto}")
            falta += ok is None
            ruim += ok is False
            certo += ok is True
        for ok, texto in totais(feitos[c][1], *ss) if c == "rm" else ():
            print(f"{'ok' if ok else 'ERRO':9} {c} {texto}")
            ruim += not ok
            certo += ok
    print(f"{certo} certas, {ruim} diferentes da regra, {falta} sem prova")
    return 2 if falta else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
