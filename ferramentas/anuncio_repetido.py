#!/usr/bin/env python3
"""anuncio_repetido.py - poder que a tabela da classe aplica em mais de um nivel e que escreve frase na tela: o jogador le "Ganhou Habilidade Passiva: Evasao" 42 vezes (so le, sem jogo, ~5 s)

Por que nao por foto: o provar_classes.py recarrega o jogo antes da foto do fim, e a recarga apaga o registro de mensagens; a foto sai vazia com ou sem o defeito (01/01/2027).
Controle: nas copias de antes do 151eefb (30/12) saem 6 (as seis classes com Evasao); depois dele, 0.
Uso: python3 ferramentas/anuncio_repetido.py COPIA
Saida 0 = nenhum; 1 = ha anuncio repetido; 2 = a copia nao tem poder repetido nenhum: nada foi medido
"""
import collections
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import classes_do_livro as cl  # noqa: E402

FRASE, LANCA = 139, (146, 148, 326)


def frases(l, nome, vistos=frozenset()):
    """{(feitico, numero do texto)} que este feitico escreve, ele mesmo ou os que ele lanca"""
    if nome in vistos:
        return set()
    try:
        b = l.ler(nome, "spl")
    except (KeyError, FileNotFoundError):
        b = None
    out = set()
    for e in cl.so_efeitos(b) if b else ():
        op = int.from_bytes(e[:2], "little")
        if op == FRASE:
            out.add((nome, struct.unpack_from("<i", e, 4)[0]))
        elif op in LANCA:
            out |= frases(l, e[20:28].split(b"\0")[0].decode("latin1").lower(), vistos | {nome})
    return out


def repetidos(texto):
    """{feitico: em quantos niveis a tabela o aplica}, so os de mais de um"""
    n = collections.Counter(x[3:].lower() for li in texto.splitlines()[3:] for x in li.split()[1:] if x[:3].upper() == "AP_")
    return {k: v for k, v in n.items() if v > 1}


def medir(l):
    """(quantos poderes repetidos, [(tabela, poder, niveis, feitico, texto)])"""
    total, ruins = 0, []
    for tab in sorted({x.lower() for x in l.nomes("2da")}):
        if tab.startswith("clab"):
            for poder, n in sorted(repetidos(l.ler(tab, "2da").decode("latin1")).items()):
                total += 1
                ruins += [(tab, poder, n, *f) for f in sorted(frases(l, poder))]
    return total, ruins


def main(argv=None):
    a = argv if argv is not None else sys.argv[1:]
    if len(a) != 1 or a[0].startswith("-"):
        sys.exit(__doc__)
    from lojas_itens import Leitor
    total, ruins = medir(Leitor(Path(a[0]).resolve()))
    for tab, poder, n, fei, txt in ruins:
        print(f"{tab}: {poder} em {n} niveis escreve o texto {txt} (em {fei})")
    print(f"{total} poderes repetidos pelas tabelas de classe, {len(ruins)} com frase na tela")
    return 2 if not total else int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main())
