#!/usr/bin/env python3
"""provar_salvaguarda.py - 1610, numa COPIA: a salvaguarda baixa falha no Legado de Bhaal? E com o conserto do salvaguarda_bhaal.py? (univo-core, 26/12/2026)

Um feitico de prova com cinco efeitos, um por tipo de salvaguarda, cai em criaturas iguais que so diferem na salvaguarda da ficha. Conta-se quantos efeitos elas evitaram.
  sem   a ficha como o jogo tem: no Legado, quem tem menos de 5 TEM de falhar quase sempre (o defeito); senao a prova nao mede nada
  com   a ficha consertada: no normal, a mesma parcela da ficha original; no Legado, melhor que no normal
Uso: python3 provar_salvaguarda.py COPIA DESTINO [--casos normal,bhaal] [--so-comparar]      2 partidas, ~2 min cada
     --fichas bdcaela2,sarevo   em vez das notas, as fichas do proprio jogo (sem conserto na COPIA), sem itens, sem conversa e sem resistencia a magia, para so a salvaguarda decidir
Saida 0 = defeito visto e conserto certo; 1 = conserto errado; 2 = falta prova, ou o defeito nao apareceu.
"""
import argparse
import os
import struct
import sys
import time
from pathlib import Path

import provar_dificuldade as d
import salvaguarda_bhaal as s

g, c, p, v, mm, E = d.g, d.c, d.p, d.v, d.mm, d.E
FEITICO, VEZES, NOTAS = "UVSALV", 12, (0, 2, 4, 5, 9)
MARCAS = {1: 44, 2: 15, 4: 10, 8: 19, 16: 49}  # tipo de salvaguarda: efeito que fica na ficha de quem falhou (um atributo a mais)
CADA = len(MARCAS) * VEZES


def feitico():
    a = g.Arquivo.__new__(g.Arquivo)
    h = bytearray(40)
    h[0], h[2], h[0xC] = 1, 2, 1
    struct.pack_into("<HH", h, 0xE, 100, 1)
    struct.pack_into("<H", h, 0x26, 1)
    a.item, a.passo, a.cab, a.globais, a.habs = False, 40, bytearray(g.CABECA), [], [(h, [g.Efeito.novo(op, 1, 0, dura=600, salva=t) for t, op in MARCAS.items()])]
    return a.bytes()


def nua(b, nome):
    """a ficha do jogo parada e so com a salvaguarda dela: sem itens, conversa, roteiros nem resistencia a magia, com vida para aguentar"""
    b = bytearray(b)
    struct.pack_into("<HH", b, 0x24, d.NEUTRA, d.NEUTRA)
    b[0x5D], b[0x270] = 0, 128
    b[0x248:0x270] = b"None\0\0\0\0" * 5
    b[0x280:0x2A0], b[0x2CC:0x2D4] = nome.encode().ljust(32, b"\0"), b"None\0\0\0\0"
    lugares, = struct.unpack_from("<I", b, 0x2B8)
    struct.pack_into("<I", b, 0x2C0, 0)
    b[lugares:lugares + 76] = b"\xff" * 76
    return bytes(b)


def gente():
    """[(nome, nota, consertada)]; com --fichas, a nota e o nome da ficha"""
    return [(f"uvs{i:03}", n, com) for i, (n, com, _) in enumerate((n, com, x) for n in NOTAS for com in (False, True) for x in range(VEZES))]


def ficha(molde, nome, nota, com, k=None):
    if isinstance(nota, str):
        b = k.ler(nota, "cre")
        assert s.baixas(b), f"{nota} ja esta consertada nesta copia: a prova precisa da ficha original"
        return nua(s.consertar(b) if com else b, nome)
    b = bytearray(d.ficha(molde, nome, 10))
    b[0x54:0x59] = bytes([nota]) * 5
    return s.consertar(bytes(b)) if com else bytes(b)


def evitou(cre):
    """quantos dos cinco efeitos a criatura evitou"""
    return len(MARCAS) - len({e[0] for e in c.efeitos(cre) if e[10] == FEITICO and e[0] in MARCAS.values()})


def julgar(m):
    """m = {(caso, nota, com): parcela evitada, de 0 a 1} -> [(True | False | None, texto)]"""
    for n in NOTAS:
        x = [m.get((caso, n, com)) for caso in ("normal", "bhaal") for com in (False, True)]
        if None in x:
            yield None, f"nota {n}: falta partida"
            continue
        ns, nc, bs, bc = x
        diz = f"nota {n}: normal {ns:.0%} (consertada {nc:.0%}); Legado {bs:.0%} (consertada {bc:.0%})"
        if isinstance(n, str) or n < s.TIRA:
            if bs > 0.35:
                yield None, diz + ": o defeito nao apareceu"
            else:
                yield bc >= 0.9 and abs(nc - ns) <= 0.2, diz
        else:
            yield abs(nc - ns) <= 0.25 and abs(bc - bs) <= 0.25, diz


def jogar(o, casos):
    molde, k = mm.alvo(mm.gm.Leitor(o.copia), "a"), g.Leitor(o.copia)
    quem = bytearray(d.ficha(molde, d.QUEM, d.NIVEL))
    quem[0x270] = 4
    struct.pack_into("<I", quem, 0x10, struct.unpack_from("<I", quem, 0x10)[0] | d.SOZINHA)
    todos = gente()
    arq = {d.QUEM + ".cre": bytes(quem), FEITICO + ".spl": feitico(), **{n + ".cre": ficha(molde, n, nota, com, k) for n, nota, com in todos}}
    assert not any((o.copia / "override" / n).exists() for n in arq), "sobrou arquivo de prova na copia"
    passos = "log:UVREF.postos log:UVREF.lancado foto:depois log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim"
    for i, caso in enumerate(casos):
        base = o.destino / f"base-{caso}"
        d.r.shutil.rmtree(base, ignore_errors=True)
        d.r.shutil.copytree(p.BASE, base)
        gam = v.gam_de(base)
        gam.write_bytes(d.dificuldade(mm.forte(gam.read_bytes()), caso == "bhaal"))
        if i:
            time.sleep(0 if os.environ.get("EET_VAGA_DENTRO") else 15)
        d.r.shutil.rmtree(o.destino / caso, ignore_errors=True)
        z = p.rodar(o.copia, o.destino, {caso: d.fases([(n, FEITICO) for n, *_ in todos])}, {caso: passos}, postos={o.copia / "override" / n: b for n, b in arq.items()}, base=base, juntos=1, ini=(f"Game Options/BD_NIGHTMARE_MODE={int(caso == 'bhaal')}",))[caso]
        print(f"{caso}:", *[y for y in z if y.startswith(("ERRO", "nao", "fim"))], flush=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--casos", default="normal,bhaal")
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--fichas", default="")
    o = ap.parse_args(argv)
    global NOTAS
    NOTAS = tuple(o.fichas.split(",")) if o.fichas else NOTAS
    o.copia, o.destino = o.copia.resolve(), o.destino.resolve()
    if not o.copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    o.destino.mkdir(parents=True, exist_ok=True)
    if not o.so_comparar:
        jogar(o, o.casos.split(","))
    m = {}
    for caso in ("normal", "bhaal"):
        ss = c.saves(o.destino / caso)
        if len(ss) != 2:
            continue
        antes, depois = ss[0][1], ss[1][1]
        for nota in NOTAS:
            for com in (False, True):
                xs = [n for n, a, b in gente() if (a, b) == (nota, com) and n in antes and n in depois]
                if len(xs) >= VEZES - 1:
                    m[caso, nota, com] = sum(evitou(depois[n]) for n in xs) / (len(MARCAS) * len(xs))
                    base = {tuple(antes[n][0x54:0x59]) for n in xs}
                    print(f"   {caso} nota {nota} {'com' if com else 'sem'}: {len(xs)} criaturas, na ficha do save {sorted(base)}, evitaram {m[caso, nota, com]:.0%}")
    js = list(julgar(m))
    print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'ERRADO'} {z}" for ok, z in js), sep="\n")
    return 2 if any(ok is None for ok, _ in js) else int(not all(ok for ok, _ in js))


if __name__ == "__main__":
    sys.exit(main())
