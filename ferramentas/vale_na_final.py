#!/usr/bin/env python3
"""vale_na_final.py - as provas de um pedido valem para a versao final? Para o `pedidos provar ID --cmd` (27/12/2026).

  vale_na_final.py PROVA [PROVA...] [--e "comando" ...]      saida 0 = todas em 0, com a impressao digital da final; 1 = alguma nao vale
A impressao digital e a do provar_final.sh, calculada uma vez so (~10 s; o "vale" dele repete a conta). {FINAL} no comando vira a pasta da final.
Placar: variavel Q; padrao, o da montagem que entrou em 28/12. Prova de outra sessao leva prefixo:
  pclx:NOME   aparencia (parise-linux), na montagem de referencia 366: vale por ESCOPO, porque o que entrou depois (Neera e corpos novos) foi julgado pelo vale_por_escopo.py
  nuc:NOME    companheiros e regras (univo-core), idem     tel:NOME   telemetria: vale se o WeiDU.log da copia era o da final
  reg:NOME    provas_das_regras.py (aqui), a mesma regra do WeiDU.log
  pdf:NOME    provas_da_final.py (univo-core), a mesma regra do WeiDU.log     nf:NOME   nucleo_na_final.py: vale com a impressao digital de la igual a da final
"""
import argparse
import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
FINAL = Path(os.environ.get("JOGO") or Path.home() / "Jogos/EET-iwd/eet")
REFERENCIA = "a875e2a8"  # _prova-cong-f, a referencia do placar de 27/12; montagem nova pede novo julgamento e apaga esta linha
MONTAGEM = "d40d9e41"  # comeco do sha256 do WeiDU.log da montagem para a qual o escopo foi julgado (27/12, 1980: nenhuma prova pclx: ou nuc: cita os z0hamt*, so eles e os tiros uvhamt* mudaram)
CACHE = Path.home() / ".cache"
PLACAR = Path(os.environ.get("Q") or Path.home() / ".cache/eet-placar-final-28")


def digital(jogo):
    f = re.search(r"(?m)^digital\(\) .*$", (AQUI / "provar_final.sh").read_text(encoding="utf-8"))[0]  # a mesma linha: regra num lugar so
    return subprocess.run(["bash", "-c", f + '\ndigital "$1"', "-", str(jogo)], capture_output=True, text=True, check=True).stdout.strip()


_NF = []


def _nf(m):
    if not _NF:
        _NF.append(m.digital(FINAL))
    return _NF[0]


def de_fora(prova, cache, log):
    """motivo de a prova de outra sessao nao valer, ou None; log = sha256 do WeiDU.log da final"""
    de, n = prova.split(":", 1)
    if de == "nf":
        import importlib.util
        import json
        e = importlib.util.spec_from_file_location("nucleo_na_final", Path.home() / "Projetos/univo-core/entregas-eet/nucleo_na_final.py")
        m = importlib.util.module_from_spec(e)
        sys.path.insert(0, str(Path(e.origin).parent))
        e.loader.exec_module(m)
        x = [json.loads(f.read_text()) for f in cache.glob(f"nucleo-final/*/{n}.json")]
        return None if any(r["saida"] == 0 and r["digital"] == _nf(m) for r in x) else f"{prova}: sem saida 0 nestes bytes"
    if de in ("tel", "pdf", "reg"):
        import json
        x = [json.loads(f.read_text()).get(n) for f in cache.glob({"tel": "provas-da-telemetria", "pdf": "provas-da-final", "reg": "provas-das-regras"}[de] + "/*/resultado.json")]
        x = [r for r in x if r and log.startswith(r["jogo"])]
        return None if any(r["saida"] == 0 for r in x) else f"{prova}: sem saida 0 nesta montagem"
    if not log.startswith(MONTAGEM):
        return f"{prova}: a final mudou depois do julgamento de escopo"
    if de == "nuc":
        f = cache / "eet-nucleo-cong.log"
        return None if f.is_file() and re.search(rf"(?m)^certa +{re.escape(n)} ", f.read_text(encoding="utf-8")) else f"{prova}: nao esta certa no placar"
    f, d = cache / f"pclx-cong/{n}.saida", cache / f"pclx-cong/{n}.digital"
    if not f.is_file() or f.read_text().strip() != "0":
        return f"{prova}: saida {f.read_text().strip() if f.is_file() else None}"
    return None if d.is_file() and d.read_text().startswith(REFERENCIA) else f"{prova}: sem a impressao digital da referencia"


def ruins(provas, placar, agora):
    le = lambda p: p.read_text().strip() if p.is_file() else None  # noqa: E731
    out = []
    for n in provas:
        s, d = le(placar / f"{n}.saida"), le(placar / f"{n}.digital")
        if s != "0":
            out.append(f"{n}: saida {s}")
        elif d is not None and d != agora:
            out.append(f"{n}: de outra montagem")
        elif d is None and (placar / f"{n}.saida").stat().st_mtime < (FINAL / "WeiDU.log").stat().st_mtime:
            out.append(f"{n}: leitura de antes da ultima instalacao")
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("provas", nargs="*")
    p.add_argument("--e", action="append", default=[], metavar="COMANDO")
    a = p.parse_args(argv)
    if not a.provas and not a.e:
        p.error("diga ao menos uma prova ou um comando")
    minhas, fora = [n for n in a.provas if ":" not in n], [n for n in a.provas if ":" in n]
    ruim = ruins(minhas, PLACAR, digital(FINAL)) if minhas else []
    if fora:
        log = hashlib.sha256((FINAL / "WeiDU.log").read_bytes()).hexdigest()
        ruim += [m for m in (de_fora(n, CACHE, log) for n in fora) if m]
    filhos = [(c, subprocess.Popen(["bash", "-c", c.replace("{FINAL}", str(FINAL))], cwd=AQUI.parent, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)) for c in a.e]
    for c, f in filhos:
        saida = f.communicate()[0].strip().splitlines()
        if f.returncode:
            ruim.append(f"{c}: saida {f.returncode}: {' / '.join(saida[-3:])}")
    print("\n".join(ruim) or f"valem na final: {' '.join(a.provas)} {'; '.join(a.e)}".strip())
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
