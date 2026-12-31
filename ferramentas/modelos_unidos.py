#!/usr/bin/env python3
"""modelos_unidos.py - P393, componente 2760: os bonecos repetidos num numero so, os svirfneblin escuros prontos, e fora da lista o que nunca teve desenho.

  modelos_unidos.py montar JOGO PASTA   os 52 desenhos dos dois svirfneblin escuros, do Icewind Dale original (o jogo comprado: nao vao para o git)
  modelos_unidos.py conferir JOGO       so le; saida 0 = ninguem usa numero repetido, os nomes sairam da lista, os .ini velhos ficaram e os dois corpos terminados estao inteiros
Em partida: provar_modelos.py. A lista inteira e os motivos: modelos_repetidos.py JOGO e docs/modelos-motivos.json.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import modelos_repetidos as m  # noqa: E402
from chave_jogo import K  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

IWD = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/Icewind Dale Enhanced Edition"
BAM, INI = 1000, 0x802
JUNTOS = {0x5000 + 0x100 * c + 0x10 * s + r: 0x6000 + 0x100 * c + 0x10 * s + r for c in range(4) for s in (0, 1) for r in range(4) if (c, r) != (2, 3)} | {0x6407: 0x6401}
FORA = {"ELMINSTER_BLUE", "ELLESIME_WHITE", "GIANT_FIRE_2", "SOLAR_FALLEN", "DEVA_ASTRAL", "DEVA_ASTRAL_FALLEN", "DEVA_MOVANIC", "DEVA_MOVANIC_FALLEN", "INVISIBLE_LARGE", "DONOT_USE2"}
MDK2 = ("mdk2max", "mdk2kurt", "mdk2doc")


def desenhos(k):
    """{nome do arquivo: bytes} dos dois svirfneblin escuros"""
    return {f"{n.lower()}.bam": k.ler(n, t) for n, t in k.r if t == BAM and n.upper().startswith(("MSV3", "MSV4"))}


def fica_de_fora(nome, ha_mdk2):
    return nome.endswith("_LOW") or nome in FORA or nome.startswith("MDK2_") and not ha_mdk2


def sem_nomes(ids, ha_mdk2=True):
    """o animate.ids (bytes) sem as linhas que o componente tira"""
    return b"".join(x for x in ids.splitlines(True) if not (len(w := x.split()) > 1 and fica_de_fora(w[1].decode("latin1").upper(), ha_mdk2)))


def julgar(nomes, usa, ini, bam, originais, ha_mdk2):
    """nomes: {numero: nome}; usa: {numero: {(tipo, dono)}}; ini(numero) e bam(arquivo) devolvem o conteudo ou None -> [falhas]"""
    out = [f"0x{v:04x} ainda em uso: {t} {d}" for v in JUNTOS for t, d in sorted(usa.get(v, ()))]
    out += [f"{x} ainda na lista" for x in nomes.values() if fica_de_fora(x, ha_mdk2)]
    out += [f"falta o {n:04x}.ini: gravacao antiga ficaria sem corpo" for par in JUNTOS.items() for n in par if not ini(n)]
    out += [f"{n} nao e o do Icewind Dale original" for n, b in sorted(originais.items()) if bam(n) != b]
    return out + ([] if originais else ["o Icewind Dale original nao deu os desenhos"])


def conferir(jogo):
    l = Leitor(Path(jogo).resolve())
    nomes = m.ids(l)
    # quem usa: tambem pelo nome que ja saiu da lista, para achar tabela e tela que ainda o digam
    por_nome = {v: k for k, v in nomes.items()} | {nomes[n] + "_LOW": v for v, n in JUNTOS.items() if n in nomes and v < 0x6000} | {"ELMINSTER_BLUE": 0x6407}

    def ini(n):
        f = f"{n:04x}.ini"
        b = l.over[f].read_bytes() if f in l.over else l.jogo.conteudo(f[:4], INI)
        return b.decode("latin1") if b else None
    return julgar(nomes, m.quem_usa(l, por_nome), ini, lambda f: l.over[f].read_bytes() if f in l.over else None, desenhos(K(IWD)), any(c in l.nomes("cre") for c in MDK2))


def main(argv=None):
    a = sys.argv[1:] if argv is None else argv
    if len(a) == 3 and a[0] == "montar":
        fora = Path(a[2])
        fora.mkdir(parents=True, exist_ok=True)
        d = desenhos(K(IWD))
        if len(d) != 52 or not all(d.values()):
            print(f"o Icewind Dale original deu {len(d)} desenhos, e sao 52")
            return 2
        for n, b in d.items():
            (fora / n).write_bytes(b)
        print(f"{len(d)} desenhos em {fora}")
        return 0
    if len(a) == 2 and a[0] == "conferir":
        f = conferir(a[1])
        print(*f[:40], f"{len(f)} falta(s)", sep="\n")
        return int(bool(f))
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
