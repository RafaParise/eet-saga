#!/usr/bin/env python3
"""provar_dificuldade.py - P181, numa COPIA com o componente 1250: em Legado de Bhaal cada feitico com teto pega as MESMAS criaturas da dificuldade normal (univo-core, 25/12/2026).

Cada feitico adaptado cai em criaturas nos dois lados de cada limite dele (nivel ou vida), com salvamento que sempre falha, em duas partidas iguais: normal e Legado de Bhaal.
  com marca   como o 1250 deixa a ficha: o resultado tem de ser igual nas duas partidas
  sem marca   como era antes: em Legado de Bhaal TEM de sair diferente, senao a prova nao mede nada
O Dissipar vai a parte, com VEZES criaturas por diferenca de nivel: a parcela que perde a magia tem de ser a mesma. Os .eff com teto (die, stun...) sao medidos so no normal: o motor honra o teto deles?
Uso: python3 provar_dificuldade.py COPIA DESTINO [--casos normal,bhaal] [--so-comparar] [--so SPWI116,SPWI220]
Saida 0 = iguais; 1 = algo diferente; 2 = falta prova.
"""
import argparse
import json
import re
import struct
import sys
import time
from pathlib import Path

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


def ficha(molde, nome, nivel, vida=NEUTRA, marca=None, geral=None):
    b = bytearray(pr.bicho(molde, nome))
    struct.pack_into("<HH", b, 0x24, vida, vida)
    b[0x234:0x237] = bytes([nivel, 1, 1])
    b[0x54:0x59] = b"\x32" * 5  # 50: falha sempre, tambem com os 5 a menos da dificuldade
    if geral:
        b[0x271] = geral
    return g.marcar(bytes(b), marca) if marca else bytes(b)


def plano(k, d, estados, so=None):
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
    if not so:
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


def jogar(o, k, gente, casos):
    molde, estados = mm.alvo(mm.gm.Leitor(o.copia), "a"), [g.ids(k.ler("splstate", "ids").decode("latin1"))[m] for m in g.MARCA]
    quem = bytearray(ficha(molde, QUEM, NIVEL))
    quem[0x234:0x237] = bytes([NIVEL, NIVEL, 1])
    quem[0x273], quem[0x270] = 14, 4
    struct.pack_into("<I", quem, 0x10, struct.unpack_from("<I", quem, 0x10)[0] | SOZINHA)  # quem lanca tem o mesmo nivel nas duas partidas
    arq = {QUEM + ".cre": bytes(quem), **feiticos_de_eff(k)}
    arq |= {n + ".cre": ficha(molde, n, nivel, vida, estados[min(nivel // g.SOBE, 3)] if m else None, 4 if f == "SPWI720" else None) for n, f, nivel, vida, m in gente}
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
                time.sleep(15)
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
    print(f"{certo} iguais, {len(ruim)} diferentes, {len(falta)} sem prova; sem a marca, {len(mudou) - len(nada)} de {len(mudou)} feiticos mudavam com a dificuldade; nao mudavam: {' '.join(nada)}")
    (o.destino / "quadro.json").write_text(json.dumps({"normal": a, "bhaal": b, "gente": gente}, ensure_ascii=False))
    return 2 if falta else int(bool(ruim))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--casos", default="normal,bhaal")
    ap.add_argument("--so", default="")
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--listar", action="store_true")
    o = ap.parse_args(argv)
    o.copia, o.destino = o.copia.resolve(), o.destino.resolve()
    if not o.copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    o.destino.mkdir(parents=True, exist_ok=True)
    k = g.Leitor(o.copia)
    gente = plano(k, g.decisoes(), None, set(filter(None, o.so.upper().split(","))))
    if o.listar:
        print(len(gente), "criaturas,", len(partes(gente)), "partidas por dificuldade,", len({z[1] for z in gente}), "feiticos")
        return 0
    if not o.so_comparar:
        jogar(o, k, gente, [f"{m}-{i}" for i in range(len(partes(gente))) for m in o.casos.split(",")])
    return comparar(o, k, gente)


if __name__ == "__main__":
    sys.exit(main())
