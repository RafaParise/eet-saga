#!/usr/bin/env python3
"""textos_tardios.py COPIA [--aplicar | --desfazer | --conferir] - leva a uma copia ja montada o que so mudou de TEXTO no projeto depois dela (02/01/2027), sem reinstalar componente.

Uma montagem nova nao precisa disto: ja nasce do fonte certo. Tres coisas:
  1 o fonte do mod dentro da copia (so os arquivos de FONTES; outro .tph diferente nao e texto e pede reinstalar)
  2 "patrulheiro" vira "mateiro" (e "patrulheira", "mateira") nos arquivos de tela (TELAS); o nome de variavel PATRULHEIRO fica
  3 as biografias da equipe (.bio) em characters; o numero delas no dialog.tlk quem acerta e o corrigir_textos.py, que se roda DEPOIS
Sem opcao so diz o que faria. O que muda e guardado antes em COPIA/univo_eet/backup/textos-tardios; rodar de novo nao muda nada.
Saida 0 = feito, ou nada a fazer no --conferir; 1 = --conferir achou texto velho; 2 = nao comecou.
"""
import re
import shutil
import sys
from pathlib import Path

MOD = Path(__file__).resolve().parent.parent / "mods/univo_eet"
FONTES = ("lib/armas_de_longe.tph", "lib/duplatela.lua", "lib/por_cima.tph", "lib/virtude.tph", "itens_da_equipe/textos.tra", "missoes-sem-diario.json")
TELAS = ("m_uvdupl.lua", "m_uvguia.lua", "m_uvapad.lua", "ui.menu")
GUARDA = "univo_eet/backup/textos-tardios"


def mateiro(b):
    return re.sub(rb"\b(P|p)atrulheir([oa])", lambda m: (b"Mateir" if m[1] == b"P" else b"mateir") + m[2], b)


def achar(pasta, nome):
    """o arquivo com qualquer grafia, ou None"""
    return next((p for p in pasta.iterdir() if p.name.lower() == nome.lower()), None) if pasta.is_dir() else None


def mudancas(copia, mod=MOD):
    """{arquivo da copia: bytes novos}, so os que mudam"""
    novo = {}
    bios = sorted((mod / "biografias").glob("*.bio"))
    for n in (*FONTES, *(f"biografias/{b.name}" for b in bios)):
        if (mod / n).is_file() and (copia / "univo_eet" / n).is_file():
            novo[copia / "univo_eet" / n] = (mod / n).read_bytes()
    for b in bios:
        if p := achar(copia / "characters", b.name):
            novo[p] = b.read_bytes()
    for n in TELAS:
        if p := achar(copia / "override", n):
            novo[p] = mateiro(p.read_bytes())
    return {p: b for p, b in novo.items() if p.read_bytes() != b}


def aplicar(copia, mod=MOD):
    muda, guarda = mudancas(copia, mod), copia / GUARDA
    for p, b in muda.items():
        velho = guarda / p.relative_to(copia)
        if not velho.exists():  # a primeira copia e a que vale
            velho.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, velho)
        p.write_bytes(b)
    return muda


def desfazer(copia):
    guarda = copia / GUARDA
    velhos = [p for p in guarda.rglob("*") if p.is_file()] if guarda.is_dir() else []
    for p in velhos:
        shutil.copy2(p, copia / p.relative_to(guarda))
    if velhos:
        shutil.rmtree(guarda)
    return velhos


def main(arg):
    opcao = [x for x in arg if x.startswith("--")]
    pasta = [x for x in arg if not x.startswith("--")]
    if len(pasta) != 1 or len(opcao) > 1 or set(opcao) - {"--aplicar", "--desfazer", "--conferir"}:
        print(__doc__)
        return 2
    c = Path(pasta[0]).resolve()
    if not (c / "WeiDU.log").is_file() or not (c / "univo_eet").is_dir():
        print(f"NAO da: {c} nao e um jogo montado com o univo_eet")
        return 2
    if opcao in (["--aplicar"], ["--desfazer"]) and not c.name.startswith("_prova-"):
        print("NAO da: so grava em copia _prova-*")
        return 2
    if opcao == ["--desfazer"]:
        print(f"{len(desfazer(c))} arquivos de volta")
        return 0
    muda = aplicar(c) if opcao == ["--aplicar"] else mudancas(c)
    for p in muda:
        print(" ", p.relative_to(c))
    print(f"{len(muda)} arquivos {'trocados' if opcao == ['--aplicar'] else 'com texto velho'}")
    return 1 if muda and opcao == ["--conferir"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
