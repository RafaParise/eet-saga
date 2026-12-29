#!/usr/bin/env python3
"""provar_pergaminho_prazo.py - P336, componente 2290, em partida: lancada de PERGAMINHO, a parte de fogo e frio dura o mesmo que a magia (o icone).

O pergaminho lanca no nivel dele (10). As partes sao subfeiticos do efeito 326, e medido em 29/12/2026 ele usa o nivel de QUEM USA: um mago de nivel 4 perderia a protecao antes de o icone apagar.
Cada pergaminho e usado por um mago de nivel 4 e por um de nivel 20; no save, todo prazo de 28, 30, 84 e 85 tem de ser o do icone (142) da mesma pessoa.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_pergaminho_prazo.py COPIA DESTINO [--so-comparar]     ~1 min; COPIA ja com o 2290
Saida 0 = iguais; 1 = prazo diferente; 2 = falta prova.
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_detectar as d  # noqa: E402
import provar_resistencias as q  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E = q.E
ITENS = ("uvms731", "uvms232", "scrl6h", "scrl6i")  # Barreira Elemental, Menor, Protecao contra o Fogo e contra o Frio
OPS = {"uvms731": (28, 30, 84, 85), "uvms232": (28, 30, 84, 85), "scrl6h": (30, 84), "scrl6i": (28, 85)}
SONDA = {"uvqs1": (326, 0, 0), "uvqs2": (146, 10, 0), "uvqs3": (146, 10, 1), "uvqs4": (146, 10, 2)}  # em que nivel cada jeito de lancar chega: o p1 do 101 e o nivel da forma usada
GENTE = {f"uvq{i}{'ab'[n > 9]}": (it, n) for i, it in enumerate(ITENS) for n in (4, 20)}


def niveis40(n):
    """subfeitico de 40 formas; a de nivel k poe um 101 com p1 = k"""
    m = q.magia([(101, 0, 5, 0, 300, 0)])
    cab, ef = m[0x72:0x72 + 40], m[0x72 + 40:]
    b = bytearray(m[:0x72])
    struct.pack_into("<HI", b, 0x68, 40, 0x72 + 40 * 40)
    for k in range(1, 41):
        c = bytearray(cab)
        struct.pack_into("<H", c, 0x10, k)
        struct.pack_into("<HH", c, 0x1E, 1, k - 1)
        b += c
    return bytes(b) + b"".join(ef[:4] + struct.pack("<i", k) + ef[8:] for k in range(1, 41))


def montar(l, molde):
    arq = {f"{n}.spl": niveis40(n) for n in SONDA}
    arq["uvqsonda.spl"] = q.magia([(op, p1, p2, 1, 0, 0, n) for n, (op, p1, p2) in SONDA.items()])
    arq["uvqz.cre"] = bytes(q.bicho(molde, "uvqz", {0x270: 2, 0x273: 1, 0x234: 4}, (), None))
    for n, (item, nivel) in GENTE.items():
        lugar = q.LUGAR.get(struct.unpack_from("<H", l.ler(item, "itm"), 0x1C)[0], 18)
        b = bytearray(q.bicho(molde, n, {0x270: 2, 0x273: 1, 0x234: nivel}, (), (item, lugar)))
        struct.pack_into("<H", b, struct.unpack_from("<I", b, 0x2BC)[0] + 10, 1)
        arq[f"{n}.cre"] = bytes(b)
    return arq


def fases():
    nasce = " ".join(E(f'ActionOverride(Player1,CreateCreature("{n}",[{1032 + 24 * (i % 4)}.{492 + 28 * (i // 4)}],0))') for i, n in enumerate((*GENTE, "uvqz")))
    usa = " ".join(E(f'ActionOverride("{n}",UseItem("{it}",Myself))') for n, (it, _) in GENTE.items()) + " " + E('ActionOverride("uvqz",ReallyForceSpellRES("uvqsonda",Myself))')
    return [(800, "uvLog('comeca')"), (3000, nasce), (300, "uvLog('criados')"), (11000, usa), (2000, E("SaveGame(1)")), (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def julgar(t, vivos):
    """[(certo?, texto)]"""
    out = []
    for n, (item, nivel) in GENTE.items():
        falta = lambda op: sorted({round(p / 15 - t) for _, p in d.efeitos(vivos[n], op)})  # noqa: E731
        icone = falta(142) if n in vivos else []
        for op in OPS[item]:
            tem = falta(op) if n in vivos else []
            ok = None if len(icone) != 1 else len(tem) == 1 and abs(tem[0] - icone[0]) <= 1
            out.append((ok, f"{item}, mago de nivel {nivel}: efeito {op} com {tem} s, icone com {icone} s"))
    return out


def sonda(vivos):
    """{subfeitico: [nivel em que chegou]}"""
    f, out = vivos.get("uvqz", bytes(0x2D4)), {n: [] for n in SONDA}
    o, k = struct.unpack_from("<II", f, 0x2C4)
    for z in range(o, o + 264 * k, 264):
        if (eu := f[z + 0x8C:z + 0x94].split(b"\0")[0].decode("latin-1").lower()) in out and struct.unpack_from("<I", f, z + 8)[0] == 101:
            out[eu].append(struct.unpack_from("<i", f, z + 0x14)[0])
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia = a.copia.resolve()
    if not a.copia.name.startswith("_prova") or a.copia.name == "_prova-congelada":
        ap.error("so em copia _prova-*, nunca na congelada")
    if not a.so_comparar:
        base, over = a.destino / "base", a.copia / "override"
        shutil.rmtree(a.destino, ignore_errors=True)
        shutil.copytree(q.p.BASE, base)
        gam = q.v.gam_de(base)
        gam.write_bytes(q.mm.forte(gam.read_bytes()))
        arq = montar(Leitor(a.copia), q.mm.alvo(q.mm.gm.Leitor(a.copia), "a"))
        ha = {x.name.lower() for x in over.iterdir()}
        if ruim := [n for n in arq if n.lower() in ha]:
            sys.exit(f"outra prova esta usando esta copia: {ruim[:3]}")
        try:
            for n, b in arq.items():
                (over / n).write_bytes(b)
            for y in q.p.rodar(a.copia, a.destino, {"det": fases()}, {"det": "log:UVREF.criados log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim"}, base=base, juntos=1)["det"]:
                if y.startswith(("ERRO", "nao")):
                    print(y)
        finally:
            for n in arq:
                (over / n).unlink(missing_ok=True)
    ss = d.ler_saves(a.destino / "det")
    if not ss:
        print("SEM PROVA: nenhum save")
        return 2
    fim = julgar(*ss[-1])
    for ok, texto in fim:
        print(f"{'SEM PROVA' if ok is None else 'certo' if ok else 'ERRADO':9} {texto}")
    for n, ns in sonda(ss[-1][1]).items():
        print(f"medida    efeito {SONDA[n][0]} com p1={SONDA[n][1]} e modo {SONDA[n][2]}, lancado por mago de nivel 4: chega no nivel {ns}")
    print(f"{sum(ok is True for ok, _ in fim)} certas, {sum(ok is False for ok, _ in fim)} erradas, {sum(ok is None for ok, _ in fim)} sem prova")
    return 2 if any(ok is None for ok, _ in fim) else int(any(ok is False for ok, _ in fim))


if __name__ == "__main__":
    sys.exit(main())
