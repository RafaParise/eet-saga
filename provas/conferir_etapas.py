#!/usr/bin/env python3
"""conferir_etapas.py - todo pedido aberto da EET esta numa etapa, uma vez so, com dono? (etapas.json; univo-core, 26/12/2026)
Uso: python3 conferir_etapas.py      Saida 0 = sim; 1 = diz qual falta, sobra ou se repete. Mostra a carga de cada um."""
import json
import sys
from collections import Counter
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PEDIDOS = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/memoria/PEDIDOS.json"
DONOS = {"eet", "pc-linux", "telemetria", "univo-core"}


def abertos(dados):
    itens = dados if isinstance(dados, list) else dados.get("pedidos") or dados.get("itens")
    itens = itens.values() if isinstance(itens, dict) else itens
    return {x["id"] for x in itens if x["estado"] not in ("pronto", "fora")}


def conferir(etapas, vivos):
    onde = Counter(p for e in etapas.values() for p in e)
    ruim = [f"{p}: aberto e sem etapa" for p in sorted(vivos - set(onde))] + [f"{p}: em {n} etapas" for p, n in onde.items() if n > 1]
    ruim += [f"{p}: sem dono ({t})" for e, x in etapas.items() if not e.startswith("4") for p, t in x.items() if t.split(":")[0] not in DONOS]
    return ruim, sorted(set(onde) - vivos)


def main():
    etapas = json.loads((AQUI / "etapas.json").read_text(encoding="utf-8"))
    ruim, fechados = conferir(etapas, abertos(json.loads(PEDIDOS.read_text(encoding="utf-8"))))
    for e, x in etapas.items():
        falta = {p: t for p, t in x.items() if p not in fechados}
        print(f"{e}: {len(falta)} |", ", ".join(f"{d} {n}" for d, n in Counter(t.split(":")[0] for t in falta.values()).most_common()) if not e.startswith("4") else " ".join(falta))
    if fechados:
        print("ja fechados:", " ".join(fechados))
    print(*ruim or ["todo pedido aberto tem etapa e dono"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
