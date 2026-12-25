#!/usr/bin/env python3
"""componentes.py - todo mod instalado e CADA componente dele, escolhido [x] ou nao [ ], em texto (pedido do Rafael, 24/12/2026).

Os nomes vem do proprio instalador (weidu --list-components-json, na lingua instalada); o que esta escolhido vem do WeiDU.log.
O weidu roda numa COPIA do jogo: na versao final ele poderia gravar arquivo.
  python3 ferramentas/componentes.py JOGO COPIA            contagem por mod
  python3 ferramentas/componentes.py JOGO COPIA --aplicar  escreve docs/COMPONENTES-INSTALADOS.txt
Saida 1 = componente do WeiDU.log que nao apareceu na lista do instalador, ou instalador que nao respondeu.
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DOC = Path(__file__).resolve().parent.parent / "docs/COMPONENTES-INSTALADOS.txt"
RE_LOG = re.compile(r"^~([^~]+)~\s+#(\d+)\s+#(\d+)\s*//\s*(.*)")
PEDE_ASC = "pede arquivos que só o mod Ascension traz"
ICONES = "você escolheu os ícones clássicos do BG1 (Nostalgia Pack)"
# motivos registrados em instalar_mods.py e nos docs; o que nao esta aqui sai sem nota
MOTIVOS = {
    ("STRATAGEMS", 8180): "troca diálogos e a missão do Abazigal", ("STRATAGEMS", 8090): "confisca os itens da equipe",
    ("STRATAGEMS", 8130): "muda a regra de regeneração dos trolls", ("STRATAGEMS", 8085): PEDE_ASC,
    **{("STRATAGEMS", n): PEDE_ASC for n in range(6800, 6851)},
    ("STRATAGEMS", 1500): "o IWDification já traz", ("STRATAGEMS", 1510): "o IWDification já traz", ("STRATAGEMS", 1520): "o IWDification já traz",
    ("CDTWEAKS", 110): ICONES, ("CDTWEAKS", 170): ICONES, ("CDTWEAKS", 171): ICONES,
    ("CDTWEAKS", 190): "briga com o visual clássico do Nostalgia Pack",
    ("IWDIFICATION", 10): "o CDTweaks 70 já faz isto", ("IWDIFICATION", 20): "o CDTweaks 100 já faz isto",
    **{("HIDDENGAMEPLAYOPTIONS", n): "a #0 já instala todas as opções de uma vez" for n in range(1, 100)},
    ("IWDIFICATION", 160): "o CDTweaks 2391/2401, da sua versão, recusa entrar junto", ("IWDIFICATION", 170): "o CDTweaks 2391/2401, da sua versão, recusa entrar junto",
    ("IWD1_EET", 0): "só troca uma marca de texto", ("IWD1_EET", 2): "vozes em russo", ("IWD1_EET", 3): "vozes em russo",
    ("LEUI-BG1EE", 1): "põe ícones de magia e letra do BG2", ("LEUI-BG1EE", 2): "põe ícones de magia e letra do BG2",
    ("UNIVO_EET", 200): "o IWDification 60 já traz os machados de duas mãos",
    **{("IWD_EET_INTEGRATION", n): "muda XP e criaturas para quem joga o IWD sozinho" for n in range(110, 136)},
    ("BANTERPACK", 1): "repete o Banter Accelerator", ("BANTERPACK", 3): "repete o Banter Accelerator",
}


def texto(b):
    for cod in ("utf-8", "cp1252"):
        try:
            return b.decode(cod)
        except UnicodeDecodeError:
            pass
    return b.decode("latin-1")


def ler_log(b):
    """{TP2: {"lingua": n, "comps": {numero: nome}}} na ordem de instalacao"""
    out = {}
    for linha in b.splitlines():
        if m := RE_LOG.match(texto(linha)):
            x = out.setdefault(m[1].upper(), {"lingua": int(m[2]), "comps": {}})
            x["comps"][int(m[3])] = m[4]
    return out


def listar(copia, tp2, lingua, tmp):
    r = subprocess.run(["weidu", "--game", ".", "--log", str(Path(tmp) / (Path(tp2).stem + ".log")), "--list-components-json", str(tp2.relative_to(copia)), str(lingua)],
                       cwd=copia, capture_output=True, timeout=55, stdin=subprocess.DEVNULL)
    linha = next((x for x in r.stdout.splitlines() if x.startswith(b"[{")), None)
    return json.loads(texto(linha)) if linha else None


def montar(mod, info, lista):
    """(linhas, escolhidos, total, problemas)"""
    tem = info["comps"]
    problemas = [f"{mod} #{n} esta no log e nao na lista" for n in tem if n not in {c["number"] for c in lista}]
    sub = {c["subgroup"]: c["number"] for c in lista if c.get("subgroup") and c["number"] in tem}
    linhas, grupo = [], None
    for c in lista:
        g = " / ".join(c.get("group") or [])
        if g != grupo:
            grupo = g
            linhas += ["", f"  -- {g} --"] if g else [""]
        n, s = c["number"], c.get("subgroup")
        nome = f"{s} -> {c['name']}" if s else c["name"]
        nota = ""
        if n not in tem:
            nota = MOTIVOS.get((mod, n)) or (f"é uma alternativa da #{sub[s]}, que foi a escolhida" if s in sub else "")
        linhas.append(f"  [{'x' if n in tem else ' '}] #{n} {' '.join(nome.split())}" + (f"   <- {nota}" if nota else ""))
    return linhas, len(tem), len(lista), problemas


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("copia", type=Path)
    ap.add_argument("--aplicar", action="store_true")
    a = ap.parse_args(argv)
    if a.jogo.resolve() == a.copia.resolve():
        ap.error("COPIA tem de ser outra pasta")
    log = ler_log((a.jogo / "WeiDU.log").read_bytes())
    achados = {str(f.relative_to(a.copia)).upper(): f for f in a.copia.glob("*/*.[tT][pP]2")}
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(4) as ex:
        listas = dict(zip(log, ex.map(lambda t: listar(a.copia, achados[t], log[t]["lingua"], tmp) if t in achados else None, log)))
    corpo, resumo, ruim, soma = [], [], [], [0, 0]
    for tp2, info in log.items():
        mod = tp2.split("/")[0]
        if not listas[tp2]:
            ruim.append(f"{mod}: o instalador nao respondeu")
            continue
        linhas, s, t, p = montar(mod, info, listas[tp2])
        ruim += p
        soma = [soma[0] + s, soma[1] + t]
        resumo.append(f"  {mod:<24} {s:>3} de {t}")
        corpo += ["", "=" * 78, f"{mod}   ({s} escolhidos de {t})", "=" * 78, *linhas]
    n_log = sum(len(x["comps"]) for x in log.values())
    print(*resumo, f"{len(log)} mods, {soma[0]} escolhidos de {soma[1]} (WeiDU.log: {n_log})", *ruim, sep="\n")
    if a.aplicar and not ruim:
        DOC.write_text("\n".join([
            "TODOS OS MODS INSTALADOS E CADA OPÇÃO DELES", f"{len(log)} mods, {soma[0]} componentes escolhidos de {soma[1]}", "",
            "[x] = instalado    [ ] = não instalado    <- = o motivo, quando há um registrado",
            "Sem nota: não estava na sua versão antiga nem em pedido seu. Alguns só servem a outro jogo ou excluem um que já está.",
            "Mods UNIVO_*, VOZES_* e ITENS_IWD são nossos. Gerado por ferramentas/componentes.py: não editar à mão.", "", "RESUMO, na ordem de instalação", *resumo, *corpo, ""]))
        print("escrito:", DOC)
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
