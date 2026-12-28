#!/usr/bin/env python3
"""trocar_final.py - a candidata provada vira a versao final da EET, por troca de nome de pasta, com volta (24/12/2026, para a sessao da EET).

  trocar_final.py CANDIDATA                        simula: confere tudo e diz o que faria (so le)
  trocar_final.py CANDIDATA --aplicar              a final vira eet-ANTES-interface-DATA e a candidata vira eet
  trocar_final.py --desfazer PASTA_ANTES [--aplicar]   poe a pasta de antes de volta; a que estava em uso fica guardada, nada se apaga
      --final PASTA    padrao ~/Jogos/EET-iwd/eet        --projeto PASTA   onde esta ferramentas/provar_final.sh

Recusa (saida 2) se: ha jogo aberto; a candidata nao e vizinha da final (a troca tem de ser so de nome); falta na candidata algum arquivo da final
(sem contar maiusculas nem as copias de desinstalacao do WeiDU, MOD/backup/N/); ou alguma prova do provar_final.sh ainda nao vale para ela. Nunca apaga nada.
"""
import argparse
import os
import re
import subprocess
import sys
import time
from pathlib import Path

PROJETO = Path.home() / "Projetos-locais/Enhanced Edition Trilogy (EET)"


PREPARO = "univo_eet/salvaguarda/"   # fichas geradas para o instalador copiar ao override (1610): o jogo nao le esta pasta, o que conta e a do override (28/12)
DESINSTALAR = re.compile(r"[^/]+/backup/\d+/")   # copia de desinstalacao do WeiDU: e de cada montagem, muda com o componente que mexeu no arquivo


def arquivos(raiz):
    return {x for d, _, fs in os.walk(raiz) for f in fs if not DESINSTALAR.match(x := os.path.relpath(os.path.join(d, f), raiz).lower())}


def abertos(pastas, proc=Path("/proc")):
    """processos que trabalham dentro de uma das pastas (o jogo roda com a pasta dele como atual)"""
    out = []
    for p in proc.glob("[0-9]*"):
        try:
            c = Path(os.readlink(p / "cwd"))
        except OSError:
            continue
        if any(c == q or q in c.parents for q in pastas):
            out.append(f"{p.name} em {c}")
    return out


def faltam_provas(candidata, projeto):
    """nomes das provas em jogo que nao valem para esta candidata, mais a leitura; None = nao deu para saber"""
    copia = os.environ.get("COPIA") or next((str(p) for p in sorted(candidata.parent.parent.glob("_prova*")) if p.is_dir()), "")
    amb = {**os.environ, "JOGO": str(candidata), "COPIA": copia}   # o "jogo lista" so exige que COPIA exista; a padrao (_prova-final) saiu
    r = subprocess.run(["bash", "ferramentas/provar_final.sh", "jogo", "lista"], cwd=projeto, env=amb, capture_output=True, text=True)
    if r.returncode:
        return None
    return r.stdout.split()


def impede(final, candidata, projeto, volta=False):
    if not final.is_dir() or not (candidata / "WeiDU.log").is_file():
        return [f"falta a pasta {final if not final.is_dir() else candidata} (com WeiDU.log)"]
    if candidata.parent != final.parent or candidata == final:
        return [f"a candidata tem de ser outra pasta dentro de {final.parent}"]
    m = [f"pasta em uso: {x}" for x in abertos([final, candidata])]
    if volta:
        return m
    tem = arquivos(candidata)
    somem = sorted(x for x in arquivos(final) - tem if not (x.startswith(PREPARO) and "override/" + x[len(PREPARO):] in tem))
    if somem:
        m.append(f"{len(somem)} arquivo(s) da final nao existem na candidata: {somem[:5]}")
    f = faltam_provas(candidata, projeto)
    if f is None:
        m.append("provar_final.sh nao respondeu")
    elif f:
        m.append(f"{len(f)} prova(s) ainda nao valem para a candidata: {' '.join(f)}")
    return m


def trocar(final, nova, guarda):
    """final -> guarda, nova -> final. Se a segunda falha, a primeira volta."""
    if guarda.exists():
        raise SystemExit(f"ja existe {guarda}")
    os.rename(final, guarda)
    try:
        os.rename(nova, final)
    except OSError:
        os.rename(guarda, final)
        raise


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("candidata", type=Path, nargs="?")
    p.add_argument("--desfazer", type=Path, metavar="PASTA_ANTES")
    p.add_argument("--aplicar", action="store_true")
    p.add_argument("--final", type=Path, default=Path.home() / "Jogos/EET-iwd/eet")
    p.add_argument("--projeto", type=Path, default=PROJETO)
    a = p.parse_args(argv)
    if bool(a.candidata) == bool(a.desfazer):
        p.error("diga a CANDIDATA ou --desfazer PASTA_ANTES")
    final, nova = a.final.resolve(), (a.candidata or a.desfazer).resolve()
    m = impede(final, nova, a.projeto, bool(a.desfazer))
    if m:
        print("RECUSADO\n" + "\n".join(m))
        return 2
    guarda = final.parent / f"{final.name}-{'DESFEITA' if a.desfazer else 'ANTES'}-interface-{time.strftime('%Y%m%d-%H%M%S')}"
    print(f"{final} -> {guarda.name}\n{nova.name} -> {final.name}")
    if not a.aplicar:
        print("simulacao: nada mudou")
        return 0
    trocar(final, nova, guarda)
    print(f"feito. Voltar: python3 {Path(__file__).name} --desfazer '{guarda if a.candidata else final.parent / guarda.name}' --aplicar")
    return 0


if __name__ == "__main__":
    sys.exit(main())
