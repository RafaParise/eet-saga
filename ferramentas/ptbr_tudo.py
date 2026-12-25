#!/usr/bin/env python3
"""Encadeia o EET em pt_BR e os mods em pt_BR, etapa por etapa.

Etapas (uma por vez, para no primeiro erro, retoma da etapa que falhou):
  1. refazer_eet.py --idioma pt_BR [--aplicar]   (reinstala o core EET em pt_BR)
  2. eet_ptbr.py acrescentar <eet> [--aplicar]   (acrescenta o pt_BR ao EET.tp2)
  3. instalar_mods.py --aplicar                   (CDTweaks 10, Classic Movies 4, Subrace 3)

Por default roda em SIMULACAO (nada muda no jogo). Passe --aplicar para executar de verdade.
Log em ~/Jogos/EET/_logs/ptbr_tudo-<HHMM>.log e resumo no final.
"""
import argparse
import subprocess
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import refazer_eet as R  # noqa: E402
import eet_ptbr as P  # noqa: E402
import instalar_mods as M  # noqa: E402

BASE = Path.home() / "Jogos" / "EET"
LOGS = BASE / "_logs"
LOG_PATTERN = "ptbr_tudo-{}.log"
SAIDA_PTBR = BASE / "_instaladores" / "eet-pt_BR"
ETAPAS = ["refazer", "eet_ptbr", "mods"]


def agora():
    return datetime.now().strftime("%H%M")


def etapa(nome):
    return f"[{nome} {datetime.now().strftime('%H:%M:%S')}]"


def _gravar_log(log, texto):
    if log:
        log.write(texto)
        log.flush()


def _run_real(argv, log):
    """Roda um comando de ferramentas/ via subprocess (uso real)."""
    cmd = [sys.executable] + argv
    _gravar_log(log, etapa("CMD") + " " + " ".join(cmd) + "\n")
    proc = subprocess.run(cmd, cwd=str(Path(__file__).resolve().parent),
                          capture_output=True, text=True)
    saida = proc.stdout
    if proc.stderr:
        saida += proc.stderr
    _gravar_log(log, saida + "\n")
    return proc.returncode, saida


def refazer(base, idioma, aplicar, log=None):
    """Etapa 1: reinstala o core EET em pt_BR."""
    argv = ["refazer_eet.py", "--base", str(base), "--idioma", idioma]
    if aplicar:
        argv.append("--aplicar")
    return _run_real(argv, log)


def acrescentar_ptbr(eet_dir, origem, aplicar, log=None):
    """Etapa 2: acrescenta o pt_BR ao EET.tp2."""
    argv = ["eet_ptbr.py", "acrescentar", str(eet_dir), "--origem", str(origem)]
    if aplicar:
        argv.append("--aplicar")
    return _run_real(argv, log)


def instalar_mods(base, downloads, ate, aplicar, log=None):
    """Etapa 3: instala os mods pt_BR (simulacao por default)."""
    argv = ["instalar_mods.py", "--base", str(base), "--downloads", str(downloads),
            "--ate", ate]
    if aplicar:
        argv.append("--aplicar")
    return _run_real(argv, log)


def status_refazer(base, idioma):
    return R.main(["--base", str(base), "--idioma", idioma, "--status"]), ""


def desfazer_refazer(base):
    reg = R.ler_registro(base)
    return R.desfazer(base, reg)


def desfazer_mods(base):
    reg = M.ler_registro(base)
    return M.desfazer(base, reg, None)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base", type=Path, default=BASE)
    p.add_argument("--downloads", type=Path, default=Path.home() / "Jogos/EET/downloads")
    p.add_argument("--ate", choices=M.NOMES, default=M.NOMES[-1],
                   help="para em qual passo dos mods (padrao: o ultimo)")
    p.add_argument("--etapa", choices=ETAPAS, default=None,
                   help="só esta etapa (refazer | eet_ptbr | mods)")
    p.add_argument("--idioma", default="pt_BR", choices=["pt_BR"],
                   help="idioma do EET (fixo em pt_BR)")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--aplicar", action="store_true", help="executa de verdade (sem isso e simulacao)")
    g.add_argument("--desfazer-refazer", action="store_true",
                   help="desfaz a ultima rodada do refazer (volta a foto)")
    g.add_argument("--desfazer-mods", action="store_true",
                   help="desfaz a ultima rodada de mods (volta a foto anterior)")
    p.add_argument("--status", action="store_true", help="so mostra o registro e sai")
    a = p.parse_args(argv)

    if a.status:
        cod, out = status_refazer(a.base, a.idioma)
        print(out)
        return cod

    LOGS.mkdir(parents=True, exist_ok=True)
    log = open(LOGS / LOG_PATTERN.format(agora()), "a", encoding="utf-8")
    try:
        if a.desfazer_refazer:
            cod, out = desfazer_refazer(a.base)
            log.write(etapa("DESFAZER-REFAZER") + "\n" + out + "\n")
            print(out)
            return cod
        if a.desfazer_mods:
            cod, out = desfazer_mods(a.base)
            log.write(etapa("DESFAZER-MODS") + "\n" + out + "\n")
            print(out)
            return cod

        ordem = ETAPAS
        if a.etapa:
            ordem = [a.etapa]

        falhou = False
        for nome in ordem:
            if falhou:
                break
            _gravar_log(log, etapa("INICIO") + " " + nome + "\n")
            if nome == "refazer":
                cod, out = refazer(a.base, a.idioma, a.aplicar, log)
            elif nome == "eet_ptbr":
                cod, out = acrescentar_ptbr(a.base / "eet", SAIDA_PTBR, a.aplicar, log)
            else:  # mods
                cod, out = instalar_mods(a.base, a.downloads, a.ate, a.aplicar, log)
            _gravar_log(log, etapa("FIM") + " " + nome + " codigo=" + str(cod) + "\n")
            print(etapa(nome) + " codigo=" + str(cod))
            if cod != 0:
                falhou = True
                print("PAROU na etapa", nome, "(codigo", cod, "). Veja o log em", log.name)
        if falhou:
            return 2
        print("Todas as etapas ok. Log em", log.name)
        return 0
    finally:
        log.close()


if __name__ == "__main__":
    sys.exit(main())
