#!/usr/bin/env python3
"""saque_dos_vales.py - que itens so existem no Icewind Dale 1 (ID*) e no 2 (IW*)? Gera lib/uvapaga.baf e lib/uvpagina1 e 2.2da: o que Mystra apaga quando o velho Luth morre (secao 12; P292; pc-linux, 27/12/2026)
So le o jogo. Segue os nomes a partir das areas: roteiros, conversas, gente, lojas e recipientes. Fica fora o que tambem se alcanca de qualquer outra area, porque nao se sabe de onde veio.
Uso: python3 saque_dos_vales.py [JOGO]      ~20 s
"""
import re
import struct
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

AQUI = Path(__file__).parent
sys.path.insert(0, str(Path.home() / "Projetos/eet-saga/ferramentas"))
from lojas_itens import Leitor  # noqa: E402

SEGUE = ("are", "bcs", "dlg", "cre", "sto", "itm")  # nao segue magia: item criado por magia some sozinho
COMPANHEIRO = re.compile(r"[jbp]$")
NOSSOS = re.compile(r"uv|idkeyr$|iwkeyr$")


CABECA = "// uvapaga.baf - feito por saque_dos_vales.py, nao editar: tira da equipe o que so existe no Vale da viagem apagada. Tres voltas do roteiro, para quem tem mais de um igual\n"
BLOCO = """IF
  GlobalGT("UVLUTHM","GLOBAL",3)
  GlobalLT("UVNI","LOCALS",3)
  Global("IWDEET_IWD{k}_COMPLETE","GLOBAL",1)
  PartyHasItem("{n}")
THEN
  RESPONSE #100
{tira}    Continue()
END

"""


def alcance(pasta, nomes, areas):
    """(itens, conversas e roteiros). O roteiro da area tem o nome dela: o de area alheia nao se segue, senao a cena da viagem leva a busca para o outro lado"""
    jogo, alheias = Leitor(pasta), nomes["are"] - areas
    visto, fila, itens = set(), [(a, "are") for a in areas], set()
    while fila:
        n, ext = fila.pop()
        if (n, ext) in visto:
            continue
        visto.add((n, ext))
        if ext == "dlg" and COMPANHEIRO.search(n):
            continue  # as conversas dos companheiros citam gente dos dois lados: a de Rasaad levava a Arundel
        d = (jogo.ler(n, ext) or b"").lower()
        for t in {x.decode() for x in re.findall(rb"(?<![a-z0-9#_\-$])[a-z0-9#_\-$]{3,8}(?![a-z0-9#_\-$])", d)}:
            for e in SEGUE[1:]:
                if t in nomes[e] and t not in alheias:
                    if e == "itm":
                        itens.add(t)
                    fila.append((t, e))
    return itens, {f"{n}.{e}" for n, e in visto if e in ("dlg", "bcs")}


def diario(d):
    """alguma resposta desta conversa escreve no diario?"""
    n, o = struct.unpack_from("<II", d, 0x10)
    return b"AddJournalEntry(" in d or any(struct.unpack_from("<I", d, o + 32 * i)[0] & 0x10 for i in range(n))


def main(argv=None):
    a = argv if argv is not None else sys.argv[1:]
    pasta = Path(a[0]) if a else Path.home() / "Jogos/_teste-limpo"
    jogo = Leitor(pasta)
    nomes = {e: {n.lower() for n in jogo.nomes(e)} for e in SEGUE}
    um, dois = ({n for n in nomes["are"] if re.fullmatch(p, n)} for p in (r"id\d{4}", r"iw\d{4}"))
    with ProcessPoolExecutor(3) as p:
        resto, *vales = p.map(alcance, [pasta] * 3, [nomes] * 3, [nomes["are"] - um - dois, um, dois])
    blocos = [CABECA]
    for k, areas, vale in ((1, um, vales[0]), (2, dois, vales[1])):
        # item dos dois Vales entra nas duas listas: apagada uma viagem, ele nao tem como ter vindo so da outra
        itens, escreve = (sorted(n for n in x - r if not NOSSOS.match(n)) for x, r in zip(vale, resto))
        blocos += [BLOCO.format(k=k, n=n, tira="".join(f'    ActionOverride(Player{v},DestroyItem("{n}"))\n' for v in range(1, 7))) for n in itens]
        # quem escreve no diario so de la: as paginas se leem na instalacao, porque o numero do texto muda de um jogo para outro
        escreve = [n for n in escreve if (n[-3:] == "dlg" and diario(jogo.ler(n[:-4], "dlg"))) or (n[-3:] == "bcs" and b"\n173OB" in jogo.ler(n[:-4], "bcs"))]
        (AQUI / f"lib/uvpagina{k}.2da").write_text("2DA V1.0\n*\n      ARQUIVO\n" + "".join(f"{i:<5} {n}\n" for i, n in enumerate(escreve)), encoding="ascii")
        print(f"Icewind Dale {k}: {len(areas)} areas, {len(itens)} itens so de la, {len(escreve)} conversas e roteiros que escrevem no diario")
    (AQUI / "lib/uvapaga.baf").write_text("".join(blocos), encoding="ascii")


if __name__ == "__main__":
    main()
