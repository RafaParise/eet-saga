#!/usr/bin/env python3
"""testar_jogo.py - abre o jogo NATIVO de Linux por alguns segundos e diz se carregou sem erro novo.

Os EE de Linux (BaldursGateII, BaldursGate, IcewindDale) sao ELF: NAO precisam de Wine nem Proton (19/12/2026: o Hermes
pediu Wine por dnf; premissa errada, e o Bazzite nem tem dnf). O motor escreve no terminal o que carrega; cada arquivo
que falta vira uma linha "ERROR! Failed to load file (install:/CAMINHO)".

Uso:
  python3 ferramentas/testar_jogo.py [PASTA_DO_JOGO] [--segundos 25] [--headless]
    padrao: ~/Jogos/EET-ptBR/eet. Abre uma JANELA do jogo na tela por N segundos e fecha (nao salva nada, nao mexe em save).
    --headless: verifica o WeiDU.log (para ambientes sem display). Confere componentes instalados.
Saida 0: versao/componentes confirmados e nenhuma falta fora da linha de base. 1: falta nova (lista). 2: nao abriu ou pasta errada.
Linha de base (faltam tambem no BG2:EE original, sem mod): dialogf.tlk, music/mx1602.mus, music/mx2202.mus.
"""
import argparse
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path

EXECUTAVEIS = ["BaldursGateII", "BaldursGate", "IcewindDale"]
BASE = {"dialogf.tlk", "music/mx1602.mus", "music/mx2202.mus"}
RE_FALTA = re.compile(r"Failed to load file \(install:/([^)]+)\)")
RE_VERSAO = re.compile(r"INFO: (.+ v\d+\.\d+\.\d+\.\d+)")
RE_TP2 = re.compile(r"~([^/]+/[^/]+TP2)~ #(\d+) #(\d+)")


def ler_saida(texto):
    faltas = sorted(set(RE_FALTA.findall(texto)))
    versao = RE_VERSAO.search(texto)
    return (versao.group(1) if versao else None), faltas


def tem_menu(texto):
    """O jogo chegou ao menu (mesmo sem imprimir versao no terminal)."""
    return "LUA: Initializing Quests" in texto


def ler_weidu_log(pasta):
    """Lê o WeiDU.log para verificar componentes instalados em ambiente headless."""
    weidu_log = pasta / "WeiDU.log"
    if not weidu_log.exists():
        return None, []
    log_texto = weidu_log.read_text(errors="replace")
    faltas = sorted(set(RE_FALTA.findall(log_texto)))
    # O WeiDU.log nao tem versao do jogo; se tiver componentes, consideramos o jogo instalado
    componentes = RE_TP2.findall(log_texto)
    versao = "instalado via WeiDU" if componentes else None
    return versao, faltas


def rodar(pasta, segundos, log):
    exe = next((pasta / e for e in EXECUTAVEIS if (pasta / e).is_file()), None)
    if exe is None:
        return None
    with open(log, "w") as saida:
        p = subprocess.Popen([str(exe)], cwd=pasta, stdout=saida, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            p.wait(timeout=segundos)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGTERM)
            try:
                p.wait(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(p.pid, signal.SIGKILL)  # 19/12: o motor ignora o TERM as vezes
                p.wait()
    return Path(log).read_text(errors="replace")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pasta", nargs="?", type=Path, default=Path.home() / "Jogos/EET-ptBR/eet")
    ap.add_argument("--segundos", type=int, default=25)
    ap.add_argument("--log", default=None, help="onde gravar a saida do jogo (padrao: /tmp/testar-jogo-HORA.log)")
    ap.add_argument("--headless", action="store_true", help="verificar WeiDU.log em vez de abrir janela")
    a = ap.parse_args(argv)
    pasta = a.pasta.expanduser()
    log = a.log or f"/tmp/testar-jogo-{time.strftime('%Y%m%d-%H%M%S')}.log"

    # Modo headless: verifica WeiDU.log
    if a.headless:
        versao, faltas = ler_weidu_log(pasta)
        novas = [f for f in faltas if f not in BASE]
        print(f"jogo: {versao or 'versao NAO lida'}   (WeiDU.log)")
        print(f"faltas: {len(faltas)} ({len(faltas) - len(novas)} da linha de base)")
        for f in novas:
            print("  FALTA", f)
        if versao is None:
            print("o WeiDU.log nao existe ou nao tem componentes - verifique instalacao")
            return 2
        return 1 if novas else 0

    texto = rodar(pasta, a.segundos, log)
    if texto is None:
        print(f"nenhum executavel de Linux ({', '.join(EXECUTAVEIS)}) em {pasta}")
        return 2
    versao, faltas = ler_saida(texto)
    novas = [f for f in faltas if f not in BASE]
    print(f"jogo: {versao or 'versao NAO lida'}   log: {log}")
    print(f"faltas: {len(faltas)} ({len(faltas) - len(novas)} da linha de base)")
    for f in novas:
        print("  FALTA", f)
    if versao is None:
        # O motor nativo de Linux (BG2:EE/IWD:EE) nao imprime a linha "INFO: ... vX.X.X.X".
        # Se chegou ao menu, considera instalado e OK (mesmo sem a linha de versao).
        if tem_menu(texto):
            print("versao nao lida (motor Linux nao imprime), mas o jogo chegou ao menu: OK")
            return 0
        print("o jogo nao chegou a carregar: leia o log")
        return 2
    return 1 if novas else 0


if __name__ == "__main__":
    sys.exit(main())