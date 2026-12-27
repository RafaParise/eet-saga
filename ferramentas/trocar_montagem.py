#!/usr/bin/env python3
"""trocar_montagem.py - a hora da troca num comando so: guarda os saves, leva a montagem provada para perto da final, troca os nomes e confere (27/12/2026).

  trocar_montagem.py                simula: diz o que faria (so le)
  trocar_montagem.py --aplicar      faz; so com o sim do Rafael
  Voltar: a linha "Voltar:" que o trocar_final.py imprime (nada se apaga)

A congelada mora em ~/Jogos e o trocar_final.py exige pasta vizinha da final: por isso o passo de mover, por nome, no mesmo disco. As provas valem pela
impressao digital (Q = placar fechado): sem o Q o provar_final.sh diz que faltam todas. Se o trocador recusar, a montagem volta para o lugar.
"""
import argparse
import os
import shutil
import sys
import time
from pathlib import Path

import crash_eet
import trocar_final as t

CASA = Path.home()


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--montagem", type=Path, default=CASA / "Jogos/_prova-congelada")
    p.add_argument("--final", type=Path, default=CASA / "Jogos/EET-iwd/eet")
    p.add_argument("--placar", type=Path, default=CASA / ".cache/eet-cong-final")
    p.add_argument("--copias", type=Path, default=CASA / "Jogos/_saves-antes-da-troca")
    p.add_argument("--projeto", type=Path, default=t.PROJETO)
    p.add_argument("--aplicar", action="store_true")
    a = p.parse_args(argv)
    os.environ["Q"] = str(a.placar)
    montagem, final = a.montagem.resolve(), a.final.resolve()
    if not final.is_dir() or not (montagem / "WeiDU.log").is_file():
        print(f"RECUSADO\nfalta a final ou a montagem: {final} | {montagem}")
        return 2
    motivos = [f"pasta em uso: {x}" for x in t.abertos([final, montagem])]
    if final.stat().st_dev != montagem.stat().st_dev:
        motivos.append("a montagem esta em outro disco: a troca deixaria de ser so de nome")
    somem = t.arquivos(final) - t.arquivos(montagem)
    if somem:
        motivos.append(f"{len(somem)} arquivo(s) da final faltam na montagem: {sorted(somem)[:5]}")
    faltam = t.faltam_provas(montagem, a.projeto)
    if faltam is None or faltam:
        motivos.append("provar_final.sh nao respondeu" if faltam is None else f"{len(faltam)} prova(s) nao valem: {' '.join(faltam)}")
    if motivos:
        print("RECUSADO\n" + "\n".join(motivos))
        return 2
    saves = crash_eet.pasta_dos_saves(final)
    perfil = saves.parent if saves and saves.parent.is_dir() else None
    copia = a.copias / time.strftime("%Y%m%d-%H%M%S")
    perto = final.parent / "eet-nova"
    if perto.exists():
        print(f"RECUSADO\nja existe {perto}")
        return 2
    print(f"1. saves e opcoes: {perfil} -> {copia}\n2. {montagem} -> {perto}\n3. {final.name} guardada, {perto.name} vira {final.name}")
    if not a.aplicar:
        print("simulacao: nada mudou")
        return 0
    if perfil:
        shutil.copytree(perfil, copia)
    os.rename(montagem, perto)
    rc = t.main([str(perto), "--final", str(final), "--projeto", str(a.projeto), "--aplicar"])
    if rc:
        os.rename(perto, montagem)
        print("a montagem voltou para o lugar; a versao dele nao mudou")
        return rc
    faltam = t.faltam_provas(final, a.projeto)
    print("conferido depois da troca: as provas valem para a final" if faltam == [] else f"ATENCAO depois da troca: {faltam}")
    return 0 if faltam == [] else 1


if __name__ == "__main__":
    sys.exit(main())
