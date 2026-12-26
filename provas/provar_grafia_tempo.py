#!/usr/bin/env python3
"""provar_grafia_tempo.py COPIA DESTINO --base SAVE [--voltas 2] [--so-comparar] - P197: abrir o jogo, carregar o save e trocar de area, na MESMA copia, sem e com o grafia_override.py.
Cada volta joga uma partida com a grafia velha (--desfazer) e uma com a nova (--aplicar), alternando para o cache do disco nao dar vantagem a nenhum lado. Fica aplicado no fim.
Menu = relogio do jogo no primeiro desenho do menu; carregar = do ultimo desenho da tela Carregar ao primeiro da barra do jogo; area = o maior intervalo sem desenhar a barra depois do pedido.
Saida 0 = com a grafia nova nada ficou mais lento (folga de 10%); 1 = algo piorou; 2 = faltou medida.
"""
import argparse
import re
import sys
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
import folga  # noqa: E402
import grafia_override as g  # noqa: E402
import prova_rapida as p  # noqa: E402

AREAS = ["BG2300", "AR0700", "AR0406", "BG2600"]
EXTRA = r"""
uvM = { antes = 0, maior = 0 }
local entra = uvEntra
function uvEntra(onde)
  local t = Infinity_GetClockTicks()
  if onde == 'menu' and not uvM.menu then uvM.menu = t uvLog('medida menu ' .. t) end
  if onde == 'lista' then uvM.lista = t end
  return entra(onde)
end
function uvBarra()
  local t = Infinity_GetClockTicks()
  if uvM.lista and not uvM.carregou then uvM.carregou = true uvLog('medida carregar ' .. (t - uvM.lista)) end
  if t - uvM.antes > uvM.maior then uvM.maior = t - uvM.antes end
  uvM.antes = t
  return uvTick()
end
"""
LADOS = ("velha", "nova")


def fases():
    out = [(3000, "uvA('SetGlobal(\"UVP197\",\"GLOBAL\",1)')")]
    for a in AREAS:
        out += [(7000, f"uvM.maior = 0 uvC:MoveToArea('{a}')"), (500, f"uvLog('medida {a} ' .. uvM.maior)")]
    return out + [(500, "uvLog('acabou')")]


def ler(log):
    return {n: int(v) for n, v in re.findall(r"UVREF medida (\w+) (\d+)", log)}


def julgar(m):
    """(linhas da tabela, piorou, falta). m = {lado: [{medida: ms}]}"""
    linhas, ruim, falta = [], [], []
    for x in ["menu", "carregar", *AREAS]:
        v = {q: [d[x] for d in m[q] if x in d] for q in LADOS}
        if any(len(v[q]) < len(m[q]) or not v[q] for q in LADOS):
            falta.append(x)
            continue
        a, d = median(v["velha"]), median(v["nova"])
        linhas.append(f"| {x} | {a:.0f} | {d:.0f} | {(a - d) / a:.0%} | {v['velha']} | {v['nova']} |")
        if d > a * 1.1:
            ruim.append(x)
    return linhas, ruim, falta


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--voltas", type=int, default=2)
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    if not o.so_comparar:
        try:
            for v in range(o.voltas):
                for q, op in zip(LADOS, ("--desfazer", "--aplicar")):
                    if g.main([str(o.copia), op]):
                        return 2
                    n = f"{q}{v}"
                    folga.rodar(p, o.copia, o.destino, {n: fases()}, {n: "log:UVREF.medida.carregar log:UVREF.medida.BG2300 foto:area log:UVREF.acabou"}, base=o.base, ganchos={"name 'LEFT_SIDEBAR'": "uvBarra()"}, extra=EXTRA)
        finally:
            g.main([str(o.copia), "--aplicar"])
    logs = {q: [o.destino / f"{q}{v}/jogo.log" for v in range(o.voltas)] for q in LADOS}
    m = {q: [ler(f.read_text(errors="replace")) if f.is_file() else {} for f in x] for q, x in logs.items()}
    linhas, ruim, falta = julgar(m)
    print("| Medida (ms) | Grafia velha | Grafia nova | Ganho | Velha, cada volta | Nova, cada volta |\n|---|---|---|---|---|---|", *linhas, *(f"PIOROU: {x}" for x in ruim), *(f"FALTA: {x}" for x in falta), sep="\n")
    return 1 if ruim else 2 if falta else 0


if __name__ == "__main__":
    sys.exit(main())
