#!/usr/bin/env python3
"""provar_dano_do_tempo.py - P336, em partida: quanto dano uma magia tira DO COMECO AO FIM num alvo so, parado, que falha em toda salvaguarda (a conta do magias_que_valem.py nao enxerga quem fere por pulso ou por segundo).

Cada lote poe tres pares (quem lanca, nivel 20, aliado; alvo inimigo, imobilizado, 3000 de vida) longe um do outro no lugar aberto (BG5600), espera a magia acabar e salva; a perda e lida no save.
Controles: um alvo sem magia (perde 0) e o Glifo de um golpe so, a Lanca de Gelo (5d6: 5 a 30).
Uso: provar_dano_do_tempo.py COPIA DESTINO [--magias A B ... --segundos N] [--so-comparar]     ~5 min; --magias mede so essas (a mesma repetida = varios lancamentos), com os dois controles
Saida 0 = mediu tudo e os controles bateram; 1 = controle errado; 2 = falta prova.
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lugar_aberto as la  # noqa: E402
import provar_invocados as pi  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

q, E = pi.q, pi.E
VIDA, MAGO, CLERIGO = 3000, 1, 3
LUGAR = ((200, 250), (950, 200), (585, 800), (1000, 620))
# lote: (segundos, magias por lugar); "" = controle sem magia
LOTES = ((44, ("spwi435", "sppr528", "sppr422")), (68, ("spwi422", "spwi429", "sppr739", "")), (46, ("sppr517", "spwi911", "sppr717")), (48, ("spwi323", "sppr319", "sppr325")))
MEIO = 9  # no 1o lote, um save a mais aos 9 s: separa "um golpe so" de "fere enquanto dura"
CONTROLE = {"": (0, 0), "spwi323": (5, 30)}


def montar(molde):
    arq = {}
    for i, (_, ms) in enumerate(LOTES):
        for k, m in enumerate(ms):
            b = bytearray(q.bicho(molde, f"uvqt{i}{k}", {0x270: pi.INIMIGO, 0x234: 20, 0x273: 2}, efs=((185, 0, 2),)))
            struct.pack_into("<HH", b, 0x24, VIDA, VIDA)
            b[0x54:0x59] = bytes([40] * 5)
            arq[f"uvqt{i}{k}.cre"] = bytes(b)
            if m:
                b = bytearray(q.bicho(molde, f"uvqc{i}{k}", {0x270: pi.ALIADO, 0x234: 20, 0x273: CLERIGO if m.startswith("sppr") else MAGO}))
                struct.pack_into("<HH", b, 0x24, VIDA, VIDA)
                arq[f"uvqc{i}{k}.cre"] = bytes(b)
    return arq


def fases():
    s, f = E("SaveGame(1)"), [*la.fases("uvLog('area')")]
    for i, (seg, ms) in enumerate(LOTES):
        poe = " ".join(E(f'ActionOverride(Player1,CreateCreature("uvqt{i}{k}",[{x}.{y}],0))') + (" " + E(f'ActionOverride(Player1,CreateCreature("uvqc{i}{k}",[{x + 90}.{y}],0))') if m else "")
                       for k, (m, (x, y)) in enumerate(zip(ms, LUGAR)))
        f += [(2500, poe), (300, " ".join(E(f'ActionOverride("uvqc{i}{k}",ReallyForceSpellRES("{m}","uvqt{i}{k}"))') for k, m in enumerate(ms) if m))]
        if not i:
            f += [(MEIO * 1000, "uvLog('meio')"), (2500, s)]
        f += [(12000, f"uvLog('corre{i}x{j}.')") for j in range(-(-seg // 12))]
        f += [(2500, s), (500, f"uvLog('lote{i}')"), (1200, " ".join(E(f'ActionOverride("uvq{z}{i}{k}",DestroySelf())') for k, m in enumerate(ms) for z in ("t", "c") if m or z == "t"))]
    return f + [(800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def ler(pasta):
    """{alvo: [perda em cada save, na ordem do relogio]}"""
    saves = {struct.unpack_from("<I", q.v.gam_de(s).read_bytes(), 8)[0]: s for s in Path(pasta).glob("s*/000000001-*")}
    out = {}
    for t in sorted(saves):
        for n, (_, _, f) in pi.gente(saves[t])[0].items():
            if n.startswith("uvqt"):
                out.setdefault(n, []).append(VIDA - struct.unpack_from("<h", f, 0x24)[0])
    return out


def lotes_de(magias, seg):
    """tres por lote, com a Lanca de Gelo e o alvo sem magia de controle"""
    fila = [*magias, "spwi323"]
    return tuple((seg, (*fila[i:i + 3], *([""] if not i else []))) for i in range(0, len(fila), 3))


def main(argv=None):
    global LOTES
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--magias", nargs="+")
    ap.add_argument("--segundos", type=int, default=48)
    a = ap.parse_args(argv)
    a.copia = a.copia.resolve()
    if a.magias:
        LOTES = lotes_de(a.magias, a.segundos)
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
        arq = montar(q.mm.alvo(q.mm.gm.Leitor(a.copia), "a"))
        ha = {x.name.lower(): x for x in over.iterdir()}
        if ruim := [n for n in arq if n in ha]:
            sys.exit(f"outra prova esta usando esta copia: {ruim[:3]}")
        are = bytearray(l.ler("bg5600", "are"))
        are[0x14] &= 0xFE  # a area aberta proibe salvar: liberada so durante a prova
        velha = ha.get(pi.AREA)
        era = velha.read_bytes() if velha else None
        if velha:
            shutil.copy2(velha, a.destino / "bg5600.antes")
        try:
            for n, b in arq.items():
                (over / n).write_bytes(b)
            (velha or over / pi.AREA).write_bytes(are)
            vigia = la.VAZIA + " log:UVREF.meio foto:meio" + "".join("".join(f" log:UVREF.corre{i}x{j}[.]" for j in range(-(-LOTES[i][0] // 12))) + f" log:UVREF.lote{i}" + (" foto:lote1 saves:s0,3" if i == 1 else "") for i in range(len(LOTES))) + " log:UVREF.salvo[.] saves:s1,0 log:UVREF.fim"
            for y in q.p.rodar(a.copia, a.destino, {"dano": fases()}, {"dano": vigia}, base=base, juntos=1)["dano"]:
                if y.startswith(("ERRO", "nao")):
                    print(y)
        finally:
            for n in arq:
                (over / n).unlink(missing_ok=True)
            velha.write_bytes(era) if velha else (over / pi.AREA).unlink(missing_ok=True)
    d, falta, ruim = ler(a.destino / "dano"), 0, 0
    for i, (seg, ms) in enumerate(LOTES):
        for k, m in enumerate(ms):
            v = d.get(f"uvqt{i}{k}")
            falta += not v
            lo, hi = CONTROLE.get(m, (None, None))
            mau = bool(v) and lo is not None and not lo <= v[-1] <= hi
            ruim += mau
            print(f"{m or 'sem magia':10} {'SEM PROVA' if not v else 'CONTROLE ERRADO' if mau else 'medido'} {v}")
    return 2 if falta else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
