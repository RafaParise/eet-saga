#!/usr/bin/env python3
"""medir_racas_em_jogo.py - P304, numa COPIA: a resistencia a magia do gnomo das profundezas por nivel e o passo do meio-elfo do bosque, medidos em jogo.

Resistencia: criaturas de niveis 1 a 20 (uma e duas classes) recebem a SR_SVIRF; dois saves, uns 30 s e uns 75 s depois, dizem quanto a ficha soma. Regra: 20, mais 5 por nivel acima do 3o, ate 50;
o segundo save prova que a repeticao a cada 6 s nao acumula. Passo: cinco humanos iguais na rua livre de Candlekeep, dois com a UVS_MBOS e um com o passo do barbaro; dois saves com todos em marcha dizem quanto cada um andou no mesmo tempo (parar por roteiro nao serve: longe da camera a ordem chega tarde).
Os arquivos do racas_sem_dominada.tph entram so durante a prova (trancada).
Uso: python3 medir_racas_em_jogo.py COPIA DESTINO [--so-comparar]    (~3 min)    Saida 0 = como a regra; 1 = diferente; 2 = falta prova
"""
import struct
import sys
import tempfile
from pathlib import Path

import provar_racas_consertadas as pr
import provar_resistencias as q

p, v, mm, E, r = q.p, q.v, q.mm, q.E, q.r
#         nome: (classe, niveis)
GNOMOS = {"uvg01": (2, (1, 0, 0)), "uvg03": (2, (3, 0, 0)), "uvg04": (2, (4, 0, 0)), "uvg06": (2, (6, 0, 0)), "uvg08": (2, (8, 0, 0)), "uvg09": (2, (9, 0, 0)), "uvg20": (2, (20, 0, 0)),
          "uvg0308": (7, (3, 8, 0)), "uvg0707": (7, (7, 7, 0)), "uvg0225": (10, (2, 2, 5))}
ANDAM = {"uvanda0": None, "uvanda1": "UVS_MBOS", "uvanda2": None, "uvanda3": "UVS_MBOS", "uvanda4": "SPCL151"}  # o ultimo, com os +2 do barbaro, e a regua: a medida tem de enxerga-lo
RUA, LONGE, ANDA_MS = (1392, 828), 700, 4500  # a mesma rua livre do medir_regras_classe.py
HUMANO = 0x6100


def regra(niveis):
    return 20 + 5 * min(6, max(0, max(niveis) - 3))


def montar(molde):
    corpo = dict(enumerate(struct.pack("<I", HUMANO), 0x28))
    arq = {n: q.bicho(molde, n, ficha={0x273: c, 0x234: a, 0x235: b, 0x236: d}) for n, (c, (a, b, d)) in GNOMOS.items()}
    return {n + ".cre": z for n, z in (arq | {n: q.bicho(molde, n, ficha={0x271: 1, 0x272: 1, 0x273: 2, **corpo}) for n in ANDAM}).items()}


def fases():
    x, y = RUA
    em = lambda n, a: E(f'ActionOverride("{n}",{a})')  # noqa: E731
    salva = (3000, E("SaveGame(1)"))
    out = [(800, "uvLog('comeca')")]
    out += [(250, " ".join(E(f'ActionOverride(Player1,CreateCreature("{n}",[{900 + 40 * i}.520],0))') for i, n in enumerate(GNOMOS)))]
    out += [(250, " ".join(E(f'ActionOverride(Player1,CreateCreature("{n}",[{x}.{y + 40 * i}],0))') for i, n in enumerate(ANDAM)))]
    out += [(2500, " ".join(em(n, 'ApplySpellRES("SR_SVIRF",Myself)') for n in GNOMOS) + " " + " ".join(em(n, f'ApplySpellRES("{z}",Myself)') for n, z in ANDAM.items() if z)),
            (14000, "uvLog('14 s')"), salva, (1500, "uvLog('salvo 1.')")]
    out += [(3000, " ".join(em(n, f"JumpToPoint([{x}.{y + 40 * i}])") for i, n in enumerate(ANDAM)) + " " + E(f"MoveViewPoint([{x + LONGE // 2}.{y + 80}],INSTANT)")),
            (1000, " ".join(em(n, f"MoveToPoint([{x + LONGE}.{y + 40 * i}])") for i, n in enumerate(ANDAM))), (ANDA_MS, E("SaveGame(1)")), (100, "uvLog('salvo 2.')"),  # o prazo conta DEPOIS da acao
            (1500, E("SaveGame(1)")), (1500, "uvLog('salvo 3.')"),
            (50000, "uvLog('75 s')"), salva, (1500, "uvLog('salvo 4.')"), (400, "uvLog('fim')")]
    return out


def lugares(save):
    """{nome: (x, y)} de cada criatura das areas do save"""
    out = {}
    for nome, ar in r.pi.area(next(z for z in Path(save).iterdir() if z.name.lower() == "baldur.sav").read_bytes()).items():
        if nome.endswith(".ARE"):
            o, n = struct.unpack_from("<IH", ar, 0x54)
            for z in range(o, o + 272 * n, 272):
                c, t = struct.unpack_from("<II", ar, z + 0x88)
                out[v.c.txt(ar[c + 0x280:c + 0x2A0]).lower()] = struct.unpack_from("<HH", ar, z + 0x20)
    return out


def resistencia(cre):
    """(fixa, por nivel) somadas dos efeitos 166 que estao na ficha"""
    o, n = struct.unpack_from("<II", cre, 0x2C4)
    fixa = passa = 0
    for z in range(o, o + 264 * n, 264):
        if struct.unpack_from("<I", cre, z + 8)[0] == 166:
            valor, = struct.unpack_from("<i", cre, z + 0x14)
            if v.c.txt(cre[z + 0x8C:z + 0x94]).upper().startswith("UVSVR"):
                passa += valor
            else:
                fixa += valor
    return fixa, passa


def julgar(cedo, tarde, antes, depois):
    """[(certo? ou None, texto)]. cedo e tarde: {nome: (fixa, por nivel)}; antes e depois: {nome: (x, y)}"""
    out = []
    for n, (_, niveis) in GNOMOS.items():
        quer = regra(niveis)
        if n not in cedo or n not in tarde:
            out.append((None, f"gnomo {niveis}: nao esta nos dois saves"))
            continue
        a, b = sum(cedo[n]), sum(tarde[n])
        out.append((a == b == quer, f"gnomo de niveis {'/'.join(str(x) for x in niveis if x)}: {a}% no segundo save e {b}% no ultimo; a regra da {quer}%"))
    andou = {n: abs(depois[n][0] - antes[n][0]) for n in ANDAM if n in antes and n in depois}
    sem, com, barbaro = ([andou.get(n, 0) for n, z in ANDAM.items() if z == q_] for q_ in (None, "UVS_MBOS", "SPCL151"))
    texto = f"sem {sem}, com +1 {com}, com os +2 do barbaro {barbaro}"
    if min(sem + com + barbaro) < 150 or any(z[0] > RUA[0] + LONGE - 20 or z[0] < RUA[0] + 5 for q_ in (antes, depois) for z in (q_[n] for n in andou)):
        out.append((None, f"passo: caminhada curta demais ou ja no fim da rua ({texto})"))
    elif barbaro[0] <= max(sem) or max(sem) - min(sem) > 24:
        out.append((None, f"passo: a medida nao enxerga nem o barbaro, ou os iguais andaram diferente ({texto})"))
    else:
        razao = sum(com) / sum(sem)
        out.append((min(com) > max(sem) and 1.1 <= razao <= 1.25, f"passo: {texto}: {razao:.2f} vez(es)"))
    return out


def main():
    copia, destino = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
    if "--so-comparar" not in sys.argv:
        with tempfile.TemporaryDirectory(prefix="racas-", dir=Path.home() / ".cache") as t:
            arq = {copia / n: b for n, b in pr.instalar(copia, t + "/j")[0].items()}
        arq |= {copia / "override" / n: b for n, b in montar(mm.alvo(mm.gm.Leitor(copia), "a")).items()}
        base = destino / "base"
        r.shutil.rmtree(base, ignore_errors=True)
        r.shutil.copytree(p.BASE, base)
        gam = v.gam_de(base)
        gam.write_bytes(mm.forte(gam.read_bytes()))
        jogo = "log:UVREF.14.s foto:gnomos log:UVREF.salvo.3[.] log:UVREF.salvo.4[.] log:UVREF.salvo.4[.] saves:s0,0 log:UVREF.fim"
        for z in p.rodar(copia, destino, {"racas": fases()}, {"racas": jogo}, postos=arq, base=base, juntos=1)["racas"]:
            if z.startswith(("ERRO", "nao")):
                print(z)
    saves = {struct.unpack_from("<I", v.gam_de(s).read_bytes(), 8)[0]: s for s in (destino / "racas").glob("s0/000000001-*")}
    ss = [saves[t] for t in sorted(saves)]
    if len(ss) != 4:
        print(f"SEM PROVA: {len(ss)} saves de 4")
        return 2
    mr = [{n: resistencia(f) for n, f in q.por_nome(s).items() if n in GNOMOS} for s in (ss[1], ss[3])]
    contas = julgar(*mr, lugares(ss[1]), lugares(ss[2]))
    print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'ERRO':9} {t}" for ok, t in contas), sep="\n")
    return 2 if any(ok is None for ok, _ in contas) else int(not all(ok for ok, _ in contas))


if __name__ == "__main__":
    sys.exit(main())
