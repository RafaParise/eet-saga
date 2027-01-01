#!/usr/bin/env python3
"""textos_em_utf8.py - os mods que convertem os próprios textos (HANDLE_CHARSETS) reinstalam sem perder nenhum (univo-core, 28/12/2026)

Por que existe: ao tirar o mod, o WeiDU devolve os .tra de origem com o nome em MAIÚSCULAS e o minúsculo some. No Linux são arquivos diferentes: na reinstalação
a conversão lê vazio. O banterpack parou a leva de 28/12 ("No translation provided for @600"); o bp-bgt-worldmap seguiu calado, com 0 falas.
O que faz: copia as pastas de texto, já em UTF-8, para MOD/texto-utf8, aponta os .tp2/.tpa/.tph para lá e desliga a conversão. O que o desinstalador devolver
cai na pasta velha, que ninguém mais lê. Rodar com o mod INSTALADO e certo, ANTES do weidu que vai reinstalar.
Uso: python3 textos_em_utf8.py JOGO [--mod NOME ...] [--aplicar | --desfazer]      sem opção: só diz o que faria
Saída 0 = pronto (ou já estava); 1 = texto vazio ou fora de UTF-8, nada mudado; 2 = mod que não existe
"""
import argparse
import re
import shutil
import sys
from pathlib import Path

MODS = {"banterpack": ("", ("english", "pt_br")), "bp-bgt-worldmap": ("language", ("english",))}  # mod: (a pasta das línguas, as que a saga usa: só elas foram convertidas)
NOVA, ANTES = "texto-utf8", ".antes-utf8"
CODIGO = {".tp2", ".tpa", ".tph", ".tpp"}


def textos(pasta):
    """os arquivos da língua, sem o que a conversão deixou (fl#utf8)"""
    return [f for f in sorted(pasta.rglob("*")) if f.is_file() and not f.name.lower().startswith("fl#utf8")]


def ruins(pastas):
    """o .tra que não serve de origem: vazio, ou fora de UTF-8"""
    out = [f"{p}: sem texto" for p in pastas if not any(f.suffix.lower() == ".tra" for f in textos(p))]
    for f in (f for p in pastas for f in textos(p) if f.suffix.lower() == ".tra"):
        b = f.read_bytes()
        try:
            b.decode("utf-8")
        except UnicodeDecodeError:
            out.append(f"{f}: fora de UTF-8")
        if not b.strip():
            out.append(f"{f}: vazio")
        if f.suffix != ".tra":
            out.append(f"{f}: nome em maiúsculas, o mod já foi tirado uma vez")
    return out


def trocar(texto, mod, pai, nomes):
    """o código do mod apontado para a pasta nova e sem a conversão"""
    if pai:
        texto = re.sub(rf"((?:{re.escape(mod)}|%MOD_FOLDER%)[/\\]){re.escape(pai)}(?=[/\\~\"])", rf"\g<1>{NOVA}", texto, flags=re.I)
    else:
        alvo = "|".join([*map(re.escape, nomes), "%LANGUAGE%", "%s"])
        texto = re.sub(rf"({re.escape(mod)})([/\\])(?=(?:{alvo})[/\\])", rf"\g<1>\g<2>{NOVA}\g<2>", texto, flags=re.I)
    return re.sub(r"(?ms)^([ \t]*)(LAF HANDLE_CHARSETS\b.*?^[ \t]*END\b)", r"\1ACTION_IF 0 BEGIN // textos_em_utf8.py: os textos ja estao em UTF-8\n\1\2\n\1END", texto)


def tratar(jogo, nome, aplicar):
    mod, (pai, usadas) = jogo / nome, MODS[nome]
    if (mod / NOVA).is_dir():
        print(f"{nome}: já está")
        return 0
    pastas = [mod / pai / x for x in usadas]
    if ruim := ruins(pastas):
        print(*ruim[:10], f"{nome}: {len(ruim)} problema(s), nada mudado", sep="\n")
        return 1
    muda = {}
    for f in (f for f in sorted(mod.rglob("*")) if f.suffix.lower() in CODIGO and "backup" not in f.relative_to(mod).as_posix().lower().split("/")):
        t = f.read_bytes().decode("latin-1")
        if (n := trocar(t, nome, pai, [p.name for p in pastas])) != t:
            muda[f] = n
    if not any("ACTION_IF 0 BEGIN // textos_em_utf8.py" in n for n in muda.values()):
        print(f"{nome}: não achei a conversão no código")
        return 1
    print(f"{nome}: {len(pastas)} línguas para {NOVA}, {len(muda)} arquivos de código" + ("" if aplicar else " (simulação)"))
    if aplicar:
        for p in pastas:
            for f in textos(p):
                d = mod / NOVA / p.name / f.relative_to(p)
                d.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, d)
        for f, n in muda.items():
            shutil.copy2(f, f"{f}{ANTES}")
            f.unlink()  # a cópia do jogo pode dividir o arquivo por atalho
            f.write_bytes(n.encode("latin-1"))
    return 0


def desfazer(jogo, nome):
    for a in sorted((jogo / nome).rglob(f"*{ANTES}")):
        a.replace(str(a)[:-len(ANTES)])
    shutil.rmtree(jogo / nome / NOVA, ignore_errors=True)
    print(f"{nome}: como antes")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--mod", nargs="+", choices=MODS, default=list(MODS))
    ap.add_argument("--aplicar", action="store_true")
    ap.add_argument("--desfazer", action="store_true")
    a = ap.parse_args(argv)
    if falta := [m for m in a.mod if not (a.jogo / m).is_dir()]:
        print("não existe na cópia:", *falta)
        return 2
    return max(desfazer(a.jogo, m) if a.desfazer else tratar(a.jogo, m, a.aplicar) for m in a.mod)


if __name__ == "__main__":
    sys.exit(main())
