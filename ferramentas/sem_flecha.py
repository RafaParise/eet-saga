#!/usr/bin/env python3
"""sem_flecha.py JOGO | montar COPIA PASTA - P154, componente 2880: alguma criatura chamada por feitico ou item fica com 0 ataques por rodada? (~5 s; 01/01/2027)

Olha quem os feiticos e itens chamam (efeitos 67, 331, 410 e 411), pelo nome da ficha e pelas tabelas de sorteio. Ficha com 0 ataques e flecha, dardo ou virote so luta enquanto a municao dura.
Saida 0 = nenhuma; 1 = ha; 2 = nada lido. `montar` escreve PASTA/lista.tph, que o lib/sem_flecha.tph le: gera-se na hora, da copia, porque o 2750 e o 2870 trocam nomes (sai 0 com ou sem ficha na lista).
"""
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402

CHAMA = (67, 331, 410, 411)
MUNICAO = ("arow", "bolt", "bull", "dart")


def texto(b):
    return b.split(b"\0")[0].decode("latin1").lower()


def chamados(d):
    """o que um .spl ou .itm chama: nome de ficha ou de tabela"""
    o = struct.unpack_from("<I", d, 0x6A)[0]
    return {texto(d[p + 20:p + 28]) for p in range(o, len(d) - 47, 48) if struct.unpack_from("<H", d, p)[0] in CHAMA}


def parada(d):
    """a ficha luta so enquanto ha municao"""
    o, n = struct.unpack_from("<II", d, 0x2BC)
    return d[0x53] == 0 and any(texto(d[p:p + 8]).startswith(MUNICAO) for p in range(o, o + 20 * n, 20))


def fichas(l):
    quem = set().union(*(chamados(d) for e in ("spl", "itm") for n in l.nomes(e) if len(d := l.ler(n, e) or b"") >= 0x72))
    cres = set(l.nomes("cre"))
    for t in set(l.nomes("2da")):
        if t in quem or t.startswith(("monsum", "anisum")):
            quem |= {w.lower() for w in re.findall(r"[\w#!-]+", (l.ler(t, "2da") or b"").decode("latin1"))}
    return sorted(quem & cres)


def paradas(jogo):
    """(quantas fichas se chamam, as que param de lutar)"""
    l = Leitor(Path(jogo))
    todas = fichas(l)
    return len(todas), [n for n in todas if parada(l.ler(n, "cre"))]


def montar(jogo, pasta):
    n, ruim = paradas(jogo)
    if not n:
        print("PAROU: nenhuma ficha lida")
        return 2
    Path(pasta).mkdir(parents=True, exist_ok=True)
    (Path(pasta) / "lista.tph").write_text("// gerado por sem_flecha.py montar: nao editar\nACTION_DEFINE_ARRAY uv_sem_flecha BEGIN " + " ".join(f"~{x}~" for x in ruim) + " END\n")
    print(f"{n} fichas que se chamam; na lista: {len(ruim)}", *ruim)
    return 0


def main(*a):
    if len(a) == 3 and a[0] == "montar":
        return montar(*a[1:])
    if len(a) != 1:
        print(__doc__)
        return 2
    n, ruim = paradas(a[0])
    print(f"{n} fichas que se chamam; {len(ruim)} param de lutar sem municao", *ruim)
    return 2 if not n else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
