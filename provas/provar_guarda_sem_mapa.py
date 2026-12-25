#!/usr/bin/env python3
"""provar_guarda_sem_mapa.py - P165: o bloco de guarda (sem equipe, nada abaixo é lido) no topo dos roteiros gerais impede a queda da semente 11? Numa CÓPIA.

controle: a lista de 340 ações que derruba, com o carregador ligado, sem o bloco: TEM de cair, senão a prova não vale. guarda: a mesma lista com o bloco: não pode cair.
O bloco é compilado sozinho pelo WeiDU e entra no topo do .bcs pronto; o resto do arquivo não muda um byte. Os três voltam no fim, conferidos por sha256.
Uso: python3 provar_guarda_sem_mapa.py COPIA DESTINO --lista acoes.txt [--fase controle|guarda] [--vezes 2] | --devolver
Saída 0 = o esperado da fase; 1 = não; 2 = sem vaga."""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

GUARDA = "IF\n  NumInPartyLT(1)\nTHEN\n  RESPONSE #100\n    NoAction()\nEND\n"
QUAIS = ("baldur.bcs", "baldur25.bcs", "bdbaldur.bcs")
CASA = Path.home() / ".cache/eet-guarda"


def compila(copia, texto=GUARDA):
    with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as t:
        (Path(t) / "uvguarda.baf").write_text(texto)
        subprocess.run(["weidu", "--no-exit-pause", "--log", f"{t}/w.log", "--out", t, f"{t}/uvguarda.baf"], cwd=copia, capture_output=True, timeout=50)
        return (Path(t) / "uvguarda.bcs").read_bytes()


def poe(roteiro, bloco):
    """o bloco no topo; quem já o tem fica como está"""
    assert roteiro.startswith(b"SC\n") and bloco.startswith(b"SC\n") and bloco.rstrip().endswith(b"SC")
    miolo = bloco[3:bloco.rstrip().rfind(b"SC")]
    assert miolo.startswith(b"CR\n") and miolo.endswith(b"CR\n")
    return roteiro if roteiro[3:].startswith(miolo) else b"SC\n" + miolo + roteiro[3:]


def arquivos(copia):
    return [x for x in (copia / "override").iterdir() if x.name.lower() in QUAIS]


def devolve(copia):
    """os originais guardados, conferidos"""
    for x in (CASA / copia.name).glob("*.bcs"):
        alvo = copia / "override" / x.name
        shutil.copy2(x, alvo)
        assert hashlib.sha256(alvo.read_bytes()).digest() == hashlib.sha256(x.read_bytes()).digest(), alvo
    shutil.rmtree(CASA / copia.name, ignore_errors=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path, nargs="?")
    ap.add_argument("--lista", type=Path)
    ap.add_argument("--fase", choices=("controle", "guarda"), default="guarda")
    ap.add_argument("--vezes", type=int, default=2)
    ap.add_argument("--devolver", action="store_true")
    a = ap.parse_args(argv)
    copia = a.copia.resolve()
    if not copia.name.startswith("_prova"):
        ap.error("só em cópia _prova-*")
    if a.devolver:
        devolve(copia)
        return 0
    if not a.destino or not a.lista:
        ap.error("faltam o DESTINO e a --lista")
    if (CASA / copia.name).exists():
        ap.error("há originais guardados de uma rodada que morreu: rodar --devolver antes")
    try:
        if a.fase == "guarda":
            bloco, alvos = compila(copia), arquivos(copia)
            assert len(alvos) == len(QUAIS), alvos
            (CASA / copia.name).mkdir(parents=True)
            for x in alvos:
                shutil.copy2(x, CASA / copia.name / x.name)
            for x in alvos:
                x.write_bytes(poe(x.read_bytes(), bloco))
        r = subprocess.run([sys.executable, str(Path(__file__).with_name("estresse.py")), str(copia), str(a.destino), "--semente", "11", "--partidas", str(a.vezes), "--inicio", "menu", "--carregador", "--repetir", str(a.lista)]).returncode
    finally:
        if a.fase == "guarda":
            devolve(copia)
    if r == 2:
        return 2
    fins = [x["fim"] for x in json.loads((a.destino / "resumo.json").read_text())["partidas"].values()]
    print(f"{a.fase}: {fins}")
    return int(not all(x == "QUEDA" for x in fins) if a.fase == "controle" else any(x not in ("completo", "tempo") for x in fins))


if __name__ == "__main__":
    sys.exit(main())
