#!/usr/bin/env python3
"""weidu_leitura.py - ler o jogo pelo WeiDU sem esperar minutos: uma pasta de atalhos com os nomes que ele pede (univo-core, 26/12/2026)

O WeiDU procura TRIGGER.IDS; quando o nome no disco difere só na grafia (TRIGGER.ids, depois do grafia_override), ele relê a pasta inteira para achar cada arquivo. Com 55 mil nomes:
1,2 s por roteiro na cópia com a grafia antiga, mais de 110 s na candidata. Aqui o override é uma pasta de atalhos em MAIÚSCULAS, na RAM; o jogo não muda. Só para LER: nunca instalar por ela.
Uso no código:  with weidu_leitura.jogo(COPIA) as j: subprocess.run(["weidu", "--game", str(j), ...])
     python3 weidu_leitura.py conferir COPIA ROTEIRO...   o texto pela pasta de atalhos é igual ao pedido direto ao jogo? (o direto é lento: até 5 min)   saída 0 = igual; 1 = difere; 2 = o direto não acabou
"""
import contextlib
import os
import subprocess
import sys
import tempfile
from pathlib import Path

RAM = Path("/dev/shm")


@contextlib.contextmanager
def jogo(copia):
    """a pasta do jogo em atalhos; some ao sair"""
    copia = Path(copia).resolve()
    with tempfile.TemporaryDirectory(prefix="weidu-", dir=RAM if RAM.is_dir() else None) as t:
        t = Path(t)
        for x in copia.iterdir():
            if x.name.lower() not in ("override", "weidu.log"):
                (t / x.name).symlink_to(x)
        (t / "override").mkdir()
        for x in os.scandir(copia / "override"):
            with contextlib.suppress(FileExistsError):
                os.symlink(x.path, t / "override" / x.name.upper())
        yield t


def ler(pasta, recursos, limite=100):
    """{NOME.EXT: bytes} do que o WeiDU decompila de `recursos` (BCS, DLG...)"""
    with tempfile.TemporaryDirectory() as s:
        (Path(s) / "lang").symlink_to((Path(pasta) / "lang").resolve())
        subprocess.run(["weidu", "--game", str(pasta), "--use-lang", "en_US", "--no-exit-pause", "--noautoupdate", "--out", s, *recursos],
                       cwd=s, capture_output=True, stdin=subprocess.DEVNULL, timeout=limite)
        return {x.name.upper(): x.read_bytes() for x in Path(s).iterdir() if x.is_file() and x.suffix.lower() != ".debug"}


def main(a):
    if len(a) < 3 or a[0] != "conferir":
        print(__doc__)
        return 2
    recursos = [x if "." in x else f"{x}.bcs" for x in a[2:]]
    with jogo(a[1]) as j:
        rapido = ler(j, recursos)
    try:
        direto = ler(Path(a[1]).resolve(), recursos, 300)
    except subprocess.TimeoutExpired:
        print("SEM PROVA: o WeiDU direto no jogo não acabou em 5 min")
        return 2
    ruim = sorted(n for n in {*rapido, *direto} if rapido.get(n) != direto.get(n))
    print(f"{len(direto)} textos; diferentes: {ruim or 'nenhum'}")
    return int(bool(ruim) or not direto)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
