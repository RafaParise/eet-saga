#!/usr/bin/env python3
"""provas_dos_pedidos.py - para cada pedido aberto: que provas o fecham, como estao numa copia, e o que nenhum programa resolve (31/12/2026)

Por que existe: em 31/12 havia 165 pedidos abertos e nenhum ligado a prova no fechamento; a versao final sairia e ninguem saberia dizer quais estavam prontos.
  python3 ferramentas/provas_dos_pedidos.py                 lista; saida 1 se algum aberto nao tem prova nem motivo escrito
  python3 ferramentas/provas_dos_pedidos.py --copia COPIA   com o resultado de cada prova nessa montagem (0, falhou, falta)
  python3 ferramentas/provas_dos_pedidos.py --tipo rafael|foto|trabalho   so os que esperam isso
As provas saem das baterias (provar_final.sh, provas_das_regras.py, provas_da_final.py, provas_da_telemetria.py) pelo pedido que cada uma declara. O que falta alem delas mora em docs/provas-dos-pedidos.json:
{pedido: {"provas": [a mais], "comandos": [programa que so le], "rafael": "...", "foto": "...", "trabalho": "..."}}. So le; dar baixa continua sendo `pedidos provar`, com o criterio lido.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provas_das_regras as reg  # noqa: E402  (ja poe o univo-core no caminho)
import provas_da_final as pdf  # noqa: E402
import provas_da_telemetria as tel  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
EXTRA = RAIZ / "docs/provas-dos-pedidos.json"
TIPOS = ("trabalho", "rafael", "foto")
BATERIAS = {"reg": (reg.PROVAS, reg.SAIDA), "pdf": (pdf.PROVAS, pdf.SAIDA), "tel": (tel.TODAS, tel.SAIDA)}


def do_final(texto, pastas):
    """{pedido: provas} do provar_final.sh: pelo comentario da linha, ou pelo pedido citado no comeco do programa que ela chama"""
    r = {}
    for l in texto.splitlines():
        if m := re.match(r"\s*([\w|\[\]-]+)\) .*# (.*\bP\d.*)$", l):
            nomes = [n for n in m[1].split("|") if "[" not in n]
            for p in re.findall(r"\bP\d{1,3}\b", m[2]):
                r.setdefault(p, []).extend(nomes)
        for n, b in re.findall(r"\brj? ([a-z][\w-]+) (?:env [^p]*)?python3 [\"']?(?:\$\w+|\$HOME/[\w/-]+)/(\w+)\.py", l):
            f = next((x for d in pastas if (x := d / f"{b}.py").is_file()), None)
            for p in set(re.findall(r"\bP\d{1,3}\b", f.read_text(encoding="utf-8", errors="ignore")[:1500])) if f else ():
                r.setdefault(p, []).append(n)
    return r


def ligacoes():
    r = do_final((RAIZ / "ferramentas/provar_final.sh").read_text(encoding="utf-8"), (RAIZ / "ferramentas", reg.CORE))
    for pre, (provas, _) in BATERIAS.items():
        for n, v in provas.items():
            for p in re.findall(r"P\d+", v[0]):
                r.setdefault(p, []).append(f"{pre}:{n}")
    return r


def buracos(abertos, lig, extra):
    """abertos sem prova e sem motivo escrito"""
    return [p["id"] for p in abertos if not lig.get(p["id"]) and not extra.get(p["id"])]


def resultado(prova, copia, placar):
    pre, _, n = prova.rpartition(":")
    if pre:
        try:
            s = json.loads((BATERIAS[pre][1] / copia.resolve().name / "resultado.json").read_text()).get(n)
        except FileNotFoundError:
            s = None
        return "falta" if not s or s["jogo"] != pdf.impressao(copia) else str(s["saida"])
    f = next((x for d in (placar, placar / "leitura") if (x := d / f"{n}.saida").is_file()), None)
    return f.read_text().strip() if f else "falta"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--copia", type=Path)
    ap.add_argument("--placar", type=Path, default=Path.home() / ".cache/eet-final", help="pasta Q do provar_final.sh dessa copia")
    ap.add_argument("--tipo", choices=TIPOS)
    a = ap.parse_args(argv)
    ab = [p for p in json.loads((RAIZ / "memoria/PEDIDOS.json").read_text())["itens"] if p["estado"] not in ("pronto", "fora")]
    lig, extra = ligacoes(), json.loads(EXTRA.read_text(encoding="utf-8"))
    conta = dict.fromkeys((*TIPOS, "so prova"), 0)
    for p in ab:
        x, provas = extra.get(p["id"], {}), sorted({*lig.get(p["id"], []), *extra.get(p["id"], {}).get("provas", [])})
        tem = [t for t in TIPOS if x.get(t)]
        conta[tem[0] if tem else "so prova"] += 1
        if a.tipo and a.tipo not in tem:
            continue
        print(f"{p['id']} [{p['estado']}] {p['pedido'][:90]}")
        if provas:
            print("   provas:", " ".join(f"{n}={resultado(n, a.copia, a.placar)}" if a.copia else n for n in provas))
        for c in x.get("comandos", []):
            print("   le:", c)
        for t in tem:
            print(f"   {t}: {x[t]}")
    b = buracos(ab, lig, extra)
    print(f"\n{len(ab)} abertos; pelo que mais segura cada um:", ", ".join(f"{k} {n}" for k, n in conta.items()))
    print(f"sem prova e sem motivo: {len(b)}", *b)
    return int(bool(b))


if __name__ == "__main__":
    sys.exit(main())
