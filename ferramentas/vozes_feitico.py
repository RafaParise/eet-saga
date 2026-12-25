#!/usr/bin/env python3
"""vozes_feitico.py - as vozes de conjuracao da versao modificada do Rafael (105 sons classicos de 2004) no EET (P16).

Uso: python3 ferramentas/vozes_feitico.py JOGO [--aplicar | --desfazer | --conferir] [--fonte OVERRIDE]
Sem opcao mostra o que faria. A lista e memoria/VOZES-FEITICO-2004.sha256; so copia da fonte o arquivo que bate com ela. O que havia fica em JOGO/.vozes-antes.
Rodar por ULTIMO, depois de todo mod de som. Saida 0 = os 105 iguais; 1 = falta algum (simulacao e --conferir); 2 = fonte errada.
"""
import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
LISTA = RAIZ / "memoria" / "VOZES-FEITICO-2004.sha256"
FONTE = RAIZ / "Baldur's Gate Enhanced Edition" / "override"
GUARDA = ".vozes-antes"


def resumo(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def lista(texto):
    """{nome em minusculas: (nome, sha256)}"""
    return {p[1].strip().lower(): (p[1].strip(), p[0]) for p in (x.split(None, 1) for x in texto.splitlines()) if len(p) == 2}


def arquivos(pasta):
    return {p.name.lower(): p for p in Path(pasta).iterdir()}


def faltam(jogo, sons):
    tem = arquivos(jogo / "override")
    return [n for n, (_, h) in sons.items() if n not in tem or resumo(tem[n]) != h]


def aplicar(jogo, fonte, sons):
    origem, tem, guarda = arquivos(fonte), arquivos(jogo / "override"), jogo / GUARDA
    ruins = [n for n, (_, h) in sons.items() if n not in origem or resumo(origem[n]) != h]
    if ruins:
        raise SystemExit(f"a fonte nao tem {len(ruins)} dos sons da lista: {ruins[:5]}")
    guarda.mkdir(exist_ok=True)
    reg = guarda / "novos.json"
    novos = set(json.loads(reg.read_text())) if reg.is_file() else set()
    for n in faltam(jogo, sons):
        if n in tem:
            if n not in novos and not (guarda / tem[n].name).exists():
                shutil.copy2(tem[n], guarda / tem[n].name)
        else:
            novos.add(n)
    reg.write_text(json.dumps(sorted(novos)))
    for n in faltam(jogo, sons):
        shutil.copyfile(origem[n], tem.get(n, jogo / "override" / sons[n][0]))


def desfazer(jogo):
    guarda, tem = jogo / GUARDA, arquivos(jogo / "override")
    if not guarda.is_dir():
        return 0
    for n in json.loads((guarda / "novos.json").read_text()):
        if n in tem:
            tem[n].unlink()
    for p in guarda.iterdir():
        if p.name != "novos.json":
            shutil.copy2(p, jogo / "override" / p.name)
    shutil.rmtree(guarda)
    return 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--fonte", type=Path, default=FONTE)
    for o in ("--aplicar", "--desfazer", "--conferir"):
        ap.add_argument(o, action="store_true")
    a = ap.parse_args(argv)
    sons = lista(LISTA.read_text())
    if a.desfazer:
        print("voltou" if desfazer(a.jogo) else "nada a desfazer")
        return 0
    if a.aplicar:
        try:
            aplicar(a.jogo, a.fonte, sons)
        except SystemExit as e:
            print(e)
            return 2
    f = faltam(a.jogo, sons)
    print(f"{len(sons) - len(f)} de {len(sons)} sons iguais aos da versao dele")
    return int(bool(f))


if __name__ == "__main__":
    sys.exit(main())
