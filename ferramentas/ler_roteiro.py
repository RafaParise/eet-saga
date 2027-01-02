#!/usr/bin/env python3
"""ler_roteiro.py - descompila roteiro (.bcs) e conversa (.dlg) de um JOGO sem escrever nada nele (01/01/2027)

O WeiDU, mesmo so para ler, completa o dialogf.tlk quando ele tem menos textos que o dialog.tlk, e grava. Numa pasta feita de atalhos a gravacao atravessa o atalho: em 01/01 ela caiu na
_prova-tel-l20 (sobraram 2 textos no fim do feminino). Aqui a pasta de trabalho tem os .tlk COPIADOS e o resto em atalho; no fim, confere que os do jogo nao mudaram.
Uso: python3 ferramentas/ler_roteiro.py JOGO DESTINO BD6200.bcs BDIMOEN.dlg ...        (~10 s; DESTINO recebe .baf e .d)
Saida 0 = todos sairam; 1 = algum nao saiu; 3 = o jogo mudou enquanto se lia: avisar o dono da copia.
"""
import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

LINGUA = "pt_BR"
SAI = {".bcs": ".baf", ".bs": ".baf", ".dlg": ".d"}


def e_texto(p):
    """o que o WeiDU regrava mesmo so lendo: os textos e o weidu.conf (01/01/2027: a data dele mudou na _prova-zero, e a impressao digital da bateria com ela)"""
    return p.suffix.lower() == ".tlk" or p.name.lower() == "weidu.conf"


def copia(de, para):
    subprocess.run(["cp", "--reflink=auto", str(de.resolve()), str(para)], check=True)


def vista(jogo, onde):
    """onde/ com o jogo em atalhos, menos o que o WeiDU regrava, que e copia"""
    def espelha(de, para, fora=()):
        para.mkdir(parents=True, exist_ok=True)
        for x in de.iterdir():
            if x.name.lower() not in fora:
                copia(x, para / x.name) if e_texto(x) else (para / x.name).symlink_to(x.resolve())
    espelha(jogo, onde, ("lang",))
    (onde / "lang").mkdir()
    for x in (jogo / "lang").iterdir():
        if x.name != LINGUA:
            (onde / "lang" / x.name).symlink_to(x.resolve())
    espelha(jogo / "lang" / LINGUA, onde / "lang" / LINGUA)
    return onde


def marcas(jogo):
    return {p: (p.stat().st_size, p.stat().st_mtime_ns) for d in (jogo, jogo / "lang" / LINGUA) for p in d.iterdir() if p.is_file() and p.suffix.lower() != ".log"}


def ler(jogo, destino, nomes, weidu="weidu"):
    """(nomes que nao sairam, arquivos do jogo que mudaram)"""
    jogo, destino = Path(jogo).resolve(), Path(destino).resolve()
    destino.mkdir(parents=True, exist_ok=True)
    antes, falta = marcas(jogo), []
    tmp = Path(tempfile.mkdtemp(prefix="ler-roteiro-", dir=Path.home() / ".cache"))  # nao no /tmp: la e memoria
    try:
        v = vista(jogo, tmp / "jogo")
        for n in nomes:
            alvo = destino / (Path(n).stem + SAI[Path(n).suffix.lower()])
            alvo.unlink(missing_ok=True)
            # stdin fechado: sem isto um erro do WeiDU espera uma tecla e segura uma vaga de partida
            r = subprocess.run([weidu, "--game", ".", "--use-lang", LINGUA, "--noautoupdate", "--no-exit-pause", "--out", str(destino), n], cwd=v, stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace", timeout=180)
            if not alvo.exists():
                falta.append(f"{n}: {(r.stdout + r.stderr).strip().splitlines()[-1:] or ['sem mensagem']}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    depois = marcas(jogo)
    return falta, [str(p) for p in antes if depois.get(p) != antes[p]]


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("jogo", type=Path)
    a.add_argument("destino", type=Path)
    a.add_argument("nomes", nargs="+")
    o = a.parse_args(argv)
    if ruins := [n for n in o.nomes if Path(n).suffix.lower() not in SAI]:
        a.error(f"so .bcs, .bs e .dlg: {ruins}")
    falta, mudou = ler(o.jogo, o.destino, o.nomes)
    print(*(f"NAO SAIU {x}" for x in falta), *(f"O JOGO MUDOU: {x}" for x in mudou), f"{len(o.nomes) - len(falta)} de {len(o.nomes)} em {o.destino}", sep="\n")
    return 3 if mudou else int(bool(falta))


if __name__ == "__main__":
    sys.exit(main())
