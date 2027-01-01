#!/usr/bin/env python3
"""consertos_guia.py JOGO - P391 e P154: confere o consertos_guia.tph (so le). Saida 1 se faltar.

  fichas: nenhuma resistencia abaixo de -100 (o byte tem sinal; acima de 127 vira negativo), fora das que o jogo quer assim
  textos: a duracao da Explosao Psionica e o salvamento do Prender a Alma dizem o que o arquivo faz
"""
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402

CAMPOS = ("fogo", "frio", "eletricidade", "ácido", "magia", "fogo mágico", "frio mágico", "corte", "esmagamento", "perfuração", "projétil")
FICA = {("41goleic", "fogo mágico"): "golem de gelo: -25 no Icewind Dale 2, vezes 5; o fogo comum dele tambem e negativo"}


def estouradas(nome, d):
    """[(campo, valor)] das resistencias abaixo de -100 que ninguem quis"""
    if d[:8] != b"CRE V1.0" or len(d) < 0x2D4:
        return []
    return [(c, v) for c, v in zip(CAMPOS, struct.unpack_from("<11b", d, 0x59)) if v < -100 and (nome, c) not in FICA]


def efeito(d, op):
    """(duracao, marca do salvamento, bonus) do 1o efeito op do feitico; None se nao ha"""
    o = struct.unpack_from("<I", d, 0x6A)[0]
    for p in range(o, len(d) - 47, 48):
        if struct.unpack_from("<H", d, p)[0] == op:
            return struct.unpack_from("<I", d, p + 14)[0], *struct.unpack_from("<Ii", d, p + 36)


def textos(psionica, t_psionica, alma, t_alma):
    """[o que o texto diz diferente do arquivo]; 45 = atordoar, 211 = aprisionar"""
    out = []
    seg, diz = efeito(psionica, 45)[0], re.search(r"por (\d+) rodadas", t_psionica)
    if not diz or int(diz[1]) * 6 != seg:
        out.append(f"spin974: atordoa {seg} s e o texto diz {diz[0] if diz else 'nada'}")
    _, marca, bonus = efeito(alma, 211)
    if marca == 4 and (f"Jogada de Salvamento: Morte com {bonus} anula" not in t_alma or "Não há jogada" in t_alma):
        out.append(f"spin788: salvamento contra Morte com {bonus}, e o texto nao diz")
    return out


def main(jogo):
    l, ruim = Leitor(Path(jogo)), []
    fichas = l.nomes("cre")
    for n in fichas:
        ruim += [f"{n}: {c} {v}" for c, v in estouradas(n, l.ler(n, "cre"))]
    p, a = l.ler("spin974", "spl"), l.ler("spin788", "spl")
    ruim += textos(p, l.txt(struct.unpack_from("<i", p, 0x50)[0]), a, l.txt(struct.unpack_from("<i", a, 0x50)[0]))
    print("\n".join(ruim + [f"{len(fichas)} fichas e 2 textos; {len(ruim)} errado(s)"]))
    return bool(ruim)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
