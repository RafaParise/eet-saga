#!/usr/bin/env python3
"""provar_dificuldade.py - P181, numa COPIA com o componente 1250: em Legado de Bhaal cada feitico com teto pega as MESMAS criaturas da dificuldade normal (univo-core, 25/12/2026).

Cada feitico adaptado cai em criaturas nos dois lados de cada limite dele (nivel ou vida), com salvamento que sempre falha, em duas partidas iguais: normal e Legado de Bhaal.
  com marca   como o 1250 deixa a ficha: o resultado tem de ser igual nas duas partidas
  sem marca   como era antes: em Legado de Bhaal TEM de sair diferente, senao a prova nao mede nada
O Dissipar vai a parte, com VEZES criaturas por diferenca de nivel: a parcela que perde a magia tem de ser a mesma. Os .eff com teto (die, stun...) sao medidos so no normal: o motor honra o teto deles?
  --salva     o salvamento sempre PASSA: mostra a faixa de quem so muda pelo salvamento (Ordem, Caos, Jato de Cores, Controlar Mortos-vivos)
  --de-verdade  em vez disso, feiticos LANCADOS (ReallyForceSpellRES) por quem tem nivel 20, longe uns dos outros, e a experiencia do protagonista por uma morte pela sombra
Feitico com cor ou parte sorteada (Jato Prismatico) so compara os efeitos com teto; se o sorteio matou, nao conta.
Uso: python3 provar_dificuldade.py COPIA DESTINO [--casos normal,bhaal] [--so-comparar] [--so SPWI116,SPWI220] [--salva | --de-verdade]
Saida 0 = iguais; 1 = algo diferente; 2 = falta prova.
"""
import argparse
import contextlib
import json
import os
import re
import struct
import sys
import time
from pathlib import Path

import guarda_data as md
import provar_contrafeiticos as c

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
import gerar_dificuldade as g  # noqa: E402

pr, r, p, v, mm, E = c.pr, c.r, c.p, c.v, c.mm, c.E
QUEM, NIVEL = "uvquem", 20
COSMETICO = {50, 51, 52, 61, 7, 8, 9, 139, 141, 142, 174, 215, 240, 267, 296, 315, 321, 324, 326, 318, 206, 328, 146}
VEZES, POR_JOGO, NEUTRA, SOZINHA = 24, 150, 500, 1 << 22
DISSIPA = ((8, "SPWI302"), (18, "SPWI302"), (22, "SPWI302"), (8, "SPPR303"))  # nivel de quem tem a magia, quem dissipa (nivel 20)


def limites(a):
    """(niveis, vidas) a provar: cada limite, o vizinho dele, e um de cada faixa da marca"""
    ns, vs = {1, 13}, set()
    for _, es in a.habs:
        for e in es:
            if e.op not in g.DADOS and not (e.minimo and e.maximo and e.minimo > e.maximo):
                ns |= {z for x in (e.maximo, e.maximo + 1) if e.maximo > 0 for z in (x,)} | {z for z in (e.minimo - 1, e.minimo) if e.minimo > 0}
            if e.op in (209, 210, 217):
                vs |= {209: {59, 60}, 210: {29, 30, 59, 60, 89, 90}, 217: {19, 20}}[e.op]
    return sorted(n for n in ns if 0 < n < 30), sorted(vs)


def ficha(molde, nome, nivel, vida=NEUTRA, marca=None, geral=None, passa=False, bondade=None, lado=None, xp=None):
    b = bytearray(pr.bicho(molde, nome))
    struct.pack_into("<HH", b, 0x24, vida, vida)
    b[0x234:0x237] = bytes([nivel, 1, 1])
    b[0x54:0x59] = b"\x32" * 5  # 50 falha sempre, tambem com os 5 a menos da dificuldade
    if bondade:
        b[0x27B] = bondade
    if lado:
        b[0x270] = lado
    if xp:
        struct.pack_into("<I", b, 0x14, xp)
    if geral:
        b[0x271] = geral
    b = bytearray(g.marcar(bytes(b), marca) if marca else b)
    if passa:  # 60 de bonus em todo salvamento (325): passa sempre. Numero negativo na ficha o motor le como 236 (visto em jogo)
        b = bytearray(g.marcar(bytes(b), 0, 325))
        o, q = struct.unpack_from("<II", b, 0x2C4)
        struct.pack_into("<i", b, o + 264 * (q - 1) + 0x14, 60)
    return bytes(b)


def plano(k, d, so=None, completo=True):
    """[(nome, feitico, nivel, vida, marcada, grupo)]"""
    out = []
    for n, t, a, _ in g.candidatos(k):
        z = d.get(f"{n}.{t}")
        if t != "spl" or not z or z["decisao"] == "fora" or re.fullmatch(r"UVD\d+[ABC]?", n) or so and n not in so:
            continue
        ns, vs = limites(a)
        if g.precisa(a, n) == {"dissipar"}:
            continue
        for marcada in (True, False):
            for nivel, vida in [(x, NEUTRA) for x in ns if not vs] + [(x, y) for y in vs for x in ((3, 15) if marcada else (3,))]:
                out.append((n, nivel, vida, marcada))
    if not so and completo:
        out += [(f, n, NEUTRA, m) for n, f in DISSIPA for m in (True, False) for _ in range(VEZES)]
        out += [(f"UVX{e}", n, NEUTRA, False) for e in "DS" for n in (3, 6, 14, 15)]
    return [(f"uvd{i:04}", *z) for i, z in enumerate(out)]


def fases(gente):
    junto = lambda xs, n, ms: [(ms, " ".join(xs[i:i + n])) for i in range(0, len(xs), n)]  # noqa: E731
    out = [(800, "uvLog('comeca')"), (300, E(f'ActionOverride(Player1,CreateCreature("{QUEM}",[700.380],0))'))]
    out += junto([E(f'ActionOverride(Player1,CreateCreature("{n}",[{700 + 45 * (i % 20)}.{420 + 45 * (i // 20)}],0))') for i, (n, *_) in enumerate(gente)], 12, 250)
    dis = {f for _, f in DISSIPA}
    out += [(2500, "uvLog('criados')")] + junto([E(f'ActionOverride("{n}",ApplySpellRES("{c.ALVO}",Myself))') for n, f, *_ in gente if f in dis], 12, 200)
    out += [(2000, "uvLog('postos')"), (2500, E("SaveGame(1)"))]
    out += junto([E(f'ActionOverride("{QUEM}",ApplySpellRES("{f}","{n}"))') for n, f, *_ in gente], 6, 250)
    return out + [(2500, "uvLog('lancado')"), (3000, E("SaveGame(1)")), (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def dificuldade(gam, liga):
    b = bytearray(gam)
    for m in re.finditer(rb"BD_NIGHTMARE_MODE\0", bytes(b)):
        struct.pack_into("<i", b, m.start() + 0x28, int(liga))
    return bytes(b)


def feiticos_de_eff(k):
    """um feitico que so aplica die.eff (nivel 6 a 14) e outro stun.eff: o motor honra o teto escrito no .eff?"""
    out = {}
    for letra, eff in (("D", "DIE"), ("S", "STUN")):
        a = g.Arquivo.__new__(g.Arquivo)
        h = bytearray(40)
        h[0], h[2], h[0xC] = 1, 2, 1
        struct.pack_into("<HH", h, 0xE, 100, 1)
        struct.pack_into("<H", h, 0x26, 1)
        a.item, a.passo, a.cab, a.globais, a.habs = False, 40, bytearray(g.CABECA), [], [(h, [g.Efeito.novo(177, 0, 2, eff, dura=60)])]
        out[f"UVX{letra}.SPL"] = a.bytes()
    return out


def sorteado(a):
    """ha efeito que so acontece em parte das vezes, fora a resistencia dos elfos?"""
    return any((e.ate, e.de) != (100, 0) and e.op not in (318, 324) for _, es in a.habs for e in es)


def com_teto(a):
    return {e.op for _, es in a.habs for e in es if e.teto or e.piso}


def na_forma(b, nivel):
    """o feitico com todas as formas iguais a que `nivel` lanca, sem mexer nos niveis delas. ApplySpellRES aplica a forma de nivel 1, mas a sombra do 1250 sai pelo nivel de quem lanca: sem isto a
    prova compara formas diferentes (SPCL103 so tem panico da forma 15 em diante; 28/12, 5 diferencas falsas)"""
    onde, n = struct.unpack_from("<IH", b, 0x64)
    formas = [bytes(b[onde + 40 * i:onde + 40 * i + 40]) for i in range(n)]
    serve = [f for f in formas if struct.unpack_from("<H", f, 0x10)[0] <= nivel]
    if not serve:
        return bytes(b)
    boa = max(serve, key=lambda f: struct.unpack_from("<H", f, 0x10)[0])
    out = bytearray(b)
    for i, f in enumerate(formas):
        out[onde + 40 * i:onde + 40 * i + 40] = boa[:0x10] + f[0x10:0x12] + boa[0x12:]
    return bytes(out)


@contextlib.contextmanager
def nas_formas(copia, k, feiticos):
    """durante a partida, cada feitico na forma do NIVEL; na saida cada arquivo volta com os bytes e a data de antes, e o que nao existia no override some"""
    tem = {x.name.lower(): x for x in (copia / "override").iterdir() if x.suffix.lower() == ".spl"}
    guardado, novos = [], []
    try:
        for f in sorted(feiticos):
            x = tem.get(f"{f}.spl".lower())
            b = x.read_bytes() if x else k.ler(f.lower(), "spl")  # o Leitor so conhece nome em minusculas: em maiusculas ele devolve o feitico de fabrica, sem a sombra (28/12, 6 diferencas falsas)
            if not b or na_forma(b, NIVEL) == bytes(b):
                continue
            if x:
                guardado.append((x, md.le(x)))
            else:
                x = copia / "override" / f"{f}.spl"
                novos.append(x)
            x.write_bytes(na_forma(b, NIVEL))
        yield
    finally:
        for x, z in guardado:
            md.devolve(x, z)
        for x in novos:
            x.unlink(missing_ok=True)


def jogar(o, k, gente, casos):
    molde, estados = mm.alvo(mm.gm.Leitor(o.copia), "a"), [g.ids(k.ler("splstate", "ids").decode("latin1"))[m] for m in g.MARCA]
    quem = bytearray(ficha(molde, QUEM, NIVEL))
    quem[0x234:0x237] = bytes([NIVEL, NIVEL, 1])
    quem[0x273], quem[0x270] = 14, 4
    struct.pack_into("<I", quem, 0x10, struct.unpack_from("<I", quem, 0x10)[0] | SOZINHA)  # quem lanca tem o mesmo nivel nas duas partidas
    arq = {QUEM + ".cre": bytes(quem), **feiticos_de_eff(k)}
    arq |= {n + ".cre": ficha(molde, n, nivel, vida, estados[min(nivel // g.SOBE, 3)] if m else None, 4 if f == "SPWI720" else None, bool(o.salva), 0x11 if f == "SPPR715" else None) for n, f, nivel, vida, m in gente}
    passos = "log:UVREF.postos log:UVREF.lancado foto:depois log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim"
    try:
        for n, b in arq.items():
            (o.copia / "override" / n).write_bytes(b)
        for i, caso in enumerate(casos):
            modo = caso.split("-")[0] == "bhaal"
            base = o.destino / f"base-{caso}"
            r.shutil.rmtree(base, ignore_errors=True)
            r.shutil.copytree(p.BASE, base)
            gam = v.gam_de(base)
            gam.write_bytes(dificuldade(mm.forte(gam.read_bytes()), modo))
            if i:
                time.sleep(0 if os.environ.get("EET_VAGA_DENTRO") else 15)
            for y in p.rodar(o.copia, o.destino, {caso: fases(partes(gente)[int(caso.split("-")[1])])}, {caso: passos}, base=base, juntos=1, ini=(f"Game Options/BD_NIGHTMARE_MODE={int(modo)}",))[caso]:
                if y.startswith(("ERRO", "nao")):
                    print(f"{caso}: {'QUEDA DO JOGO: ' if 'o jogo morreu' in y else ''}{y}", flush=True)
    finally:
        for n in arq:
            (o.copia / "override" / n).unlink(missing_ok=True)


def partes(gente):
    return [gente[i:i + POR_JOGO] for i in range(0, len(gente), POR_JOGO)]


def ler(o, gente, modo):
    """{nome: (nivel antes, resultado)}; resultado = 'morta' ou os efeitos que a magia deixou"""
    out = {}
    for i, z in enumerate(partes(gente)):
        ss = c.saves(o.destino / f"{modo}-{i}")
        if len(ss) != 2:
            continue
        antes, depois = ss[0][1], ss[1][1]
        for n, f, *_ in z:
            if n not in antes:
                continue
            fa, fd = antes[n], depois.get(n)
            vivo = fd is not None and struct.unpack_from("<H", fd, 0x24)[0] > 0 and not struct.unpack_from("<I", fd, 0x20)[0] & 0xFC0
            if f in {x for _, x in DISSIPA}:
                tinha, tem = (any(e[10] == c.ALVO for e in c.efeitos(x)) for x in (fa, fd or fa))
                out[n] = fa[0x234], "sem magia antes" if not tinha else "ficou" if tem else "saiu"
                continue
            fonte = lambda e: e[10] == f or e[10].startswith("UVD") or f.startswith("UVX")  # noqa: E731
            out[n] = fa[0x234], sorted({e[0] for e in c.efeitos(fd) if fonte(e) and e[0] not in COSMETICO}) if vivo else "morta"
    return out


def comparar(o, k, gente):
    a, b = ler(o, gente, "normal"), ler(o, gente, "bhaal")
    arquivo = {n: x for n, t, x, _ in g.candidatos(k) if t == "spl"}
    sorte = {f: com_teto(arquivo[f]) for f in {z[1] for z in gente} if f in arquivo and sorteado(arquivo[f])}
    azar, vazio = 0, {}
    certo, ruim, falta, mudou, conta = 0, [], [], {}, {}
    for n, f, nivel, vida, m in gente:
        if n not in a or n not in b:
            falta.append(f"{f} nivel {nivel}")
            continue
        (na, ra), (nb, rb) = a[n], b[n]
        if (na, nb) != (nivel, nivel + g.SOBE):
            ruim.append(f"{f} nivel {nivel}: a ficha tinha {na} no normal e {nb} em Legado de Bhaal")
        if f.startswith("UVX"):
            conta.setdefault(f"{f} (normal)", []).append((nivel, ra))
        elif f in {x for _, x in DISSIPA}:
            for modo, z in (("normal", ra), ("bhaal", rb)):
                conta.setdefault((f, nivel, "com" if m else "sem", modo), []).append(z == "saiu")
        elif m:
            if f in sorte:
                if "morta" in (ra, rb):
                    azar += 1
                    continue
                ra, rb = (sorted(set(z) & sorte[f]) for z in (ra, rb))
            vazio.setdefault(f, set()).add(str(ra))
            certo += ra == rb
            if ra != rb:
                ruim.append(f"{f} nivel {nivel} vida {vida}: normal {ra}, Legado de Bhaal {rb}")
        else:
            mudou.setdefault(f, []).append(ra != rb)
    for z, xs in conta.items():
        print(z, xs if isinstance(z, str) else f"{sum(xs)} de {len(xs)} perderam a magia")
    for z, xs in conta.items():
        if not isinstance(z, str) and z[2:] == ("com", "bhaal"):
            n = conta[(*z[:3], "normal")]
            if abs(sum(xs) - sum(n)) > 3 * (2 * VEZES * 0.25) ** 0.5:
                ruim.append(f"{z[0]} contra nivel {z[1]}: {sum(n)} no normal, {sum(xs)} em Legado de Bhaal")
    nada = sorted(f for f, xs in mudou.items() if not any(xs))
    print(*ruim, sep="\n")
    print(f"{azar} fora da conta, porque o sorteio matou; a faixa nao aparece nesta rodada em: {' '.join(sorted(f for f, z in vazio.items() if len(z) == 1))}")
    print(f"{certo} iguais, {len(ruim)} diferentes, {len(falta)} sem prova; sem a marca, {len(mudou) - len(nada)} de {len(mudou)} feiticos mudavam com a dificuldade; nao mudavam: {' '.join(nada)}")
    (o.destino / "quadro.json").write_text(json.dumps({"normal": a, "bhaal": b, "gente": gente}, ensure_ascii=False))
    return 2 if falta else int(bool(ruim))


REAIS = [("SPWI116", 4), ("SPWI116", 5), ("SPCL103", 18), ("SPCL103", 19), ("SPWI605", 8), ("SPWI605", 9)]
XP = 7000


def fases_reais():
    lugar = lambda i: (700 + 700 * (i % 3), 420 + 500 * (i // 3))  # noqa: E731
    cria = [E(f'ActionOverride(Player1,CreateCreature("uvd{l}{i}",[{lugar(i)[0] + dx}.{lugar(i)[1]}],0))') for i in range(len(REAIS)) for l, dx in (("q", 0), ("a", 60))]
    cria += [E(f'ActionOverride(Player1,CreateCreature("uvdx{j}",[{900 + 60 * j}.300],0))') for j in (0, 1)]
    xp = lambda n: [(300, E("SaveGame(1)")), (3000, f"uvLog('xp{n}')")]  # noqa: E731
    return [(800, "uvLog('comeca')"), (500, " ".join(cria)), (2500, "uvLog('criados')"), (300, E("SaveGame(1)")), (2500, "uvLog('postos')"),
            (400, " ".join(E(f'ActionOverride("uvdq{i}",ReallyForceSpellRES("{f}","uvda{i}"))') for i, (f, _) in enumerate(REAIS))), (9000, "uvLog('lancado')"), *xp(1),
            (300, E('ActionOverride(Player1,ApplySpellRES("SPWI605","uvdx0"))')), (3000, "uvLog('matou')"), *xp(2),
            (300, E('ActionOverride(Player1,ApplySpellRES("SPWI605","uvdx1"))')), (3000, "uvLog('matou')"), *xp(3), (300, "uvLog('fim')")]


def de_verdade(o, k):
    """uvdx0 morre pela SOMBRA em Legado de Bhaal (marcada, inchada); uvdx1 tem a bandeira 22 (nao incha) e morre pelo original.
    A experiencia tem de vir inteira: a dificuldade da 2 x + 1000 por quem ela incha (NightmareUpgrade)"""
    molde, estados = mm.alvo(mm.gm.Leitor(o.copia), "a"), [g.ids(k.ler("splstate", "ids").decode("latin1"))[m] for m in g.MARCA]
    arq = {}
    for i, (f, nivel) in enumerate(REAIS):
        q = bytearray(ficha(molde, f"uvdq{i}", NIVEL, lado=4))
        q[0x234:0x237], q[0x273] = bytes([NIVEL, NIVEL, 1]), 14
        struct.pack_into("<I", q, 0x10, struct.unpack_from("<I", q, 0x10)[0] | SOZINHA)
        arq |= {f"uvdq{i}.cre": bytes(q), f"uvda{i}.cre": ficha(molde, f"uvda{i}", nivel, NEUTRA, estados[min(nivel // g.SOBE, 3)], lado=255)}  # inimigo: estes feiticos poupam o neutro
    arq["uvdx0.cre"] = ficha(molde, "uvdx0", 4, NEUTRA, estados[0], lado=255, xp=XP)
    x1 = bytearray(ficha(molde, "uvdx1", 4, NEUTRA, lado=255, xp=XP))
    struct.pack_into("<I", x1, 0x10, struct.unpack_from("<I", x1, 0x10)[0] | SOZINHA)
    arq["uvdx1.cre"] = bytes(x1)
    if not o.so_comparar:
        try:
            for n, b in arq.items():
                (o.copia / "override" / n).write_bytes(b)
            for caso in o.casos.split(","):
                base = o.destino / f"base-{caso}"
                r.shutil.rmtree(base, ignore_errors=True)
                r.shutil.copytree(p.BASE, base)
                gam = v.gam_de(base)
                gam.write_bytes(dificuldade(mm.forte(gam.read_bytes()), caso == "bhaal"))
                passos = "log:UVREF.postos saves:s0,0 log:UVREF.xp1 foto:depois saves:s1,0 log:UVREF.xp2 saves:s2,0 log:UVREF.xp3 saves:s3,0 log:UVREF.fim"
                for y in p.rodar(o.copia, o.destino, {caso: fases_reais()}, {caso: passos}, base=base, juntos=1, ini=(f"Game Options/BD_NIGHTMARE_MODE={int(caso == 'bhaal')}",))[caso]:
                    if y.startswith(("ERRO", "nao")):
                        print(f"{caso}: {'QUEDA DO JOGO: ' if 'o jogo morreu' in y else ''}{y}", flush=True)
        finally:
            for n in arq:
                (o.copia / "override" / n).unlink(missing_ok=True)
    ruim, visto = 0, {}
    for caso in o.casos.split(","):
        gs = [max((x.read_bytes() for x in (o.destino / caso / f"s{j}").glob("*/*") if x.name.lower() == "baldur.gam"), key=lambda z: struct.unpack_from("<I", z, 8)[0], default=None) for j in range(4)]
        if None in gs:
            print(f"{caso}: falta save")
            return 2
        xp = []
        for z in gs:
            po, = struct.unpack_from("<I", z, 0x20)
            xp.append(struct.unpack_from("<I", z, struct.unpack_from("<I", z, po + 4)[0] + 0x18)[0])
        ultimo = max((o.destino / caso / "s1").glob("0*"), key=lambda s: struct.unpack_from("<I", v.gam_de(s).read_bytes(), 8)[0])
        nomes = pr.por_nome(ultimo)
        for i, (f, nivel) in enumerate(REAIS):
            x = nomes.get(f"uvda{i}")
            vivo = x is not None and struct.unpack_from("<H", x, 0x24)[0] > 0 and not struct.unpack_from("<I", x, 0x20)[0] & 0xFC0
            efs = [e for e in c.efeitos(x) if e[0] not in COSMETICO and (e[10] == f or e[10].startswith("UVD"))] if vivo else []
            relogio = struct.unpack_from("<I", v.gam_de(ultimo).read_bytes(), 8)[0] * 15
            visto.setdefault((f, nivel), []).append("morta" if not vivo else sorted({(e[0], e[2], round((e[5] - relogio) / 900) if e[4] == 4096 else 0) for e in efs}))
        print(f"{caso}: experiencia por quem morreu pela sombra {xp[2] - xp[1]}, pelo original {xp[3] - xp[2]}")
        ruim |= xp[2] - xp[1] != (2 * XP + 1000 if caso == "bhaal" else XP) or xp[3] - xp[2] != XP
    for z, xs in visto.items():
        print("ok" if len(xs) < 2 or xs[0] == xs[1] else "ERRO", *z, "(operacao, valor, minutos que faltam):", *xs)
        ruim |= len(xs) > 1 and xs[0] != xs[1]
    return int(ruim)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--casos", default="normal,bhaal")
    ap.add_argument("--so", default="")
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--listar", action="store_true")
    ap.add_argument("--salva", action="store_true")
    ap.add_argument("--de-verdade", action="store_true")
    o = ap.parse_args(argv)
    o.copia, o.destino = o.copia.resolve(), o.destino.resolve()
    if not o.copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    o.destino.mkdir(parents=True, exist_ok=True)
    k = g.Leitor(o.copia)
    if o.de_verdade:
        return de_verdade(o, k)
    gente = plano(k, g.decisoes(), set(filter(None, o.so.upper().split(","))), not o.salva)
    if o.listar:
        print(len(gente), "criaturas,", len(partes(gente)), "partidas por dificuldade,", len({z[1] for z in gente}), "feiticos")
        return 0
    if not o.so_comparar:
        with nas_formas(o.copia, k, {f for _, f, *_ in gente if not f.startswith("UVX")}):
            jogar(o, k, gente, [f"{m}-{i}" for i in range(len(partes(gente))) for m in o.casos.split(",")])
    return comparar(o, k, gente)


if __name__ == "__main__":
    sys.exit(main())
