#!/usr/bin/env python3
"""faixas_certas.py - nenhum efeito de feitico ou item com faixa de nivel que ninguem alcanca, e a Lanca de Alicornio e a nuvem do golem de ferro como devem ser (so le).

No efeito que nao rola dado, 0x1C e o nivel maximo do alvo (0 = sem limite) e 0x20 o minimo; com maximo menor que o minimo o motor recusa todo mundo (CGameEffect::CheckAdd).
Conserto: mods/univo_eet/lib/faixas_certas.tph.
Uso: python3 ferramentas/faixas_certas.py JOGO   (~10 s)   saida 0 = certo; 1 = ha efeito que nunca age, ou um dos dois fora do lugar
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402

DADO = {12, 17, 18, 67, 127, 146, 148, 151, 331, 333}  # nestes os dois campos sao os dados (3d6)
NUVEM = [(318, 0, 0), (13, 4, 0), (13, 6, 5), (12, 1, 10)]  # SPIN991.SPL do Icewind Dale 2 original (data/splspl.bif)


def efeitos(b, tipo):
    """[(opcode, maximo ou dados, minimo ou faces, salvamento)] na ordem do arquivo: os globais e os de cada habilidade"""
    if len(b) < 0x72:
        return []
    oa, na, oe, ig, ng = struct.unpack_from("<IHIHH", b, 0x64)
    onde, tam = [oe + 48 * (ig + i) for i in range(ng)], 0x38 if tipo == "itm" else 0x28
    for a in range(na):
        if oa + tam * (a + 1) <= len(b):
            q, i = struct.unpack_from("<HH", b, oa + tam * a + 0x1E)
            onde += [oe + 48 * (i + k) for k in range(q)]
    return [(struct.unpack_from("<H", b, o)[0], *struct.unpack_from("<iiI", b, o + 0x1C)) for o in onde if o + 48 <= len(b)]


def julgar(nome, tipo, efs):
    """[problema]"""
    ruim = [f"{nome}.{tipo}: o efeito {op} nunca age (nivel maximo {mx}, minimo {mn})" for op, mx, mn, _ in efs if op not in DADO and mx and mn > mx]
    if nome in ("iwpr216", "z0wand41"):
        ruim += [f"{nome}.{tipo}: o brilho (efeito {op}) nao fica sempre no alvo" for op, _, _, sv in efs if op in (0, 8) and sv]
    if nome == "iwin991" and [e[:3] for e in efs] != NUVEM:
        ruim.append(f"iwin991.spl: a nuvem do golem de ferro esta {[e[:3] for e in efs]}, devia ser {NUVEM}")
    return ruim


def main(jogo):
    l, ruim, lidos = Leitor(jogo), [], 0
    for tipo in ("spl", "itm"):
        for n in sorted(l.nomes(tipo)):
            efs = efeitos(l.ler(n, tipo) or b"", tipo)
            lidos += bool(efs)
            ruim += julgar(n, tipo, efs)
    print(*ruim, sep="\n", end="\n" if ruim else "")
    print(f"{lidos} feiticos e itens com efeito lidos: " + (f"{len(ruim)} problema(s)" if ruim else "certo"))
    return 1 if ruim or not lidos else 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
