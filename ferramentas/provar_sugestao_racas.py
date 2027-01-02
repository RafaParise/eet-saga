#!/usr/bin/env python3
"""provar_sugestao_racas.py - P191, numa COPIA: a Sugestao das quatro classes (UVJE05, UVMA02, UVOG01, UVSE02) respeita os 90% do elfo e os 30% do meio-elfo?

88 aliados que falham em toda jogada de protecao recebem a magia de um inimigo: por magia, 10 elfos, 10 meio-elfos e 2 humanos. O save diz quem ficou encantado (efeito 5).
E sorteio: em 40, os 90% dao 36 (de 30 a 40 aceitos) e os 30% dao 12 (de 3 a 22); os 8 humanos ficam todos. Antes de 31/12 nenhum resistia.
Uso: python3 ferramentas/provar_sugestao_racas.py COPIA DESTINO [--so-comparar]    ~1 min    Saida 0 = como o livro; 1 = diferente; 2 = falta prova
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(1, str(Path.home() / "Projetos/univo-core/entregas-eet"))
import provar_encanto_fadas as pe  # noqa: E402

p, t, mm, E, c = pe.p, pe.t, pe.mm, pe.E, pe.c
MAGIAS = ("UVJE05", "UVMA02", "UVOG01", "UVSE02")
HOJE = {}  # {nome da ficha: nome que o 2750 deixou nesta copia}: na zero as quatro viraram UVJE05 (01/01/2027)
POVO = [("elfo", 2)] * 10 + [("meio-elfo", 3)] * 10 + [("humano", 1)] * 2
GENTE = [(f"uvh{m}{i:02d}", povo, raca, magia) for m, magia in enumerate(MAGIAS) for i, (povo, raca) in enumerate(POVO)]
ACEITO = {"elfo": (30, 40), "meio-elfo": (3, 22), "humano": (0, 0)}  # quantos escapam


def fases():
    onde = lambda i: (460 + 125 * (i % 11), 420 + 110 * (i // 11))  # noqa: E731
    cria = [E(f'ActionOverride(Player1,CreateCreature("{n}",[{onde(i)[0]}.{onde(i)[1]}],0))') for i, (n, *_) in enumerate(GENTE)]
    cria += [E(f'ActionOverride(Player1,CreateCreature("uvhq{m}",[{460 + 300 * m}.1330],0))') for m in range(len(MAGIAS))]
    lanca = [E(f'ActionOverride("uvhq{MAGIAS.index(magia)}",ApplySpellRES("{HOJE.get(magia, magia)}","{n}"))') for n, _, _, magia in GENTE]
    junto = lambda xs: [(300, " ".join(xs[i:i + 12])) for i in range(0, len(xs), 12)]  # noqa: E731
    return [(800, "uvLog('comeca')"), *junto(cria), (2500, "uvLog('criados')"), *junto(lanca), (5000, "uvLog('lancado')"), (3000, E("SaveGame(1)")), (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def julgar(encantados, vivos):
    """[(certo? ou None, texto)]; encantados e vivos = nomes no save"""
    for povo, (menos, mais) in ACEITO.items():
        nomes = [n for n, q, *_ in GENTE if q == povo]
        falta = [n for n in nomes if n not in vivos]
        livres = sum(n not in encantados for n in nomes)
        yield (None, f"{povo}: {len(falta)} fora do save") if falta else (menos <= livres <= mais, f"{povo}: {livres} de {len(nomes)} escaparam, aceito de {menos} a {mais}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    o.copia = o.copia.resolve()
    if not o.copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    from enxuga import trocados
    troca = trocados(o.copia)
    HOJE.update({m: troca[m.lower()].upper() for m in MAGIAS if m.lower() in troca})
    if not o.so_comparar:
        molde = mm.alvo(mm.gm.Leitor(o.copia), "a")
        fixo = {0x234: 5, 0x235: 1, 0x236: 1, 0x271: 1, 0x273: 2} | {0x54 + i: 30 for i in range(5)}  # 30 = nunca passa
        arq = {f"{n}.cre": t.bicho(molde, n, ficha=fixo | {0x272: raca}, vida=(900, 900), lado=4) for n, _, raca, _ in GENTE}
        arq |= {f"uvhq{m}.cre": t.bicho(molde, f"uvhq{m}", ficha={0x234: 20, 0x273: 1}, lado=255) for m in range(len(MAGIAS))}
        base = o.destino / "base"
        pe.r.shutil.rmtree(base, ignore_errors=True)
        pe.r.shutil.copytree(p.BASE, base)
        gam = pe.v.gam_de(base)
        gam.write_bytes(mm.forte(gam.read_bytes()))
        for z in p.rodar(o.copia, o.destino, {"sugestao": fases()}, {"sugestao": "log:UVREF.lancado foto:lancado log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim"}, postos={o.copia / "override" / n: b for n, b in arq.items()},
                         base=base, juntos=1).values():
            print(*(y for y in z if y.startswith(("ERRO", "nao"))), sep="\n", end="")
    fichas = (c.saves(o.destino / "sugestao") or [(0, {})])[-1][1]
    js = list(julgar({n for n, _, _, m in GENTE if n in fichas and any(e[0] == 5 and e[10] == HOJE.get(m, m) for e in c.efeitos(fichas[n]))}, fichas))
    print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'ERRO':9} {z}" for ok, z in js), sep="\n")
    return 2 if any(ok is None for ok, _ in js) else int(not all(ok for ok, _ in js))


if __name__ == "__main__":
    sys.exit(main())
