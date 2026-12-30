#!/usr/bin/env python3
"""quem_da_feitico_fora_da_faixa.py - P317: alguem no jogo da a uma pessoa um feitico de mago ou de sacerdote com nivel que a lista do motor nao tem? (so le)

Visto em jogo (30/12): AddSpecialAbility com feitico de mago de nivel 0, ou de sacerdote de nivel 8, grava na ficha um nivel fora da tabela (65535, 7), e o jogo MORRE ao reabrir o save
(CGameSprite::AddKnownSpell). A lista de mago vai de 1 a 9 e a de sacerdote de 1 a 7. Na lista de natos, que e onde o EEKeeper grava, qualquer um serve.
Olha: GA_ das tabelas, efeito 147 (aprender) de feitico e item, AddSpecialAbility de roteiro e de conversa. O 171 vai para os natos e nao conta.
Uso: python3 quem_da_feitico_fora_da_faixa.py JOGO      Saida 0 = ninguem; 1 = lista quem
"""
import collections
import os
import re
import struct
import sys
from pathlib import Path


def fora_da_faixa(tipo, nivel):
    return tipo == 1 and not 1 <= nivel <= 9 or tipo == 2 and not 1 <= nivel <= 7


def procurar(l):
    """({feitico: (tipo, nivel)}, {feitico: {quem o da}})"""
    fora, dados = {}, collections.defaultdict(set)
    for n in l.nomes("spl"):
        d = l.ler(n, "spl")
        if len(d) >= 0x72 and fora_da_faixa(t := struct.unpack_from("<H", d, 0x1C)[0], v := struct.unpack_from("<I", d, 0x34)[0]):
            fora[n] = (t, v)

    def poe(r, quem):
        if r.lower() in fora:
            dados[r.lower()].add(quem)
    for n in l.nomes("2da"):
        for s in re.findall(r"\bGA_([\w#!\-]+)", l.ler(n, "2da").decode("latin1")):
            poe(s, f"{n}.2da")
    for tipo in ("spl", "itm"):
        for n in l.nomes(tipo):
            d = l.ler(n, tipo)
            for z in range(struct.unpack_from("<I", d, 0x6A)[0], len(d) - 47, 48) if len(d) >= 0x72 else ():
                if struct.unpack_from("<H", d, z)[0] == 147:
                    poe(d[z + 20:z + 28].split(b"\0")[0].decode("latin1"), f"{n}.{tipo}")
    for n in l.nomes("bcs"):
        for bloco in l.ler(n, "bcs").replace(b"\r", b"").split(b"AC\n")[1:]:
            if re.match(rb"279OB", bloco):
                for s in re.findall(rb'"([^"\n]+)"', bloco):
                    poe(s.decode("latin1"), f"{n}.bcs")
    for n in l.nomes("dlg"):
        for s in re.findall(rb'AddSpecialAbility\(\s*"([^"]+)"', l.ler(n, "dlg"), re.I):
            poe(s.decode("latin1"), f"{n}.dlg")
    return fora, dados


def main():
    sys.path.insert(0, os.environ.get("EET_FERRAMENTAS") or str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
    from lojas_itens import Leitor
    fora, dados = procurar(Leitor(sys.argv[1]))
    print(f"{len(fora)} feiticos de mago ou sacerdote fora da faixa; {len(dados)} dados a alguem pelo caminho que quebra o save")
    print(*(f"{s} {fora[s]}: {', '.join(sorted(q))}" for s, q in sorted(dados.items())), sep="\n", end="")
    return int(bool(dados))


if __name__ == "__main__":
    sys.exit(main())
