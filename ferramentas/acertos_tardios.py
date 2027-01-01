#!/usr/bin/env python3
"""acertos_tardios.py JOGO | montar COPIA PASTA - P138 e P139, componente 2890: todo poder nosso mostra figura que existe, e o kit do Montaron esta na thiefscl e na clastext? (so le; 01/01/2027)

Olha todo uv*.spl, tambem os que o jogador nao alcanca: o auditar_feiticos.py so cobra os que ele alcanca (17 de 65 na leva 21).
A terceira parte do 2890, a Vigilancia da Astrid, se confere no poderes_dos_seis.py. `montar` escreve PASTA/lista.tph, que o lib/acertos_tardios.tph le: gera-se na hora, da copia.
Saida 0 = certo; 1 = ha errado; 2 = nada lido.
"""
import functools
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conferir_componentes import tabela  # noqa: E402


def nome(b, o):
    return b[o:o + 8].split(b"\0")[0].decode("latin-1").lower()


def figuras(feiticos, existe):
    """{feitico: figura que nao existe}"""
    return {n: nome(b, 0x3A) for n, b in feiticos.items() if len(b) > 0x99 and struct.unpack_from("<H", b, 0x68)[0] and nome(b, 0x3A) and not existe(nome(b, 0x3A))}


def kit(kitlist, thiefscl, clastext):
    """o que falta ao UVMONT; [] tambem quando o kit nao esta no jogo"""
    k = [(n, x) for n, x in kitlist[1].items() if x[0].upper() == "UVMONT"]
    if not k:
        return []
    numero, (_, baixo, misto, texto, *_) = k[0]
    cols, out = [c.upper() for c in thiefscl[0]], []
    if cols.count("UVMONT") != 1:
        out.append(f"thiefscl.2da: {cols.count('UVMONT')} colunas do UVMONT")
    else:
        a, b = cols.index("FIGHTER_THIEF"), cols.index("UVMONT")
        out += [f"thiefscl.2da: {n} {x[b]}, o guerreiro e ladrao tem {x[a]}" for n, x in thiefscl[1].items() if x[a] != x[b]]
    linha = clastext[1].get("UVMONT")
    if not linha or linha[:5] != ["4", numero, baixo, texto, misto]:
        out.append(f"clastext.2da: UVMONT {linha and linha[:5]}, certo {['4', numero, baixo, texto, misto]}")
    return out


def main(argv=None):
    from lojas_itens import Leitor
    a = argv if argv is not None else sys.argv[1:]
    montar = len(a) == 3 and a[0] == "montar"
    if len(a) != 1 and not montar:
        print(__doc__)
        return 2
    l = Leitor(Path(a[1 if montar else 0]))
    fs = {n: l.ler(n, "spl") for n in sorted({n.lower() for n in l.nomes("spl")}) if n.startswith("uv")}
    if not fs:
        print("nenhum poder nosso neste jogo")
        return 2
    ha = functools.cache(lambda f: bool(l.ler(f, "bam")))
    sem = figuras(fs, ha)
    if montar:
        Path(a[2]).mkdir(parents=True, exist_ok=True)
        (Path(a[2]) / "lista.tph").write_text("// gerado por ferramentas/acertos_tardios.py montar: nao editar\n" + "".join(f"LAF uv_figura STR_VAR poder = ~{n}~ END\n" for n in sorted(sem)))
        print(f"{len(sem)} poderes com figura que o jogo nao tem")
        return 0
    t = lambda n: tabela(l.over[n + ".2da"].read_bytes() if n + ".2da" in l.over else l.ler(n, "2da"))  # noqa: E731
    falta = kit(t("kitlist"), t("thiefscl"), t("clastext"))
    print(*(f"{n}.spl: figura {f}, que o jogo nao tem" for n, f in sorted(sem.items())), *falta, f"{len(fs)} poderes nossos; {len(sem)} sem figura; {len(falta)} falta(s) no kit do Montaron", sep="\n")
    return int(bool(sem or falta))


if __name__ == "__main__":
    sys.exit(main())
