#!/usr/bin/env python3
"""conferir_passagens.py - o que atravessa de um jogo ao outro: o familiar de cada um (P229, P236; componente 1700) e o bau da viagem do Dragonspear (P234; 1710), o que se ganha
nos Icewind Dale (P50; 1750) e as anotacoes deles (P232; 1770). So le.

Uso: python3 ferramentas/conferir_passagens.py JOGO     saida 0 = tudo posto; 1 = falta algum; 2 = a pasta nao e um jogo
Confere o texto dentro dos roteiros prontos: quem invoca guarda QUAL familiar (192 blocos), a passagem usa isso, o roteiro de mundo de cada campanha cuida do dono
que saiu da equipe, e a AR0700 traz os quatro baus. Que funciona em partida: provar_trono.py, provar_captura.py, provar_dono_fora.py e provar_bau_sod.py (univo-core).
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402

BAUS = ("BD3000", "BD7100", "BD1000", "BD0103")


def mundos(campanhas):
    """roteiros de mundo do campaign.2da (a primeira coluna, como o 770 le), mais os tres fixos dele"""
    return {x[1].lower() for x in map(str.split, campanhas.splitlines()[3:]) if len(x) > 1} | {"baldur", "baldur25", "bdbaldur"}


def faltas(ler, tem, campanhas):
    f = []
    n = ler("k#famsum").upper().count(b"LOCALSUVFAMK")
    if n != 192:
        f.append(f"K#FAMSUM: {n} criaturas guardam qual familiar e, e nao 192")
    if b"LOCALSUVFAMK" not in ler("k#famrem").upper():
        f.append("K#FAMREM: a passagem ainda destroi o familiar")
    for m in sorted(mundos(campanhas)):
        if tem(m) and any(f"UVFORA{v}".encode() not in ler(m).upper() for v in range(1, 9)):
            f.append(f"{m}: nao cuida do familiar de quem saiu da equipe")
    d = ler("ar0700").upper()
    f += [f"AR0700: o bau da {b} nao vem" for b in BAUS if f"{b}*PLAYERCHEST00".encode() not in d]
    # 280 = DestroyAllFragileEquipment, que no motor da EE leva a mochila inteira; 263 = EraseJournalEntry
    for cod, o_que, onde in ((280, "destroi a mochila da equipe", ("id0000", "iw0000")), (263, "apaga anotacoes do diario", ("id1105", "id9603", "iw6300"))):
        f += [f"{a}: {o_que}, {n} vez(es)" for a in onde if (n := len(re.findall(rb"(?m)^%dOB" % cod, ler(a))))]
    return f


def main():
    jogo = Path(sys.argv[1])
    if not (jogo / "chitin.key").is_file():
        print(f"{jogo}: nao e pasta de jogo")
        return 2
    j = Leitor(jogo)
    ha = {x.lower() for x in j.nomes("bcs")}
    f = faltas(lambda n: j.ler(n, "bcs") if n in ha else b"", ha.__contains__, j.ler("campaign", "2da").decode("latin-1"))
    print(*f or ["familiar e bau atravessam em todas as passagens"], sep="\n")
    return int(bool(f))


if __name__ == "__main__":
    sys.exit(main())
