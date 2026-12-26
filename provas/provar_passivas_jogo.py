#!/usr/bin/env python3
"""provar_passivas_jogo.py - P191, numa COPIA: sono e dominacao contra elfo (90%) e meio-elfo (30%), vistos EM JOGO (pc-linux, 25/12/2026).

Cada magia cai uma vez em 8 elfos, 20 meio-elfos e 4 humanos que nunca passam na salvaguarda; o save diz em quem pegou.
Controles: o humano tem de levar sempre; a SPWI506 ja testava a raca antes do conserto e tem de dar certo com e sem ele.
Uso: python3 provar_passivas_jogo.py COPIA DESTINO [--instalar] [--so-comparar]      2 partidas, ~1 min cada
  --instalar   poe o passivas_racas.tph na copia com o WeiDU antes de jogar (sem ele, a prova tem de sair 1: e o jogo sem o conserto)
Saida 0 = tudo como a regra; 1 = algo diferente; 2 = falta prova.
"""
import argparse
import subprocess
import sys
from math import comb
from pathlib import Path

import provar_resistencias as q

r, p, v, mm, E = q.r, q.p, q.v, q.mm, q.E
MAGIAS = {"SPWI506": 5, "SPPR405": 5, "OHBANE3": 5, "IWIN169": 39, "IDIN169": 39, "SPWI936": 5, "UVW936": 5}  # magia: o efeito que ela deixa
#        nome: (byte da raca, quantos, chance de resistir)
RACAS = {"elfo": (2, 8, 0.90), "meio-elfo": (3, 20, 0.30), "humano": (1, 4, 0.0)}  # 20 meio-elfos: com menos, "nenhum resistiu" ainda caberia no azar
CASOS = {"m1": ("SPWI506", "SPPR405", "OHBANE3", "SPWI936"), "m2": ("IWIN169", "IDIN169", "UVW936")}  # a Dominacao em Massa dura 6 s: vai por ultimo
SALVA = {0x54 + i: 30 for i in range(5)}  # salvaguarda que o dado de 20 nao alcanca
ACASO = 0.001  # resultado mais raro que isto nao e azar


def caudas(n, k, c):
    """(chance de sair k ou menos, chance de sair k ou mais) em n sorteios de chance c"""
    f = [comb(n, i) * c**i * (1 - c) ** (n - i) for i in range(n + 1)]
    return sum(f[:k + 1]), sum(f[k:])


def cabe(n, k, c):
    return k == 0 if c == 0 else min(caudas(n, k, c)) >= ACASO


def montar(molde, magias):
    """({arquivo: bytes}, [(nome, magia, raca)])"""
    arq, gente = {}, []
    for m in magias:
        for raca, (byte, quantos, _) in RACAS.items():
            for _ in range(quantos):
                nome = f"uvp{len(gente):03}"
                arq[nome + ".cre"] = q.bicho(molde, nome, ficha={**SALVA, 0x271: 1, 0x272: byte})
                gente.append((nome, m, raca))
    return arq, gente


def fases(gente):
    junto = lambda xs, n, ms: [(ms, " ".join(xs[i:i + n])) for i in range(0, len(xs), n)]  # noqa: E731
    salva = (3000, E("SaveGame(1)"))
    out = [(800, "uvLog('comeca')")]
    out += junto([E(f'ActionOverride(Player1,CreateCreature("{g[0]}",[{900 + 40 * (i % 14)}.{520 + 40 * (i // 14)}],0))') for i, g in enumerate(gente)], 12, 250)
    out += [(2500, "uvLog('criados')"), (300, "uvLog('protegidos')"), salva]
    out += junto([E(f'ActionOverride("{g[0]}",ApplySpellRES("{g[1]}",Myself))') for g in gente], 24, 100)
    return out + [(700, "uvLog('lancado')"), salva, (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def pegou(f, op, magia):
    o, n = q.struct.unpack_from("<II", f, 0x2C4)
    return any(q.struct.unpack_from("<I", f, z + 8)[0] == op and v.c.txt(f[z + 0x8C:z + 0x94]).upper() == magia for z in range(o, o + 264 * n, 264))


def contar(gente, antes, depois):
    """{(magia, raca): (quantos resistiram, quantos valem)}"""
    out = {(m, raca): [0, 0] for _, m, raca in gente}
    for nome, m, raca in gente:
        if nome in antes and nome in depois and antes[nome][0x272] == RACAS[raca][0]:
            out[m, raca][0] += not pegou(depois[nome], MAGIAS[m], m)
            out[m, raca][1] += 1
    return {k: tuple(z) for k, z in out.items()}


def julgar(contas):
    """[(certo? ou None, texto)]"""
    out = []
    for (m, raca), (k, n) in contas.items():
        _, quantos, c = RACAS[raca]
        humano = contas.get((m, "humano"), (0, 0))
        if n < quantos:
            out.append((None, f"{m} {raca}: so {n} de {quantos} estavam nos dois saves"))
        elif raca != "humano" and humano[0] == humano[1]:
            out.append((None, f"{m} {raca}: a magia nao pegou nem no humano, a conta nao vale"))
        else:
            out.append((cabe(n, k, c), f"{m} {raca}: resistiram {k} de {n}; a regra da {c:.0%}"))
    return out


def instalar(copia):
    pasta = copia / "uvracas"
    pasta.mkdir(exist_ok=True)
    tph = Path(__file__).with_name("passivas_racas.tph").read_text(encoding="utf-8")
    (pasta / "uvracas.tp2").write_text(f"BACKUP ~uvracas/backup~\nAUTHOR ~univo~\nBEGIN ~Racas: P191 e P206~\n{tph}", encoding="utf-8")
    f = subprocess.run([str(copia / "weidu"), "uvracas/uvracas.tp2", "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--language", "0",
                        "--force-install", "0"], cwd=copia, capture_output=True, text=True, errors="replace", timeout=600, stdin=subprocess.DEVNULL)
    if "SUCCESSFULLY INSTALLED" not in f.stdout:
        sys.exit("weidu: " + f.stdout[-1800:])
    print("instalado na copia")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--instalar", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    o.copia = o.copia.resolve()
    if not o.copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    if o.instalar:
        instalar(o.copia)
    molde = mm.alvo(mm.gm.Leitor(o.copia), "a")
    feitos = {c: montar(molde, ms) for c, ms in CASOS.items()}
    if not o.so_comparar:
        arq = {n: b for z, _ in feitos.values() for n, b in z.items()}
        for c, (z, _) in feitos.items():  # nomes proprios por caso
            assert all(arq[n] == b for n, b in z.items()), c
        base = o.destino / "base"
        r.shutil.rmtree(base, ignore_errors=True)
        r.shutil.copytree(p.BASE, base)
        gam = v.gam_de(base)
        gam.write_bytes(mm.forte(gam.read_bytes()))
        try:
            for n, b in arq.items():
                (o.copia / "override" / n).write_bytes(b)
            jogo = "log:UVREF.protegidos foto:antes log:UVREF.lancado foto:depois log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim"
            for c, z in p.rodar(o.copia, o.destino, {c: fases(g) for c, (_, g) in feitos.items()}, dict.fromkeys(feitos, jogo), base=base, juntos=1).items():
                print(*(f"{c}: {y}" for y in z if y.startswith(("ERRO", "nao"))), sep="\n", end="")
        finally:
            for n in arq:
                (o.copia / "override" / n).unlink(missing_ok=True)
    ruim = falta = certo = 0
    for c, (_, gente) in feitos.items():
        ss = q.dos_saves(o.destino / c)
        if len(ss) != 2:
            print(f"SEM PROVA {c}: {len(ss)} saves de 2")
            falta += 1
            continue
        for ok, texto in julgar(contar(gente, *ss)):
            print(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'ERRO':9} {texto}")
            falta += ok is None
            ruim += ok is False
            certo += ok is True
    print(f"{certo} certas, {ruim} diferentes da regra, {falta} sem prova")
    return 2 if falta else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
