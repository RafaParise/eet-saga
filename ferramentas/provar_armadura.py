#!/usr/bin/env python3
"""provar_armadura.py - P336, componente 2290, em partida: a Armadura (spwi102) lancada em outro.

Cada caso e um par de bichos lado a lado, de CA natural 10: um lanca (acao de conjurar, com o gesto e o toque) e o outro recebe. A CA que o MOTOR calcula em cada um sai do CheckStat de um roteiro e e lida no save.
Alvo nu, com couro (CA 8), cota de malha (CA 5), placas (CA 2), escudo, Destreza 18 e ja com a Armadura; em si mesmo; pelo pergaminho em outro; pelo anel no portador; a copia dos magos inimigos em si.
Controles: ninguem lanca nada (10); a magia de antes ("velha") cai em quem lanca, e o alvo fica em 10.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_armadura.py COPIA DESTINO [--so-comparar]     ~1 min; COPIA ja com o 2290
Saida 0 = tudo como a regra; 1 = algo diferente; 2 = falta prova.
"""
import argparse
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conferir_magias_que_valem as c  # noqa: E402
import provar_resistencias as q  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E, CORPO, ESCUDO, ANEL, RAPIDO = q.E, 1, 2, 4, 18
DEZ = {0x46: 10, 0x47: 0, 0x48: 10, 0x49: 0, 0x23C: 10}  # CA natural e Destreza sem bonus
A, OUTRO, SI = "spwi102", "o", "Myself"
#        caso: (item de quem lanca, item do alvo, ficha do alvo, [acoes], CA de quem lanca, CA do alvo)
CASOS = {
    "nada": (None, None, {}, [], 10, 10),
    "em outro, nu": (None, None, {}, [(A, OUTRO)], 10, 6),
    "em outro de couro": (None, ("leat01", CORPO), {}, [(A, OUTRO)], 10, 6),
    "em outro de malha": (None, ("chan01", CORPO), {}, [(A, OUTRO)], 10, 5),
    "em outro de placas": (None, ("plat02", CORPO), {}, [(A, OUTRO)], 10, 2),
    "em outro com escudo": (None, ("shld01", ESCUDO), {}, [(A, OUTRO)], 10, 5),
    "em outro de Destreza 18": (None, None, {0x23C: 18}, [(A, OUTRO)], 10, 2),
    "em outro, duas vezes": (None, None, {}, [(A, OUTRO), (A, OUTRO)], 10, 6),
    "em si mesmo": (None, None, {}, [(A, SI)], 6, 10),
    "pergaminho em outro": (("scrl67", RAPIDO), None, {}, [("item", OUTRO)], 10, 6),
    "anel, no portador": (("z0ring78", ANEL), None, {}, [("item", SI)], 6, 10),
    "copia dos magos, em si": (None, None, {}, [("dwsw102", SI)], 6, 10),
    "velha em outro": (None, None, {}, [("uvqvel", OUTRO)], 6, 10),
}
ROTEIRO = "".join(f'IF\n  CheckStat(Myself,{n},ARMORCLASS)\n  !Global("UVQCA","LOCALS",{n + 50})\nTHEN\n  RESPONSE #100\n    SetGlobal("UVQCA","LOCALS",{n + 50})\n    Continue()\nEND\n\n' for n in range(-6, 13))


def velha(d):
    """a magia como era: cabecalho e efeitos em quem lanca (menos a frase na tela, que ja ia para o alvo)"""
    b = bytearray(d)
    o, n, f = struct.unpack_from("<IHI", d, 0x64)
    for h in range(o, o + 40 * n, 40):
        b[h + 0xC] = 5
    for z in range(f, len(b), 48):
        b[z + 2] = 2 if c.op(b[z:z + 2]) == 139 else 1
    return bytes(b)


def compilar(copia):
    with tempfile.TemporaryDirectory() as t:
        (Path(t) / "uvqca.baf").write_text(ROTEIRO)
        x = subprocess.run(["./weidu", "--game", ".", "--no-exit-pause", "--noautoupdate", "--use-lang", "pt_BR", "--out", t, f"{t}/uvqca.baf"], capture_output=True, text=True, stdin=subprocess.DEVNULL, cwd=copia, timeout=120)
        ha = [y for y in Path(t).iterdir() if y.name.lower() == "uvqca.bcs"]
        if not ha:
            sys.exit("o roteiro nao compilou:\n" + (x.stdout + x.stderr)[-1500:])
        return ha[0].read_bytes()


def bicho(molde, nome, item, ficha):
    b = bytearray(q.bicho(molde, nome, {**DEZ, **ficha}, item=item))
    b[0x248:0x250] = b"UVQCA\0\0\0"
    if item:
        struct.pack_into("<H", b, struct.unpack_from("<I", b, 0x2BC)[0] + 10, 1)  # com 0 cargas o anel nao faz nada (29/12)
    return bytes(b)


def montar(l, molde):
    arq = {"uvqvel.spl": velha(l.ler(A, "spl"))}
    for i, (de, para, ficha, *_) in enumerate(CASOS.values()):
        arq[f"uvq{i:02}a.cre"], arq[f"uvq{i:02}b.cre"] = bicho(molde, f"uvq{i:02}a", de, {}), bicho(molde, f"uvq{i:02}b", para, ficha)
    return arq


def fases():
    """todos nascem, os que lancam agem ao mesmo tempo (o gesto leva quase uma rodada; com 20 s, uma caiu junto com o save e a CA ainda era a velha) e um save no fim"""
    nasce = [E(f'ActionOverride(Player1,CreateCreature("uvq{i:02}{x}",[{880 + 110 * (i % 5) + 45 * (x == "b")}.{480 + 70 * (i // 5)}],0))') for i in range(len(CASOS)) for x in "ab"]
    out = [(800, "uvLog('comeca')")] + [(300, " ".join(nasce[i:i + 9])) for i in range(0, len(nasce), 9)] + [(2500, "uvLog('criados')")]
    for i, (de, _, _, acoes, *_) in enumerate(CASOS.values()):
        for m, quem in acoes:
            alvo = f'"uvq{i:02}b"' if quem == OUTRO else SI
            out.append((60, E(f'ActionOverride("uvq{i:02}a",{f"UseItem({chr(34)}{de[0]}{chr(34)},{alvo})" if m == "item" else f"ForceSpellRES({chr(34)}{m}{chr(34)},{alvo})"})')))
    return out + [(30000, "uvLog('lancado')"), (3000, E("SaveGame(1)")), (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def ca(f):
    """a CA que o roteiro leu, guardada na variavel local (efeito 187); None = nao leu"""
    o, n = struct.unpack_from("<II", f, 0x2C4)
    for z in range(o, o + 264 * n, 264):
        if struct.unpack_from("<I", f, z + 8)[0] == 187 and b"UVQCA" in f[z:z + 264].upper():
            return struct.unpack_from("<i", f, z + 0x14)[0] - 50
    return None


def julgar(vivos):
    """[(certo?, texto)]"""
    out = []
    for i, (nome, (*_, de, para)) in enumerate(CASOS.items()):
        a, b = (vivos.get(f"uvq{i:02}{x}") for x in "ab")
        tem = tuple(ca(f) if f else None for f in (a, b))
        out.append((None if None in tem else tem == (de, para), f"{nome}: quem lanca CA {tem[0]}, alvo CA {tem[1]}; a regra da {de} e {para}"))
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
    l = Leitor(a.copia)
    if fs := c.armadura(l):
        print(f"a copia nao tem a Armadura do 2290: {fs[0]}")
        return 2
    if not a.so_comparar:
        base, over = a.destino / "base", a.copia / "override"
        shutil.rmtree(a.destino, ignore_errors=True)
        shutil.copytree(q.p.BASE, base)
        gam = q.v.gam_de(base)
        gam.write_bytes(q.mm.forte(gam.read_bytes()))
        arq = montar(l, q.mm.alvo(q.mm.gm.Leitor(a.copia), "a")) | {"UVQCA.bcs": compilar(a.copia)}
        ha = {x.name.lower() for x in over.iterdir()}
        if ruim := [n for n in arq if n.lower() in ha]:
            sys.exit(f"outra prova esta usando esta copia: {ruim[:3]}")
        try:
            for n, b in arq.items():
                (over / n).write_bytes(b)
            for y in q.p.rodar(a.copia, a.destino, {"arm": fases()}, {"arm": "log:UVREF.criados foto:antes log:UVREF.lancado foto:depois log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim"}, base=base, juntos=1)["arm"]:
                if y.startswith(("ERRO", "nao")):
                    print(y)
        finally:
            for n in arq:
                (over / n).unlink(missing_ok=True)
    ss = q.dos_saves(a.destino / "arm")
    if len(ss) != 1:
        print(f"SEM PROVA: {len(ss)} saves de 1")
        return 2
    fim = julgar(ss[0])
    for ok, texto in fim:
        print(f"{'SEM PROVA' if ok is None else 'certo' if ok else 'ERRADO':9} {texto}")
    print(f"{sum(ok is True for ok, _ in fim)} certas, {sum(ok is False for ok, _ in fim)} erradas, {sum(ok is None for ok, _ in fim)} sem prova")
    return 2 if any(ok is None for ok, _ in fim) else int(any(ok is False for ok, _ in fim))


if __name__ == "__main__":
    sys.exit(main())
