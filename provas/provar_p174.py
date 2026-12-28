#!/usr/bin/env python3
"""provar_p174.py - P174, numa COPIA: os roteiros do consertos_p174.tph em partida, com o roteiro velho e com o consertado (univo-core, 26/12/2026)

SOSIA    16 atacantes de prova contra 16 sosias de verdade (gorion3 e tethto3, so com nome proprio e 1 de vida): o primeiro golpe que acerta mata. Velho: do morto nasce um sosia novo, com a vida cheia.
         Golpe que erra tambem conta como ataque e transforma um sosia VIVO, e isso e certo: por isso sobra de uns poucos nos consertados. 4 com 400 de vida sao o controle: transformam nos dois.
ZUMBI    36 zumbis da fazenda, de verdade, 12 mortos por ordem do jogo, 12 por golpe, 12 por magia na mesma hora: a conta ZombiesDead tem de ser a dos que morreram (o save do fim diz quem sobrou).
FALA     um vizinho com o shoutdlg e uma conversa de prova, livre e enfeiticado. Livre fala nos dois; enfeiticado so pode falar com o roteiro velho.
Uso: python3 provar_p174.py COPIA DESTINO --novos PASTA_COM_OS_BCS [--partes szle] [--so-comparar]     2 partidas por parte, uma por vez.
Saida 0 = o consertado faz o certo E o velho erra nos sosias; 1 = diferente; 2 = falta prova.
"""
import argparse
import struct
import sys
from pathlib import Path

import provar_colchetes as fala
import provar_talentos as t

p, v, mm, r, E, pr = t.p, t.v, t.mm, t.r, t.E, t.pr
ROTEIROS = ("zombiew", "gdchange", "ldchange", "shoutdlg")
FALAM = {"livre": (), "preso": ((5, 0, 3),)}  # o mesmo vizinho com o shoutdlg, sem e com encanto na ficha
SOSIAS = [(f"uvs{i:02d}", ("gorion3", "tethto3")[i % 2], 1 if i < 16 else 400) for i in range(20)]
POR_JEITO = 12
ZUMBIS = [(f"uvz{i:02d}", ("ordem", "golpe", "magia")[i // POR_JEITO]) for i in range(3 * POR_JEITO)]
SOBRA = 5  # erros de golpe que transformam um sosia ainda vivo; com acerto quase certo, 16 pares dao 1 ou 2


def renomeado(cre, nome, vida):
    b = bytearray(cre)
    b[0x280:0x2A0] = nome.encode().ljust(32, b"\0")
    struct.pack_into("<HH", b, 0x24, vida, max(vida, struct.unpack_from("<H", b, 0x26)[0]))
    return bytes(b)


def gente(ler, molde):
    """({arquivo: bytes}, [criar])"""
    arq, cria = {"uvzfogo.spl": pr.magia([(12, 100, 8 << 16, 1, 0, 0)])}, []
    alvos = [(n, renomeado(ler(m), n, vida)) for n, m, vida in SOSIAS] + [(n, renomeado(ler("zombiew"), n, 16)) for n, _ in ZUMBIS]
    bate = {n for n, *_ in SOSIAS} | {n for n, z in ZUMBIS if z == "golpe"}
    for i, (n, b) in enumerate(alvos):
        x, y = 1030 + 110 * (i % 4), 480 + 45 * (i // 4)
        arq[f"{n}.cre"] = b
        cria.append(E(f'ActionOverride(Player1,CreateCreature("{n}",[{x + 34}.{y}],0))'))
        if n in bate:
            arq[f"{n}a.cre"] = t.bicho(molde, f"{n}a", (*t.IMORTAL, *t.ACERTA), {0x52: 236}, [(t.ARMA1, t.ESPADA)])
            cria.append(E(f'ActionOverride(Player1,CreateCreature("{n}a",[{x}.{y}],0))'))
    for z, efs in FALAM.items():
        b = bytearray(t.bicho(molde, f"uv{z}", (*t.IMORTAL, *efs), {0x271: 1, 0x272: 1}))
        b[0x248:0x250], b[0x2CC:0x2D4] = b"SHOUTDLG", fala.QUEM.upper().encode().ljust(8, b"\0")
        arq[f"uv{z}.cre"] = bytes(b)
    return arq | {fala.QUEM + ".dlg": fala.conversa()}, cria


def so(arq, cria, letra):
    """a parte dos sosias (uvs) ou a dos zumbis (uvz): juntas, os duplicadores atrapalham os zumbis"""
    if letra in "le":
        quem = "uvlivre" if letra == "l" else "uvpreso"
        return {n: b for n, b in arq.items() if n in (quem + ".cre", fala.QUEM + ".dlg")}, [E(f'ActionOverride(Player1,CreateCreatureObjectOffset("{quem}",Myself,[40.30]))')]
    return {n: b for n, b in arq.items() if n.startswith(("uvs" if letra == "s" else "uvz"))}, [z for z in cria if f'"uv{letra}' in z]


def fases(cria, parte):
    junto = lambda xs, ms: [(ms, " ".join(xs[i:i + 12])) for i in range(0, len(xs), 12)]  # noqa: E731
    bate = lambda ns: junto([E(f'ActionOverride("{n}a",Attack("{n}"))') for n in ns], 250)  # noqa: E731
    zs = {j: [n for n, y in ZUMBIS if y == j] for j in ("ordem", "golpe", "magia")}
    conta = lambda q: f"uvLog('zumbis {q} ' .. uvLe('ZombiesDead'))"  # noqa: E731
    out = [(800, "uvLog('comeca')"), *junto(cria, 250), (2500, "uvLog('criados')"), (300, conta("antes"))]
    if parte in "le":
        return out + [(6000, "uvLog('falou ' .. ((worldNPCDialogText and #worldNPCDialogText > 0) and 1 or 0))"), (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]
    if parte == "s":
        return out + [*bate([n for n, *_ in SOSIAS]), (9000, "uvLog('bateram')"), (3000, E("SaveGame(1)")), (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]
    out += [(3000 if zs["ordem"] else 100, " ".join(E(f'ActionOverride("{n}",Kill(Myself))') for n in zs["ordem"])), (300, conta("ordem"))]
    out += [(3000 if zs["magia"] else 100, " ".join(E(f'ActionOverride("{n}",ApplySpellRES("UVZFOGO",Myself))') for n in zs["magia"])), (300, conta("magia"))]
    for _ in range(3):  # a ordem de atacar se perde em uma ou outra dupla
        out += [*bate(zs["golpe"]), (6000, "uvLog('bateram nos zumbis')")]
    return out + [(5000, "uvLog('assenta')"), (300, conta("golpe")), (3000, E("SaveGame(1)")), (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def medir(linhas, fichas):
    """{o que: numero}; fichas = as do save do fim"""
    out = {"zumbis " + x.split()[1]: int(float(x.split()[2])) for x in linhas if x.startswith("zumbis ")}
    # a conta de quem morreu: a ficha do save com o bit de morto
    nome = lambda f: v.c.txt(f[0x280:0x2A0]).lower()  # noqa: E731
    vivos = {nome(f) for f in fichas if not struct.unpack_from("<I", f, 0x20)[0] & 0x800}
    out["sosias novos"] = sum(f[0x272] == 106 and nome(f) in ("none", "") for f in fichas)
    out["atacantes"] = sum(n + "a" in vivos for n, *_ in SOSIAS)
    out["zumbis vivos"] = sum(n in vivos for n, _ in ZUMBIS)
    out["fichas"] = len(fichas)
    out["falou"] = next((int(x.split()[1]) for x in linhas if x.startswith("falou ")), None)
    return out


def julgar(m):
    """[(certo? ou None, texto)] de {(parte, velho ou novo): medida}"""
    out = []
    for (parte, c), z in m.items():
        if parte in "le":
            quer = int(parte == "l" or c == "velho")
            out.append((None if z["falou"] is None else z["falou"] == quer, f"vizinho {'livre' if parte == 'l' else 'enfeiticado'}, roteiro {c}: {'puxou conversa' if z['falou'] else 'calado'}"))
        elif not z["fichas"] or parte == "s" and z["atacantes"] != len(SOSIAS) or parte == "z" and "zumbis golpe" not in z:
            out.append((None, f"{c}: medida incompleta {z}"))
        elif parte == "s":
            n = z["sosias novos"]
            out.append((n >= 20 - SOBRA if c == "velho" else 4 <= n <= 4 + SOBRA, f"sosias, roteiro {c}: {n} novos; 16 levaram golpe fatal e 4 sao fortes (certo: os 4 e um ou outro golpe errado)"))
        else:
            conta, mortos = z["zumbis golpe"] - z["zumbis antes"], len(ZUMBIS) - z["zumbis vivos"]
            out.append((conta == mortos, f"zumbis, roteiro {c}: contou {conta}, morreram {mortos}; por jeito {[z['zumbis ' + q] for q in ('antes', 'ordem', 'magia', 'golpe')]}"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--novos", type=Path)
    ap.add_argument("--partes", default="szle", help="s = sosias, z = zumbis, l = fala livre, e = fala enfeiticado")
    ap.add_argument("--so-golpe", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    o.copia = o.copia.resolve()
    if o.so_golpe:
        ZUMBIS[:] = [(n, "golpe") for n, _ in ZUMBIS]
    if not o.copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    if not o.so_comparar:
        novos = {f"{n}.bcs": (o.novos / f"{n}.bcs").read_bytes() for n in ROTEIROS}
        ja = {x.name.lower() for x in (o.copia / "override").iterdir()}
        if ja & set(novos):
            sys.exit(f"esta copia ja tem {sorted(ja & set(novos))} no override: o caso velho nao seria o velho")
        x = mm.gm.Leitor(o.copia)
        arq, cria = gente(lambda n: x.ler(n, "cre"), mm.alvo(x, "a"))
        base = o.destino / "base"
        r.shutil.rmtree(base, ignore_errors=True)
        r.shutil.copytree(p.BASE, base)
        gam = v.gam_de(base)
        gam.write_bytes(mm.forte(gam.read_bytes()))
        for parte in o.partes:
            meu, crias = so(arq, cria, parte)
            for caso, mais in (("velho", {}), ("novo", novos)):
                nome = f"{parte}-{caso}"
                try:
                    for n, b in (meu | mais).items():
                        (o.copia / "override" / n).write_bytes(b)
                    z = p.rodar(o.copia, o.destino, {nome: fases(crias, parte)}, {nome: "log:UVREF.criados foto:antes log:UVREF.salvo[.] foto:fim" + (" saves:s0,0" if parte in "sz" else "") + " log:UVREF.fim"}, base=base, juntos=1)[nome]
                    (o.destino / f"{nome}.txt").write_text("\n".join(z))
                    print(*(f"{nome}: {y}" for y in z if y.startswith(("ERRO", "nao"))), sep="\n", end="")
                finally:
                    for n in meu | mais:
                        (o.copia / "override" / n).unlink(missing_ok=True)
    m = {}
    for parte in o.partes:
        for caso in ("velho", "novo"):
            nome = f"{parte}-{caso}"
            registro = o.destino / f"{nome}.txt"
            if not registro.is_file():
                print(f"SEM PROVA: não há {registro.name} em {registro.parent}")
                return 2
            ss = sorted((o.destino / nome).glob("s0/000000001-*"))
            m[parte, caso] = medir((o.destino / f"{nome}.txt").read_text().splitlines(), [f for _, f in r.vivos(ss[0])] if ss else [])
    js = julgar(m)
    print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'ERRO':9} {z}" for ok, z in js), sep="\n")
    return 2 if any(ok is None for ok, _ in js) else int(not all(ok for ok, _ in js))


if __name__ == "__main__":
    sys.exit(main())
