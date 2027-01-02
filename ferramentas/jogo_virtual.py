#!/usr/bin/env python3
"""jogo_virtual.py JOGO DESTINO COMPONENTE ARQ.tph [--ext spl,2da] - o jogo como ficaria com um componente a mais, para rodar os conferidores de leitura sem copiar o jogo (02/01/2027).

Instala o .tph com o WeiDU numa pasta so com os arquivos das extensoes pedidas (lidos do JOGO, que so e lido), duas vezes: a segunda tem de dar no mesmo. Depois monta DESTINO/_prova-virt:
atalhos para tudo do JOGO, com os arquivos mudados no lugar e o componente no WeiDU.log. Gasta uns 100 MB e menos de um minuto. NAO serve para jogar, nem para conferidor que escreve no jogo.
So vale para componente que nao le nem escreve fala (dialog.tlk) e nao precisa de arquivo de outra extensao.
Saida 0 = montado e a segunda vez igual; 1 = o WeiDU falhou ou a segunda vez mudou algo.
"""
import argparse
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
ABRE = {"data", "lang", "pt_br", "dlc", "movies"}  # o leitor varre data/ e nao segue pasta-atalho: sem isto os .bif somem e tudo "falta"


def atalhos(a, b):
    if a.is_dir() and a.name.lower() in ABRE:
        b.mkdir()
        for x in a.iterdir():
            atalhos(x, b / x.name)
    else:
        b.symlink_to(a.resolve())


def pasta_minima(t, arquivos, tph):
    """{nome.ext: bytes} numa pasta que o WeiDU aceita como jogo; o mesmo .tph nos componentes 0 e 1"""
    for p in ("override", "lang/pt_BR"):
        (t / p).mkdir(parents=True)
    (t / "lang/en_US").symlink_to("pt_BR")
    (t / "chitin.key").write_bytes(b"KEY V1  " + struct.pack("<IIII", 0, 0, 24, 24))
    (t / "lang/pt_BR/dialog.tlk").write_bytes(b"TLK V1  \0\0" + struct.pack("<II", 1, 44) + bytes(26))
    for n, b in arquivos.items():
        (t / "override" / n).write_bytes(b)
    (t / "m.tp2").write_text(f"BACKUP ~b~\nAUTHOR ~u~\nBEGIN ~a~\nINCLUDE ~{tph}~\nBEGIN ~b~\nINCLUDE ~{tph}~\n")
    (t / "WeiDU.log").touch()


def instala(t):
    """[override depois da 1a e da 2a vez], ou o fim do que o WeiDU disse"""
    fotos = []
    for n in "01":
        r = subprocess.run(["weidu", "m.tp2", "--no-exit-pause", "--noautoupdate", "--language", "0", "--use-lang", "pt_BR", "--force-install", n], cwd=t, capture_output=True, text=True, errors="replace", stdin=subprocess.DEVNULL)
        if r.returncode:
            return r.stdout[-1500:]
        fotos.append({p.name.lower(): p.read_bytes() for p in (t / "override").iterdir()})
    return fotos


def monta(jogo, v, antes, depois, componente):
    muda = {n: b for n, b in depois.items() if antes.get(n) != b}
    (v / "override").mkdir(parents=True)
    for p in jogo.iterdir():
        if p.name not in ("override", "WeiDU.log"):
            atalhos(p, v / p.name)
    for p in (jogo / "override").iterdir():
        if p.name.lower() not in muda:
            (v / "override" / p.name).symlink_to(p.resolve())
    for n, b in muda.items():
        (v / "override" / n).write_bytes(b)
    log = (jogo / "WeiDU.log").read_text(encoding="utf-8", errors="replace").rstrip("\n")
    (v / "WeiDU.log").write_text(f"{log}\n~UNIVO_EET/UNIVO_EET.TP2~ #0 #{componente} // jogo virtual\n", encoding="utf-8")
    return muda


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("componente", type=int)
    ap.add_argument("tph", type=Path)
    ap.add_argument("--ext", default="spl,2da")
    a = ap.parse_args(argv)
    from lojas_itens import Leitor
    jogo, t, v = a.jogo.resolve(), a.destino / "oficina", a.destino / "_prova-virt"
    for p in (t, v):  # so as duas pastas que este programa cria
        shutil.rmtree(p, ignore_errors=True)
    l = Leitor(jogo)
    antes = {f"{n}.{e}": b for e in a.ext.split(",") for n in l.nomes(e) if (b := l.ler(n, e))}
    pasta_minima(t, antes, a.tph.resolve())
    fotos = instala(t)
    if isinstance(fotos, str):
        print(fotos)
        return 1
    muda = monta(jogo, v, antes, fotos[0], a.componente)
    shutil.rmtree(t)
    print(f"{v}: {len(muda.keys() - antes.keys())} novo(s), {len(muda.keys() & antes.keys())} mudado(s); segunda vez {'igual' if fotos[0] == fotos[1] else 'DIFERENTE'}")
    return int(fotos[0] != fotos[1])


if __name__ == "__main__":
    sys.exit(main())
