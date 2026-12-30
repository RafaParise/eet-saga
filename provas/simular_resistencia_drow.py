"""simular_resistencia_drow.py PASTA nivel... (PASTA = `git archive COMMIT ferramentas docs/...` da EET, congelada: a regua mudou no meio da conta em 30/12). So le. Compara: drow de hoje (50) contra drow pela regra do svirfneblin (20, +5 por nivel apos o 3o, ate 50), regua congelada em RAMO"""
import sys, copy
from pathlib import Path
R = Path(sys.argv[1]); sys.path.insert(0, str(R / "ferramentas"))
import equipe_de_racas as q
from concurrent.futures import ProcessPoolExecutor
JOGO = str(Path.home() / "Jogos/_prova-luth5")
def main():
    base = q.jr.ler_jogo(Path(JOGO)); a = lambda n: next(k for k in base if k.split(": ")[-1].lower() == n)
    G, D = a("gnomo das profundezas"), a("drow"); M, N = "resistência à magia", "resistência à magia por nível"
    for n in ("ogro", "meio-ogro", "ogro mago", "gnoll", "bugbear"): base[a(n)][1].update({"acerto pelo tamanho": -1, "armadura pelo tamanho": -1, "grande": 1})
    base[G][1].update({M: 20, N: 30}); op = {"hoje 50": (50, 0), "regra do svirfneblin": (20, 30)}; ns = list(map(int, sys.argv[2:])); C = q.e.CENARIOS; ts = []
    for d, dn in op.values():
        r = copy.deepcopy(base); r[D][1].update({M: d, N: dn, "experiência": 80}); ts += [(JOGO, c, n, r) for n in ns for c in C]
    with ProcessPoolExecutor(3) as p: s = list(p.map(q.um, ts))
    for i, o in enumerate(op):
        for j, n in enumerate(ns):
            x = i * len(ns) * len(C) + j * len(C); c = s[x:x + len(C)]; ob, _, com = q.resumo(c)
            pior = sorted((max(y[3][r][0] for y in c), r.split(": ")[-1]) for r in base)[:3]
            print(f"{R.name} | {o} | nivel {n} | menor sem: " + ", ".join(f"{r} {v:.1%}" for v, r in pior) + f" | com drow {com[D]:.1%}, com gnomo {com[G]:.1%} | OBRIGATORIAS {[z.split(': ')[-1] for z in ob]}")
if __name__ == "__main__": main()
