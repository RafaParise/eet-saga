#!/usr/bin/env python3
"""interface_classica.py - guarda a interface classica pronta (LeUI + Nostalgia + o que os mods escreveram nela) e a devolve num comando (pedido do Rafael, 24/12/2026).

  python3 ferramentas/interface_classica.py guardar JOGO              copia para ~/Jogos/_interface-classica (repetir so atualiza com --refazer)
  python3 ferramentas/interface_classica.py conferir JOGO             0 = o jogo esta com a interface classica guardada; 1 = difere
  python3 ferramentas/interface_classica.py voltar JOGO [--aplicar]   poe a classica de volta; antes guarda a atual em _interface-antes-da-volta
Entra: ui.menu, bgee.lua, fontes, e cada arquivo que LeUI-BG1EE e NostalgiaPack mudaram ou criaram (pelos registros do WeiDU).
Limite: `voltar` serve ao MESMO jogo em que foi guardada. Numa montagem nova, com outros mods no ui.menu, a volta certa e desinstalar o mod da interface nova.
"""
import argparse
import hashlib
import json
import re
import shutil
import sys
import time
from pathlib import Path

CASA = Path.home() / "Jogos/_interface-classica"
DADOS = (".tlk", ".itm", ".cre", ".spl", ".sto", ".are", ".dlg", ".bcs", ".wav", ".vvc", ".vef", ".eff")  # do jogo, nao da interface
MODS = ("leui-bg1ee", "nostalgiapack")


def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def arquivos(jogo):
    """caminhos relativos, sem repetir por maiuscula; so o que existe hoje no jogo"""
    reais = {str(p.relative_to(jogo)).lower(): str(p.relative_to(jogo)) for d in ("override", "lang", "fonts") if (jogo / d).is_dir() for p in (jogo / d).rglob("*") if p.is_file()}
    quer = {k for k in reais if k.startswith("override/") and (k.endswith((".menu", ".ttf", ".glsl")) or k in ("override/bgee.lua",))}
    quer |= {k for k in reais if k.startswith("fonts/") or "/fonts/" in k or k.endswith("l_pt_br.lua")}
    for f in list(jogo.rglob("MAPPINGS.*")) + list(jogo.rglob("UNINSTALL.*")):
        if any(m in str(f.relative_to(jogo)).lower() for m in MODS):
            for linha in f.read_text(errors="replace").splitlines():
                k = re.split(r"\s*tb#", linha.strip().replace("\\", "/").lower())[0].strip()  # MAPPINGS: "arquivo TB# copia"
                quer.add(k)
    return sorted(reais[k] for k in quer if k in reais and k.startswith(("override/", "lang/", "fonts/")) and not k.endswith(DADOS))


def guardar(jogo, casa, refazer):
    if (casa / "MANIFESTO.json").exists() and not refazer:
        print("ja guardada em", casa)
        return 0
    lista = arquivos(jogo)
    if "override/ui.menu" not in [x.lower() for x in lista]:
        print("sem ui.menu: nada guardado")
        return 1
    man = {}
    for r in lista:
        d = casa / "arquivos" / r
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(jogo / r, d)
        man[r] = sha(d)
    (casa / "MANIFESTO.json").write_text(json.dumps({"jogo": str(jogo), "quando": time.strftime("%F %T"), "arquivos": man}, ensure_ascii=False, indent=1))
    print(len(man), "arquivos guardados em", casa)
    return 0


def diferentes(jogo, casa):
    man = json.loads((casa / "MANIFESTO.json").read_text())["arquivos"]
    return [r for r, h in man.items() if not (jogo / r).is_file() or sha(jogo / r) != h], len(man)


def voltar(jogo, casa, aplicar):
    dif, _ = diferentes(jogo, casa)
    print(len(dif), "arquivos a devolver" + ("" if aplicar else " (simulacao; --aplicar faz)"))
    if not aplicar or not dif:
        return 0
    antes = casa.with_name("_interface-antes-da-volta") / time.strftime("%Y%m%d-%H%M%S")
    for r in dif:
        if (jogo / r).is_file():
            (antes / r).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(jogo / r, antes / r)
        (jogo / r).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(casa / "arquivos" / r, jogo / r)
    print("a que estava ficou em", antes)
    return int(bool(diferentes(jogo, casa)[0]))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("acao", choices=("guardar", "conferir", "voltar"))
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--casa", type=Path, default=CASA)
    ap.add_argument("--refazer", action="store_true")
    ap.add_argument("--aplicar", action="store_true")
    a = ap.parse_args(argv)
    if a.acao == "guardar":
        return guardar(a.jogo, a.casa, a.refazer)
    if a.acao == "voltar":
        return voltar(a.jogo, a.casa, a.aplicar)
    dif, n = diferentes(a.jogo, a.casa)
    print(f"{n - len(dif)} de {n} iguais", *dif[:10], sep="\n")
    return int(bool(dif))


if __name__ == "__main__":
    sys.exit(main())
