#!/usr/bin/env python3
"""provar_raio_das_armadilhas.py - P175, em partida: a armadilha de raio (gtlb.bcs, 45 na saga) fere quem pisa nela?

Poe no lugar aberto (BG5600) uma armadilha igual a da copia, que rearma, e o heroi (400 de vida) passa tres vezes por cima; a vida e lida no save, antes e depois de cada passada.
Uso: provar_raio_das_armadilhas.py COPIA DESTINO [--consertado] [--so-comparar]     ~2 min; --consertado usa o roteiro certo em vez do da copia (para ver o conserto antes de instalar)
Saida 0 = feriu nas tres; 1 = pisou e nao feriu; 2 = falta prova.
"""
import argparse
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lugar_aberto as la  # noqa: E402
import provar_invocados as pi  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

q, E = pi.q, pi.E
MOLDE, PASSADAS = "bg5201", 3
CX, CY = la.CENTRO[0] + 200, la.CENTRO[1]
MEIA, FORA = (60, 60), 170
CERTO = """IF
  OR(2)
    Entered([GOODCUTOFF])
    Entered([NEUTRAL])
THEN
  RESPONSE #100
    DisplayString(LastTrigger,14381)
    CreateCreatureObject("cdgtlbtr",Myself,0,0,0)
    ActionOverride("cdgtlbtr",ReallyForceSpell([PC],TRAP_LIGHTNING_BOLT))
    ActionOverride("cdgtlbtr",DestroySelf())
END
"""


def com_armadilha(are, molde):
    """a area com mais uma armadilha, copia da 1a que usa gtlb em `molde`; as listas de regioes e de cantos vao para o fim do arquivo"""
    o, n = struct.unpack_from("<I", molde, 0x5C)[0], struct.unpack_from("<H", molde, 0x5A)[0]
    r = next(bytearray(molde[o + 196 * i:o + 196 * (i + 1)]) for i in range(n) if molde[o + 196 * i + 0x7C:o + 196 * i + 0x84].split(b"\0")[0].lower() == b"gtlb")
    b = bytearray(are)
    b[0x14] &= 0xFE  # a area aberta proibe salvar
    n, (o,) = struct.unpack_from("<H", b, 0x5A)[0], struct.unpack_from("<I", b, 0x5C)
    vo, vn = struct.unpack_from("<IH", b, 0x7C)
    x1, y1, x2, y2 = CX - MEIA[0], CY - MEIA[1], CX + MEIA[0], CY + MEIA[1]
    struct.pack_into("<HHHHHI", r, 0x22, x1, y1, x2, y2, 4, vn)
    struct.pack_into("<I", r, 0x60, 0x2 | 0x8)  # rearma
    struct.pack_into("<HHHH", r, 0x6C, 1, 0, CX, CY - 150)  # armada, nao vista, o raio sai de cima
    r[:32] = b"uvraio".ljust(32, b"\0")
    cantos = bytes(b[vo:vo + 4 * vn]) + struct.pack("<8H", x1, y1, x2, y1, x2, y2, x1, y2)
    regioes = bytes(b[o:o + 196 * n]) + bytes(r)
    struct.pack_into("<H", b, 0x5A, n + 1)
    struct.pack_into("<I", b, 0x5C, len(b))
    b += regioes
    struct.pack_into("<IH", b, 0x7C, len(b), vn + 4)
    return bytes(b + cantos)


def fases():
    vai = lambda x: E(f"ActionOverride(Player1,MoveToPoint([{x}.{CY}]))")  # noqa: E731
    s = E("SaveGame(1)")
    f = [*la.fases(E(f"ActionOverride(Player1,JumpToPoint([{CX - FORA}.{CY}]))")), (1500, s), (500, "uvLog('antes.')")]
    for i in range(PASSADAS):
        f += [(3000, vai(CX + (FORA if i % 2 == 0 else -FORA))), (4000, f"uvLog('passa{i}.')"), (2500, s), (500, f"uvLog('passou{i}.')")]
    return f + [(800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def heroi(gam):
    """(vida, x, y) do protagonista"""
    o, n = struct.unpack_from("<II", gam, 0x20)
    r = next(o + 352 * i for i in range(n) if struct.unpack_from("<H", gam, o + 352 * i + 2)[0] == 0)
    return struct.unpack_from("<h", gam, struct.unpack_from("<I", gam, r + 4)[0] + 0x24)[0], *struct.unpack_from("<HH", gam, r + 0x20)


def ler(pasta):
    gs = {struct.unpack_from("<I", g, 8)[0]: g for s in Path(pasta).glob("s*/000000001-*") for g in [q.v.gam_de(s).read_bytes()]}
    return [heroi(gs[t]) for t in sorted(gs)]


def julgar(v):
    """[(certo? ou None, texto)] de cada passada"""
    if len(v) != PASSADAS + 1:
        return [(None, f"{len(v)} saves de {PASSADAS + 1}")]
    out = []
    for i, (a, b) in enumerate(zip(v, v[1:]), 1):
        cruzou = (a[1] - CX) * (b[1] - CX) < 0
        out.append((b[0] < a[0] if cruzou else None, f"passada {i}: de x={a[1]} a x={b[1]}, vida {a[0]} -> {b[0]}" + ("" if cruzou else " (nao atravessou)")))
    return out


def compilar(copia):
    with tempfile.TemporaryDirectory() as t:
        (Path(t) / "gtlb.baf").write_text(CERTO)
        x = subprocess.run(["./weidu", "--game", ".", "--no-exit-pause", "--noautoupdate", "--use-lang", "pt_BR", "--out", t, f"{t}/gtlb.baf"], capture_output=True, text=True, stdin=subprocess.DEVNULL, cwd=copia, timeout=120)
        ha = [y for y in Path(t).iterdir() if y.name.lower() == "gtlb.bcs"]
        if not ha:
            sys.exit("o roteiro nao compilou:\n" + (x.stdout + x.stderr)[-1500:])
        return ha[0].read_bytes()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--consertado", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia = a.copia.resolve()
    if not a.copia.name.startswith("_prova") or a.copia.name == "_prova-congelada":
        ap.error("so em copia _prova-*, nunca na congelada")
    if not a.so_comparar:
        l = Leitor(a.copia)
        if not la.conferir(l):
            sys.exit("o lugar aberto da prova mudou: rode lugar_aberto.py e escolha outro")
        base, over = a.destino / "base", a.copia / "override"
        shutil.rmtree(a.destino, ignore_errors=True)
        shutil.copytree(q.p.BASE, base)
        gam = q.v.gam_de(base)
        gam.write_bytes(q.mm.forte(gam.read_bytes()))
        arq = {over / pi.AREA: com_armadilha(l.ler("bg5600", "are"), l.ler(MOLDE, "are"))}
        if a.consertado:
            arq[over / "gtlb.bcs"] = compilar(a.copia)
        vigia = la.VAZIA + " log:UVREF.antes[.]" + "".join(f" log:UVREF.passa{i}[.] foto:passa{i} log:UVREF.passou{i}[.]" for i in range(PASSADAS)) + " log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim"
        for y in q.p.rodar(a.copia, a.destino, {"raio": fases()}, {"raio": vigia}, base=base, juntos=1, postos=arq)["raio"]:
            if y.startswith(("ERRO", "nao")):
                print(y)
    fim = julgar(ler(a.destino / "raio"))
    for ok, texto in fim:
        print({True: "fere     ", False: "NAO FERE ", None: "SEM PROVA"}[ok], texto)
    return 2 if any(ok is None for ok, _ in fim) else int(any(not ok for ok, _ in fim))


if __name__ == "__main__":
    sys.exit(main())
