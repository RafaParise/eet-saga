#!/usr/bin/env python3
"""quem_recebe_conversa.py - P302: com quem cada pessoa da saga vai falar quando e ELA que puxa a conversa. So le o jogo, ~10 s.

Olha toda acao de comecar conversa (Dialogue, StartDialogueNoSet, PlayerDialogue...) dos roteiros compilados e separa pelo alvo:
  protagonista   Player1 ou Protagonist
  qualquer       [PC], o mais proximo, quem foi visto por ultimo: para em qualquer um da equipe. E o que o P302 muda
  outro          pessoa certa pelo nome, ela mesma, quem falou por ultimo (LastTalkedToBy: resposta a clique): ficam
Uso: python3 quem_recebe_conversa.py JOGO [--lista | --json]      saida 0 = nenhum "qualquer"; 1 = ha
"""
import collections
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402

FALA = {8, 137, 139, 198, 265, 266, 267, 293, 294, 334}
OB = re.compile(r'OB\n(-?\d+(?: -?\d+)*) (?:\[[^\]]*\] ?)?"([^"]*)"(?: ?-?\d+)*\s*OB')
AC = re.compile(r"AC\n(\d+)(.*?)AC\n", re.S)
VISTO = {18}  # LastSeenBy: quem o roteiro acabou de ver
PERTO = {14, 12, *range(29, 70), 50}  # o mais proximo, de qualquer forma


def alvo(numeros, nome, membros=()):
    """classe do objeto compilado: EA, geral, raca, classe, especifico, sexo, alinhamento, ate 5 identificadores"""
    ea, ids = numeros[0], {x for x in numeros[7:12] if x} if len(numeros) >= 12 else {x for x in numeros[-5:] if x}
    if ids & {21, 27}:
        return "protagonista"
    if nome:
        return "outro"
    if ids & VISTO or ids & PERTO or (not ids and ea in (2, 3, 4, 30)):  # PC, FAMILIAR/ALLY, CONTROLLED, GOODCUTOFF
        return "qualquer"
    return "outro"


def conversas(d):
    """[(acao, quem fala ou '', classe do alvo, numeros, nome)] de um roteiro compilado"""
    out = []
    for m in AC.finditer(d):
        if int(m[1]) in FALA:
            o = [([int(x) for x in a.split()], n) for a, n in OB.findall(m[2])]
            if len(o) >= 2:
                out.append((int(m[1]), o[0][1], alvo(*o[1]), o[1][0], o[1][1]))
    return out


def levantar(l):
    r = {}
    for n in l.nomes("bcs"):
        c = conversas((l.ler(n, "bcs") or b"").decode("latin-1"))
        if c:
            r[n] = c
    return r


def main(argv):
    r = levantar(Leitor(Path(argv[0])))
    q = {n: [x for x in c if x[2] == "qualquer"] for n, c in r.items()}
    q = {n: c for n, c in sorted(q.items()) if c}
    if "--json" in argv:
        print(json.dumps(r))
    elif "--lista" in argv:
        for n, c in q.items():
            print(n, sorted({(a, quem, tuple(x), nome) for a, quem, _, x, nome in c}))
    conta = collections.Counter(x[2] for c in r.values() for x in c)
    print(f"{len(r)} roteiros puxam conversa, {sum(conta.values())} vezes: {dict(conta)}; {len(q)} roteiros param em qualquer um", file=sys.stderr if "--json" in argv else sys.stdout)
    return 1 if q else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
