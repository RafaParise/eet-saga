#!/usr/bin/env python3
"""weidu_leitura.py - ler o jogo pelo WeiDU sem esperar minutos: uma pasta de atalhos com os nomes que ele pede (univo-core, 26/12/2026)

O WeiDU procura TRIGGER.IDS; quando o nome no disco difere só na grafia (TRIGGER.ids, depois do grafia_override), ele relê a pasta inteira para achar cada arquivo. Com 55 mil nomes:
1,2 s por roteiro na cópia com a grafia antiga, mais de 110 s na candidata. E, mesmo com o nome certo, ele percorre a pasta ATÉ achar, uma vez por citação (3.812 num roteiro): por isso a
pasta tem de ser pequena. Aqui o override são atalhos em MAIÚSCULAS, na RAM, só dos .IDS e do que os `recursos` citam; o jogo não muda. Só para LER: nunca instalar por ela.
Uso no código:  with weidu_leitura.jogo(COPIA, RECURSOS) as j: textos = weidu_leitura.ler(j, RECURSOS)
     python3 weidu_leitura.py conferir COPIA ROTEIRO...   o texto pela pasta de atalhos é igual ao pedido direto ao jogo? (o direto é lento: até 5 min)   saída 0 = igual; 1 = difere; 2 = o direto não acabou
"""
import contextlib
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
RAM = Path("/dev/shm")
CABECA = re.compile(rb"(?m)^// (?:game|source|dialog|dialogF) +:.*\n")  # o .D diz de que pasta saiu


def citados(copia, recursos):
    """{NOME sem extensão} dos recursos e de tudo o que eles citam; o recurso é nome do jogo (bg5600.bcs) ou caminho de um texto a compilar"""
    from lojas_itens import Leitor
    leitor, nomes = None, set()
    for r in map(Path, recursos):
        nomes.add(r.stem.upper().encode())
        if r.is_file():
            b = r.read_bytes()
        else:
            leitor = leitor or Leitor(copia)
            b = leitor.ler(r.stem.lower(), r.suffix[1:].lower()) or b""
        nomes |= set(re.findall(rb"[A-Z0-9_#!$%&'()@^`{}~-]{2,8}", b.upper())) | {x for x in re.findall(rb'"([^"\r\n]{1,8})"', b.upper())}
    return {n.decode("latin1") for n in nomes}


@contextlib.contextmanager
def jogo(copia, recursos):
    """a pasta do jogo em atalhos, com o que `recursos` precisa; some ao sair"""
    copia = Path(copia).resolve()
    precisa = citados(copia, recursos)
    with tempfile.TemporaryDirectory(prefix="weidu-", dir=RAM if RAM.is_dir() else None) as t:
        t = Path(t)
        for x in copia.iterdir():
            if x.name.lower() == "weidu.conf":  # o WeiDU regrava este com o --use-lang: por atalho, mudava o do jogo (27/12)
                (t / x.name).write_bytes(x.read_bytes())
            elif x.name.lower() not in ("override", "weidu.log"):
                (t / x.name).symlink_to(x)
        (t / "override").mkdir()
        for x in os.scandir(copia / "override"):
            nome, _, ext = x.name.upper().rpartition(".")
            if ext != "IDS" and nome not in precisa:
                continue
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


def pode_direto(pasta):
    """o pedido direto regrava o weidu.conf da pasta: so numa copia de prova, e nunca na congelada"""
    n = Path(pasta).resolve().name
    return n.startswith("_prova-") and not n.startswith("_prova-congelada")


def main(a):
    if len(a) < 3 or a[0] != "conferir":
        print(__doc__)
        return 2
    if not pode_direto(a[1]):
        print("recusado: conferir chama o WeiDU na propria pasta; use uma copia _prova-*, nunca a congelada nem o jogo dele")
        return 2
    recursos = [x if "." in x else f"{x}.bcs" for x in a[2:]]
    with jogo(a[1], recursos) as j:
        rapido = ler(j, recursos)
    conf = next((x for x in Path(a[1]).iterdir() if x.name.lower() == "weidu.conf"), None)
    antes = conf.read_bytes() if conf else None
    try:
        direto = ler(Path(a[1]).resolve(), recursos, 300)
    except subprocess.TimeoutExpired:
        print("SEM PROVA: o WeiDU direto no jogo não acabou em 5 min")
        return 2
    finally:
        if conf:
            conf.write_bytes(antes)
    rapido, direto = ({n: CABECA.sub(b"", b) for n, b in x.items()} for x in (rapido, direto))
    ruim = sorted(n for n in {*rapido, *direto} if rapido.get(n) != direto.get(n))
    print(f"{len(direto)} textos; diferentes: {ruim or 'nenhum'}")
    return int(bool(ruim) or not direto)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
