#!/usr/bin/env python3
"""comparar_versao_dele.py - P18: cada componente do BG:EE modificado do Rafael esta na versao final, ou tem o motivo escrito (so le).

O BG1 Unfinished Business entra no BG:EE de origem, antes do EET: vale o registro dessa origem, e as criaturas dele tem de existir no jogo final.
Uso: python3 ferramentas/comparar_versao_dele.py JOGO [--dele WEIDU.log] [--origem WEIDU.log] [--md docs/VERSAO-DELE.md]
Saida 1 = componente dele sumiu sem motivo.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
MOTIVOS = {("cdtweaks", 110): "troca de ícones: ele escolheu os clássicos (23/12/2026), do Nostalgia Pack",
           ("cdtweaks", 171): "troca de ícones: ele escolheu os clássicos (23/12/2026), do Nostalgia Pack",
           ("subrace", 200): "o mod Subrace saiu de propósito (P84, 24/12/2026): as sub-raças são as do univo_eet, dentro da tela de raça",
           ("cdtweaks", 190): "cores de escudo e capacete: conflita com o visual clássico do Nostalgia Pack, escolha dele"}
PROVA = {"bg1ub": ("ubmalkal", "ubquon", "ubshilo", "ubnimfur", "ubsvlast", "ubogma01")}  # criaturas que so o mod traz


def ler(texto):
    """{(mod, componente): nome} de um WeiDU.log"""
    out = {}
    for m in re.finditer(r"^~([^~]+)~ #\d+ #(\d+) // ?(.*)$", texto, re.M):
        mod = re.sub(r"^setup-|\.tp2$", "", m[1].lower().replace("\\", "/").split("/")[-1])
        out[mod, int(m[2])] = m[3].strip()
    return out


def julgar(dele, final, origem, tem_criatura):
    """[(mod, componente, nome, situacao, faltou)]"""
    out = []
    for (mod, n), nome in dele.items():
        if (mod, n) in final:
            s = ("instalado", False)
        elif (mod, n) in origem and all(map(tem_criatura, PROVA.get(mod, ()))):
            s = ("entrou no BG:EE de origem, antes do EET", False)
        elif (mod, n) in MOTIVOS:
            s = ("fora: " + MOTIVOS[mod, n], False)
        else:
            s = ("FALTA", True)
        out.append((mod, n, nome, *s))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--dele", type=Path, default=RAIZ / "Baldur's Gate Enhanced Edition/WeiDU.log")
    ap.add_argument("--origem", type=Path, default=Path.home() / "Jogos/EET/bgee-pt/WeiDU.log")
    ap.add_argument("--md", type=Path)
    a = ap.parse_args(argv)
    dele, final, origem = (ler(p.read_text(encoding="utf-8", errors="replace")) for p in (a.dele, a.jogo / "WeiDU.log", a.origem))
    cre = set(Leitor(a.jogo).nomes("cre"))
    linhas = julgar(dele, final, origem, cre.__contains__)
    if a.md:
        t = ["# A versão modificada do Rafael contra a versão final (P18)", "Gerado por `ferramentas/comparar_versao_dele.py`. Só leitura.", "",
             f"{len(dele)} componentes na dele; {len(final)} na final.", "", "| Mod | Comp. | Nome | Situação |", "|---|---|---|---|"]
        a.md.write_text("\n".join(t + [f"| {m} | {n} | {x.replace('|', '/')} | {s} |" for m, n, x, s, _ in linhas]) + "\n", encoding="utf-8")
    faltam = [x for x in linhas if x[4]]
    for x in faltam:
        print("FALTA", *x[:3])
    print(f"{len(linhas)} componentes dele: {len(linhas) - len(faltam)} presentes ou com motivo, {len(faltam)} sem")
    return int(bool(faltam) or not linhas)


if __name__ == "__main__":
    sys.exit(main())
