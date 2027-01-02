#!/usr/bin/env python3
"""kits_saga.py - P95: todo kit de BG1, BG2, IWD1 e IWD2 esta na tabela do jogo e na lista da criacao? (so le; 24/12/2026)

Origem: a KITLIST.2DA de cada jogo original. Lista da criacao: as K_CLASSE_RACA.2DA, que apontam a linha do kit; exige as sete racas classicas.
O BG1 da pasta traz o Dragonspear (mesma tabela). Kit que o jogo original tambem nao oferece fica fora com o motivo em FORA.
Uso: python3 ferramentas/kits_saga.py JOGO [--jogos PASTA_COM_OS_ORIGINAIS]     saida 1 = kit que falta na tabela ou na criacao
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402
from magias_iwd2 import JogoIwd2  # noqa: E402
from origem_override import TIPOS, Jogo  # noqa: E402

PROJETO = Path(__file__).resolve().parent.parent
RACAS = {"h", "d", "e", "g", "he", "hl", "ho"}
ORIGINAIS = {"BG1": "Baldur's Gate Enhanced Edition", "BG2": "Baldur's Gate II Enhanced Edition", "IWD1": "Icewind Dale Enhanced Edition", "IWD2": "Icewind Dale 2"}
FORA = {"RESERVE": "linha vazia da tabela", "OHTYR_OLD": "sobra do original, trocada por OHTYR", "FAKIE": "sobra do original",
        "LATHANDER_X": "copia do LATHANDER, que ja esta na lista", "GRIZZLY_BEAR": "forma de urso do druida, nao e kit de escolher",
        "UVMONT": "kit pessoal do Montaron (2730), de uma pessoa so: fora da criacao de proposito"}
# nome na KITLIST do IWD2: o do jogo
IWD2 = {"CLERIC_ILMATER": "OHILMATER", "CLERIC_LATHANDER": "LATHANDER", "CLERIC_SELUNE": "OHSELUNE", "CLERIC_HELM": "HELM", "CLERIC_OGHMA": "OHOGHMA",
        "CLERIC_TEMPUS": "OHTEMPUS", "CLERIC_BANE": "OHBANE", "CLERIC_GODMASK": "OHMASK", "CLERIC_TALOS": "TALOS", "MONK_OLD_ORDER": "OLD_ORDER",
        "MONK_BROKEN_ONES": "BROKEN_ONES", "MONK_DARK_MOON": "DARK_MOON", "PALADIN_ILMATER": "PL_ILMATER", "PALADIN_HELM": "PL_HELM",
        "PALADIN_MYSTRA": "PL_MYSTRA", "WIZARD_EVOKER": "INVOKER"}


def linhas(texto):
    return [x.split() for x in texto.splitlines()[3:] if x.split()]


def kits_iwd2(texto):
    return [IWD2.get(x[0], x[0].removeprefix("WIZARD_")) for x in linhas(texto)]


def nas_listas(listas):
    """{linha do kit: {racas}} a partir de {k_classe_raca: texto}"""
    out = {}
    for nome, texto in listas.items():
        for x in linhas(texto):
            if len(x) > 1 and x[1].isdigit():
                out.setdefault(int(x[1]), set()).add(nome.split("_")[-1])
    return out


def faltas(origem, kitlist, listas):
    """[(kit, jogos de origem, o que falta)]"""
    linha, racas, de = {x[1].upper(): int(x[0]) for x in kitlist}, nas_listas(listas), {}
    for jogo, ks in origem.items():
        for k in ks:
            de.setdefault(k.upper(), []).append(jogo)
    for k in linha:
        de.setdefault(k, ["so na saga"])
    out = []
    for k, jogos in sorted(de.items()):
        if k in FORA:
            continue
        sem = RACAS - racas.get(linha.get(k, -1), set())
        if k not in linha:
            out.append((k, jogos, "fora da KITLIST"))
        elif sem:
            out.append((k, jogos, "fora da criacao: " + " ".join(sorted(sem))))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--jogos", type=Path, default=PROJETO)
    a = ap.parse_args(argv)
    origem = {}
    for j, pasta in ORIGINAIS.items():
        d = (JogoIwd2 if j == "IWD2" else Jogo)(a.jogos / pasta).conteudo("kitlist", TIPOS["2da"]).decode("latin-1")
        origem[j] = kits_iwd2(d) if j == "IWD2" else [x[1] for x in linhas(d) if len(x) > 1]
    l = Leitor(a.jogo)
    kitlist = [x for x in linhas(l.ler("kitlist", "2da").decode("latin-1")) if len(x) > 1]
    f = faltas(origem, kitlist, {n: l.ler(n, "2da").decode("latin-1") for n in l.nomes("2da") if n.startswith("k_")})
    print("; ".join(f"{j} {len(set(k.upper() for k in ks) - set(FORA))}" for j, ks in origem.items()) + f"; na saga {len({x[1].upper() for x in kitlist} - set(FORA))}; faltas {len(f)}")
    for x in f:
        print("  ", x)
    return int(bool(f))


if __name__ == "__main__":
    sys.exit(main())
