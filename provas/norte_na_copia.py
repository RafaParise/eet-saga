#!/usr/bin/env python3
"""norte_na_copia.py - P289: leva a uma COPIA de prova os roteiros novos do componente 1970 (itens do Norte), sem reinstalar nada (univo-core, 29/12/2026)
Compila com o WeiDU o trecho de cada roteiro no .tph que a copia instalou e no .tph de agora, e troca um pelo outro. O trecho antigo tem de aparecer inteiro e uma vez so; senao nada e gravado.
So serve quando a lista de itens e as frases nao mudaram (so roteiro). Na versao do Rafael quem poe e a leva, nunca este programa.
Uso: python3 norte_na_copia.py COPIA [--tph ARQ] [--aplicar | --desfazer]      Sem --aplicar so mostra. ~10 s
Saida 0 = a copia esta com os roteiros novos (ou, com --desfazer, com os antigos); 1 = falta aplicar; 2 = nao da
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)"
GUARDA = "univo-norte-antes"


def trechos(tph):
    """{roteiro: BAF} do .tph, e o resto dele"""
    achado = dict(re.findall(r"<<<<<<<< \.\.\./uvn-(\w+)\.baf\n(.*?)>>>>>>>>\n", tph, re.S))
    return achado, re.sub(r"<<<<<<<< .*?>>>>>>>>\n", "", tph, flags=re.S)


def compilar(copia, bafs):
    """{chave: miolo do BCS}, sem o SC da abertura e do fim"""
    with tempfile.TemporaryDirectory() as t:
        for k, b in bafs.items():
            Path(t, f"{k}.baf").write_text(b, encoding="utf-8")
        r = subprocess.run(["weidu", "--game", ".", "--use-lang", "pt_BR", "--noautoupdate", "--no-exit-pause", "--log", f"{t}/log", "--out", t, *(f"{t}/{k}.baf" for k in bafs)],
                           cwd=copia, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=100)
        saiu = {p.stem.lower(): p.read_bytes() for p in Path(t).iterdir() if p.suffix.lower() == ".bcs"}
        if r.returncode or set(saiu) != set(bafs):
            raise ValueError("o WeiDU nao compilou: " + r.stdout[-600:])
    return {k: miolo(b) for k, b in saiu.items()}


def miolo(bcs):
    m = re.fullmatch(rb"SC\r?\n(.*)SC\r?\n?", bcs, re.S)
    if not m:
        raise ValueError("roteiro com forma desconhecida")
    return m[1]


def trocar(bcs, velho, novo):
    """o roteiro com o trecho novo; ValueError se o antigo nao estiver inteiro e uma vez so"""
    if velho == novo or (bcs.count(novo) == 1 and not bcs.count(velho)):
        return bcs
    if bcs.count(velho) != 1:
        raise ValueError(f"o trecho antigo aparece {bcs.count(velho)} vezes")
    return bcs.replace(velho, novo)


def gravar(p, dados):
    t = p.with_name(p.name + ".novo")
    t.write_bytes(dados)
    os.replace(t, p)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("--tph", type=Path, default=EET / "mods/univo_eet/lib/itens_do_norte.tph")
    ap.add_argument("--aplicar", action="store_true")
    ap.add_argument("--desfazer", action="store_true")
    a = ap.parse_args(argv)
    copia = a.copia.resolve()
    if not copia.name.startswith("_prova"):
        print("so numa copia chamada _prova-*")
        return 2
    guarda, instalado = copia / GUARDA, copia / "univo_eet/lib/itens_do_norte.tph"
    if a.desfazer:
        for p in sorted(guarda.glob("*")):
            gravar(instalado if p.name == instalado.name else copia / "override" / p.name, p.read_bytes())
            p.unlink()
            print("voltou", p.name)
        return 0
    (velho, casca1), (novo, casca2) = (trechos(x.read_text(encoding="utf-8")) for x in (instalado, a.tph))
    if casca1 != casca2 or set(velho) != set(novo):
        print("mudou mais do que roteiro (itens ou frases): so reinstalando")
        return 2
    muda = [k for k in novo if novo[k] != velho[k]]
    if not muda:
        print("a copia ja tem os roteiros novos")
        return 0
    try:
        bcs = compilar(copia, {f"{q}{i}": t[k] for i, k in enumerate(muda) for q, t in (("v", velho), ("n", novo))})
        onde = {p.stem.lower(): p for p in (copia / "override").iterdir() if p.suffix.lower() == ".bcs" and p.stem.lower() in muda}
        feito = {k: trocar(onde[k].read_bytes(), bcs[f"v{i}"], bcs[f"n{i}"]) for i, k in enumerate(muda)}
    except (KeyError, ValueError) as e:
        print("nada gravado:", e)
        return 2
    print(f"{len(muda)} roteiros a trocar: {' '.join(sorted(muda))}")
    if not a.aplicar:
        print("simulacao: use --aplicar")
        return 1
    guarda.mkdir(exist_ok=True)
    for k, dados in feito.items():
        if not (guarda / onde[k].name).exists():
            (guarda / onde[k].name).write_bytes(onde[k].read_bytes())
        gravar(onde[k], dados)
    if not (guarda / instalado.name).exists():
        (guarda / instalado.name).write_bytes(instalado.read_bytes())
    gravar(instalado, a.tph.read_bytes())
    print("trocados; os antigos em", guarda)
    return 0


if __name__ == "__main__":
    sys.exit(main())
