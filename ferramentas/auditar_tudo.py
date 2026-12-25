#!/usr/bin/env python3
"""auditar_tudo.py - P55: um comando que audita a versao final inteira e escreve o relatorio (docs/AUDITORIA-FINAL.md).

1. leituras do provar_final.sh; 2. matriz, comparacao com a versao do Rafael e "so acrescimo"; 3. as provas em jogo que valem para ESTE jogo
(impressao digital igual a da copia em que passaram); 4. a lista de pedidos. Nao abre o jogo: prova que falta se roda com `provar_final.sh jogo faltam`.
Uso: python3 ferramentas/auditar_tudo.py [--jogo JOGO] [--sem-md]   (~2 min)
Saida 0 = tudo passou; 1 = algo falta (o relatorio diz o que).
"""
import argparse
import datetime
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from auditoria_unica import foto_de_antes  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
FINAL = RAIZ / "ferramentas/provar_final.sh"


def rodar(cmd):
    r = subprocess.run(cmd, cwd=RAIZ, capture_output=True, text=True)
    linhas = [x for x in (r.stdout + r.stderr).strip().splitlines() if x.strip()]
    return r.returncode, linhas


def provas():
    """as provas em jogo, da lista TODAS do provar_final.sh"""
    return re.search(r'TODAS="([^"]+)"', FINAL.read_text(encoding="utf-8"))[1].split()


def relatorio(leituras, outras, jogo, pedidos, quando):
    """(texto do relatorio, tudo passou?)"""
    ok = lambda x: "passou" if x else "**NÃO**"  # noqa: E731
    t = [f"# Auditoria da versão final ({quando})", "Gerado por `python3 ferramentas/auditar_tudo.py`. Prova em jogo só vale se foi feita numa cópia idêntica ao jogo de agora.", ""]
    for titulo, xs in (("Leituras", leituras), ("Comparações", outras), ("Provas em jogo", jogo)):
        t += [f"## {titulo}: {sum(v for _, v, _ in xs)} de {len(xs)}", "| O quê | Resultado | Detalhe |", "|---|---|---|"]
        t += [f"| {n} | {ok(v)} | {d.replace('|', '/')[:160]} |" for n, v, d in xs] + [""]
    t += [f"## Pedidos: {sum(e == 'pronto' for _, e, _ in pedidos)} de {len(pedidos)} prontos", "| Pedido | Estado | Prova |", "|---|---|---|"]
    t += [f"| {i} | {e} | {str(p).replace('|', '/')[:200]} |" for i, e, p in pedidos]
    return "\n".join(t) + "\n", all(v for xs in (leituras, outras, jogo) for _, v, _ in xs)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--jogo", type=Path, default=Path.home() / "Jogos/EET-iwd/eet")
    ap.add_argument("--sem-md", action="store_true")
    a = ap.parse_args(argv)
    j, py = str(a.jogo), sys.executable
    _, ls = rodar(["bash", str(FINAL), "leitura"])
    leituras = [(m[1], m[2] == "0", "") for x in ls if (m := re.match(r"([\w-]+): saida (\d+)", x))]
    pedir = {"matriz mod x jogo": [py, "ferramentas/matriz_mods.py", j], "versão modificada dele": [py, "ferramentas/comparar_versao_dele.py", j],
             "só acréscimo na história": [py, "ferramentas/so_acrescimo.py", j, "--antes", foto_de_antes(a.jogo)]}  # um clone vale a foto da versao final
    with ThreadPoolExecutor(3) as f:
        outras = [(n, c == 0, (x or [""])[-1]) for n, (c, x) in zip(pedir, f.map(rodar, pedir.values()))]
    _, ls = rodar(["bash", str(FINAL), "vale", *provas()])
    jogo = [(m[1], m[2] == "vale", "") for x in ls if (m := re.match(r"([\w-]+): (vale|NAO vale)", x))]
    dados = json.loads((RAIZ / "memoria/PEDIDOS.json").read_text(encoding="utf-8"))
    itens = dados if isinstance(dados, list) else next(v for v in dados.values() if isinstance(v, list) and v and isinstance(v[0], dict) and "id" in v[0])
    pedidos = [(p["id"], p.get("estado", "?"), p.get("prova") or p.get("nota") or "") for p in itens]
    texto, tudo = relatorio(leituras, outras, jogo, pedidos, datetime.datetime.now().strftime("%d/%m/%Y %Hh%M"))
    if not a.sem_md:
        (RAIZ / "docs/AUDITORIA-FINAL.md").write_text(texto, encoding="utf-8")
    print(*[x for x in texto.splitlines() if x.startswith("## ") or "**NÃO**" in x], sep="\n")
    return 0 if tudo and leituras and jogo else 1


if __name__ == "__main__":
    sys.exit(main())
