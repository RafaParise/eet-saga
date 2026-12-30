#!/usr/bin/env python3
"""provar_encanto_fadas.py - P139, numa COPIA: com o encanto_das_fadas.tph, o druida de 7o ou mais resiste ao encanto das criaturas do bosque, e so a esse? (pc-linux, 26/12/2026)

  lancado   cada copia do encanto (UVFADA1 a 3) contra druida 6, 7 e 14, guerreiro/druida com o 2o nivel 6 e 7, e guerreiro 14; e o encanto do MAGO (SPWI316) contra o druida 14, que tem de pegar
  roteiro   duas Vaelasas inimigas, com o roteiro delas, uma diante de um druida 14 e outra de um guerreiro 14
Os alvos sao aliados, falham em toda jogada de protecao e nao tem resistencia a magia; quem lanca e inimigo (a copia 3 so atinge o outro lado). O save diz quem ficou com o efeito de encanto (5) e de que feitico.
Uso: python3 provar_encanto_fadas.py COPIA DESTINO [--so-comparar]      ~1 min por caso; instala os arquivos na copia e desfaz no fim
Saida 0 = como o livro; 1 = diferente; 2 = falta prova.
"""
import argparse
import struct
import sys
from pathlib import Path

import provar_contrafeiticos as c
import provar_talentos as t
import roteiro_consertado as rc

p, r, v, mm, E = c.p, c.r, c.v, c.mm, c.E
TPH = Path(__file__).with_name("encanto_das_fadas.tph")
DRUIDA, GUERREIRO, MISTO = 11, 2, 16
FADAS = ("UVFADA1", "UVFADA2", "UVFADA3")
ALVOS = [("druida 6", DRUIDA, 6, 1, True), ("druida 7", DRUIDA, 7, 1, False), ("druida 14", DRUIDA, 14, 1, False), ("guerreiro/druida 9/6", MISTO, 9, 6, True),
         ("guerreiro/druida 3/7", MISTO, 3, 7, False), ("guerreiro 14", GUERREIRO, 14, 1, True)]
LANCES = [(a, f) for f in FADAS for a in ALVOS] + [((*ALVOS[2][:4], True), "SPWI316")]
ROTEIRO = [(ALVOS[2], "UVFADA1"), (ALVOS[5], "UVFADA1")]
CASOS = {"lancado": LANCES, "roteiro": ROTEIRO}


def alvo(molde, nome, classe, n1, n2):
    f = {0x234: n1, 0x235: n2, 0x236: 1, 0x271: 1, 0x272: 1, 0x273: classe} | {0x54 + i: 30 for i in range(5)}  # humano e humanoide; 30 = nunca passa
    return t.bicho(molde, nome, ficha=f, vida=(900, 900), lado=4)


def fases(caso):
    n = len(CASOS[caso])
    lugar = (lambda i: (500 + 230 * (i % 7), 420 + 260 * (i // 7))) if caso == "lancado" else (lambda i: (500 + 1500 * i, 1000))
    l = "l" if caso == "lancado" else "r"
    cria = " ".join(E(f'ActionOverride(Player1,CreateCreature("uv{l}{q}{i}",[{lugar(i)[0] + dx}.{lugar(i)[1]}],0))') for i in range(n) for q, dx in (("a", 0), ("q", 80)))
    lanca = [(400, " ".join(E(f'ActionOverride("uvlq{i}",ReallyForceSpellRES("{f}","uvla{i}"))') for i, (_, f) in enumerate(LANCES)))] if caso == "lancado" else []
    return [(800, "uvLog('comeca')"), (400, cria), (1500, "uvLog('criados')"), *lanca, (7000 if lanca else 9000, "uvLog('lancado')"), (3000, E("SaveGame(1)")), (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def julgar(caso, fichas):
    """fichas = {nome: ficha do save}"""
    for i, ((diz, *_x, pega), f) in enumerate(CASOS[caso]):
        ficha = fichas.get(f"uv{caso[0]}a{i}")
        if ficha is None:
            yield None, f"{caso}, {f} em {diz}: o alvo nao esta no save"
            continue
        ficou = any(e[0] == 5 and e[10] == f for e in c.efeitos(ficha))
        yield ficou == pega, f"{caso}, {f} em {diz}: {'encantado' if ficou else 'livre'}, esperava {'encantado' if pega else 'livre'}"


def arquivos(copia):
    """{nome no override: bytes} do componente e das criaturas da prova"""
    inst = rc.consertar(copia, TPH, ("vaelasa", "hama", "nymph", "hgnymph"), outros=[f"{f.lower()}.spl" for f in FADAS] + ["splprot.2da", "vaelasa.cre"], juntos=("spwi316.spl", "sppr405.spl", "spin553.spl"))
    molde = mm.alvo(mm.gm.Leitor(copia), "a")
    out = {n if "." in n else f"{n}.bcs": b for n, (b, _t) in inst.items() if n not in ("hama", "nymph", "hgnymph", "vaelasa.cre")}
    for i, ((_d, k, a, b, _p), _f) in enumerate(LANCES):
        out |= {f"uvla{i}.cre": alvo(molde, f"uvla{i}", k, a, b), f"uvlq{i}.cre": t.bicho(molde, f"uvlq{i}", ficha={0x234: 20, 0x273: 1}, lado=255)}
    for i, ((_d, k, a, b, _p), _f) in enumerate(ROTEIRO):
        fada = bytearray(inst["vaelasa.cre"][0])
        fada[0x270], fada[0x280:0x2A0] = 255, f"uvrq{i}".encode().ljust(32, b"\0")
        struct.pack_into("<I", fada, 0x10, struct.unpack_from("<I", fada, 0x10)[0])
        out |= {f"uvra{i}.cre": alvo(molde, f"uvra{i}", k, a, b), f"uvrq{i}.cre": bytes(fada)}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    o.copia, o.destino = o.copia.resolve(), o.destino.resolve()
    if not o.copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    if not o.so_comparar:
        base = o.destino / "base"
        r.shutil.rmtree(o.destino, ignore_errors=True)
        r.shutil.copytree(p.BASE, base)
        gam = v.gam_de(base)
        gam.write_bytes(mm.forte(gam.read_bytes()))
        novos, ov = arquivos(o.copia), o.copia / "override"
        ha = {x.name.lower(): x for x in ov.iterdir()}
        antes = {n: ha[n].read_bytes() if n in ha else None for n in novos}
        try:
            for n, b in novos.items():
                ha.get(n, ov / n).write_bytes(b)
            passos = "log:UVREF.criados foto:criados log:UVREF.lancado foto:depois log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim"
            for caso in CASOS:
                for y in p.rodar(o.copia, o.destino, {caso: fases(caso)}, {caso: passos}, base=base, juntos=1)[caso]:
                    if y.startswith(("ERRO", "nao")):
                        print(f"{caso}: {y}", flush=True)
        finally:
            for n, b in antes.items():
                if b is None:
                    (ov / n).unlink(missing_ok=True)
                else:
                    ha[n].write_bytes(b)
    js = [z for caso in CASOS for z in julgar(caso, (c.saves(o.destino / caso) or [(0, {})])[-1][1])]
    print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'ERRO'} {z}" for ok, z in js), sep="\n")
    return 1 if any(ok is False for ok, _ in js) else 2 if any(ok is None for ok, _ in js) else 0


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
