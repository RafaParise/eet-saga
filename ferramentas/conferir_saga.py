#!/usr/bin/env python3
"""conferir_saga.py - conferencia final da copia instalada pelo instalar_mods.py, num comando so (22/12/2026). So le.

  python3 ferramentas/conferir_saga.py [BASE] [--parcial] [--minutos N]     padrao: ~/Jogos/EET-saga
--parcial    passo que ainda nao entrou vira aviso, nao erro (para olhar com a instalacao no meio)
--minutos N  no fim, abre o jogo por N minutos (testar_estabilidade.py); sem isto o jogo nao abre

Confere: 1. todos os componentes de PASSOS no WeiDU.log; 2. WARNING/ERROR no ultimo registro de cada
passo; 3. textos em pt-BR (traduzir_mods.py conferir); 4. uma passada so do EET_end (tamanho do K#TELBGT.bcs contra a foto de antes).
Saida 0 = tudo certo; 1 = algo reprovado (WARNING nao reprova: e para ler); 2 = base errada.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import instalar_mods as im

# passo -> chaves do traduzir_mods.py
TEXTOS = {"classic-movies": ["classic-movies"], "ub": ["ub"], "rupert": ["rupert"], "msfm": ["msfm"], "hammers": ["hammers"],
          "iwdification": ["iwdification", "iwdification-magias"], "subrace": ["subrace"], "cdtweaks": ["cdtweaks"],
          "scs": ["scs", "scs-som"]}
TELBGT = "override/K#TELBGT.bcs"
ITEM, UMA_PASSADA = b"\n16432 ", 35     # UMA passada do EET_end soma 35 PartyHasItem (a foto de antes nao tem nenhum; os bytes nao servem: o 1650 tambem escreve ali, 26/12/2026)
RE_AVISO = re.compile(r"\b(WARNING|ERROR|NOT INSTALLED|INSTALLED WITH WARNINGS)\b")


def componentes(eet):
    """{passo: [componentes que faltam]}, so dos passos incompletos."""
    return {p[0]: f for p in im.PASSOS if (f := im.faltam(eet, p))}


def avisos(base, passo):
    """Linhas de aviso do ULTIMO registro do passo (os anteriores sao de tentativas desfeitas)."""
    logs = sorted(base.glob(f"weidu-mods-{passo}-[0-9]*.log"))
    if not logs:
        return None, []
    linhas = logs[-1].read_text(errors="replace").splitlines()
    return logs[-1], [(n, l.strip()) for n, l in enumerate(linhas, 1) if RE_AVISO.search(l)]


def passadas_do_fim(base, eet):
    """(blocos de item somados desde a foto de antes do EET_end, passadas arredondadas) ou None sem foto ou sem arquivo."""
    fotos = sorted((base / "_fotos").glob("eet-ANTES-eet-end-*"))
    if not fotos or not (fotos[-1] / TELBGT).is_file() or not (eet / TELBGT).is_file():
        return None
    soma = (eet / TELBGT).read_bytes().count(ITEM) - (fotos[-1] / TELBGT).read_bytes().count(ITEM)
    return soma, round(soma / UMA_PASSADA)


def conferir_texto(mod, eet):
    r = subprocess.run([sys.executable, str(AQUI / "traduzir_mods.py"), "conferir", mod, str(eet)], capture_output=True, text=True)
    return r.returncode == 0, (r.stdout.strip() or r.stderr.strip())


def main(argv=None, texto=conferir_texto):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("base", nargs="?", default=str(Path.home() / "Jogos/EET-saga"))
    ap.add_argument("--parcial", action="store_true")
    ap.add_argument("--minutos", type=int, default=0)
    a = ap.parse_args(argv)
    base = Path(a.base).expanduser()
    eet = base / "eet"
    if not (eet / "chitin.key").is_file():
        print(f"{eet}: nao e um jogo")
        return 2
    erros = 0

    def diz(ok, frase):
        nonlocal erros
        erros += not ok
        print(f"[{'PASS' if ok else 'FAIL'}] {frase}")

    falta = componentes(eet)
    for nome, comps in falta.items():
        if a.parcial:
            print(f"[AINDA NAO] {nome}: {len(comps)} componente(s)")
        else:
            diz(False, f"{nome}: faltam {comps}")
    prontos = [n for n in im.NOMES if n not in falta]
    diz(bool(prontos), f"componentes: {len(prontos)} de {len(im.NOMES)} passos completos")
    for nome in prontos:
        log, linhas = avisos(base, nome)
        if linhas:
            print(f"[LER] {nome}: {len(linhas)} aviso(s) em {log}")
            for n, l in linhas[:8]:
                print(f"      {n}: {l[:170]}")
        for mod in TEXTOS.get(nome, []):
            ok, saida = texto(mod, eet)
            diz(ok, f"textos de {mod}: {saida.splitlines()[-1] if saida else 'sem saida'}")
            if not ok:
                print("      " + "\n      ".join(saida.splitlines()[:12]))
    if "eet-end" in prontos:
        p = passadas_do_fim(base, eet)
        diz(p is not None and p[1] == 1, "EET_end: " + ("sem foto ou sem K#TELBGT.bcs para comparar" if p is None
                                                     else f"somou {p[0]} itens guardados, {p[1]} passada(s)"))
    if a.minutos:
        r = subprocess.run([sys.executable, str(AQUI / "testar_estabilidade.py"), str(eet), "--minutos", str(a.minutos),
                            "--log", str(base / "estabilidade.log")])
        diz(r.returncode == 0, f"estabilidade: {a.minutos} min, saida {r.returncode}")
    print(f"{'REPROVADO' if erros else 'APROVADO'}: {erros} erro(s)")
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())
