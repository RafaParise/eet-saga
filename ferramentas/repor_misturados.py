#!/usr/bin/env python3
"""repor_misturados.py - P19: desfaz os textos meio ingles, meio portugues de uma copia em que corrigir_textos rodou ANTES de traduzir_local (01/01/2027).

O nome trocado dentro do ingles muda a impressao digital do paragrafo, e a traducao guardada nao o acha mais. A regra e geral: todo texto do IWD2 que tem
traducao guardada, mudou desde a origem e ainda tem ao menos um quarto das palavras so do ingles volta ao ingles de origem
(dialog.tlk.antes-traduzir-tlk). Depois, nesta ordem:
  traduzir_local.py COPIA aplicar; corrigir_textos.py COPIA --aplicar; corrigir_textos.py COPIA --conferir

  python3 ferramentas/repor_misturados.py COPIA [--aplicar | --desfazer] [--lista memoria/zero-textos-misturados.json]
--lista: avisa e recusa se algum numero da lista nao for achado pela regra. Saidas: 0 nada a repor, ou gravado; 1 ha o que repor (simulacao); 2 recusado.
"""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import consertar_tlk_eet as C  # noqa: E402
import corrigir_textos as K  # noqa: E402
import instalar_mods as I  # noqa: E402
import traduzir_local as T  # noqa: E402

SOBRA = 0.25  # abaixo disto e portugues com um nome proprio (mithril, gnoll) ou historia escrita a mao, que nao pode voltar ao texto da maquina
ORIGEM, COPIA = ".antes-traduzir-tlk", ".antes-repor-misturados"


def palavras(s):
    """as palavras de duas letras ou mais, e o possessivo ingles ("Belib's Ferramenta Múltipla" so se entrega por ele)"""
    return set(re.findall(r"[^\W\d_]{2,}|(?<=\w)'s\b", s.lower()))


def misturados(origem, atual, traducao, faixa=T.FAIXA):
    """os numeros cujo texto mudou desde a origem e ainda guarda ao menos SOBRA das palavras so do ingles; traducao(texto) devolve None se nao ha"""
    achados = []
    for i in faixa:
        if i >= len(origem) or i >= len(atual) or origem[i][1] == atual[i][1]:
            continue
        en, hoje = origem[i][1].decode("utf-8", "replace"), atual[i][1].decode("utf-8", "replace")
        pt = traducao(en)
        so_ingles = palavras(en) - palavras(pt or "")
        if pt and pt != en and so_ingles and len(so_ingles & palavras(hoje)) >= SOBRA * len(so_ingles):
            achados.append(i)
    return achados


def tradutor():
    cache = T.completar(T.ler_cache())
    curto = json.loads(T.NOMES.read_text(encoding="utf-8"))["nomes"]
    return lambda s: curto.get(s.strip()) or T.montar(s, cache)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("--lista", type=Path)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--aplicar", action="store_true")
    g.add_argument("--desfazer", action="store_true")
    a = ap.parse_args(argv)
    lang = a.copia / "lang/pt_BR"
    nomes = ("dialog.tlk", "dialogf.tlk")
    sufixo = COPIA if a.desfazer else ORIGEM
    falta = [n + s for n in nomes for s in ("", sufixo) if not (lang / (n + s)).is_file()]
    if falta:
        print("NAO da: falta", ", ".join(falta))
        return 2
    if (a.aplicar or a.desfazer) and I.weidu_na_base(K.onde_vigiar(a.copia)):
        print("NAO da: ha WeiDU aberto nesta base")
        return 2
    if a.desfazer:
        for n in nomes:
            shutil.copy2(lang / (n + COPIA), lang / n)
        print("desfeito")
        return 0
    traducao, planos = tradutor(), []
    for n in nomes:
        origem = C.ler(lang / (n + ORIGEM))[1]
        lingua, atual = C.ler(lang / n)
        # a fala curta que o conferidor da traducao ainda acusa ("Tempestade Vindoura festival?"): a palavra que sobrou e igual nas duas linguas
        curtos = {i for i in T.faltam_no_jogo(a.copia, atual, T.completar(T.ler_cache())) if i < len(origem) and origem[i][1] != atual[i][1]}
        achados = sorted({*misturados(origem, atual, traducao), *curtos})
        print(f"{n}: {len(achados)} misturados: {achados}")
        if a.lista and (fora := sorted(set(json.loads(a.lista.read_text())) - set(achados))):
            print(f"NAO da: {len(fora)} da lista que a regra nao acha em {n}: {fora}")
            return 2
        for i in achados:
            atual[i] = (atual[i][0], origem[i][1])
        planos.append((n, lingua, atual, achados))
    if not any(p[3] for p in planos):
        return 0
    if not a.aplicar:
        print("simulacao: nada gravado (use --aplicar)")
        return 1
    for n in nomes:  # a primeira copia e a boa: rodar de novo nao a troca
        if not (lang / (n + COPIA)).exists():
            shutil.copy2(lang / n, lang / (n + COPIA))
    for n, lingua, atual, achados in planos:
        if achados:
            C.gravar(lang / n, lingua, atual)
    print("gravado; agora traduzir_local aplicar e corrigir_textos --aplicar")
    return 0


if __name__ == "__main__":
    sys.exit(main())
