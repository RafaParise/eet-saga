#!/usr/bin/env python3
"""provar_rendicao.py - P82/P174, numa COPIA: a rendicao de Ponte-forte (Dragonspear) jogada ate o fim. O relato publico: a cena congela e a partida acaba ali.

  revelado   Oloneiros reconhece o protagonista; na saida ele ataca e o Barghest o mata (cena bdcut25). E o caminho que congela: so a fala do Barghest devolve o controle
  anonimo    ninguem reconhece; o Barghest deixa a equipe passar
A cena comeca por bd_bridgefort_plot = 6, que e o que a conversa do Khalid poe. O relogio das fases mora na barra lateral, que some em cena: chegar ao "fim" prova que o controle voltou.
Uso: python3 provar_rendicao.py COPIA DESTINO [--casos A,B] [--so-comparar]      2 partidas juntas, ~3 min
Saida 0 = as duas saem; 1 = presa; 2 = sem prova (a rendicao nem comecou).
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_reforma as r  # noqa: E402

E, PLOT = r.eval_, "bd_bridgefort_plot"
LE = f"uvLog('%s ' .. uvLe('{PLOT}'))"
CASOS = {"revelado": 1, "anonimo": 0}  # a resposta no 1o menu: 1 = a primeira, 0 = a ultima; nos seguintes, sempre a primeira
FALA = r"""
local quando, menus = 0, 0
function uvFala()
  local t = Infinity_GetClockTicks()
  if t - quando < 700 then return '' end
  quando, uvDito = t, t  -- uvDito: as fases esperam a conversa acabar
  uvLog('conversa ' .. uvLe('bd_bridgefort_plot'))
  local n = #worldPlayerDialogChoices
  if n == 0 then worldScreen:StepDialog() return '' end
  menus = menus + 1
  worldScreen:OnDialogReplyClick(worldPlayerDialogChoices[(menus == 1 and uvPrimeira == 0) and n or 1].marker)
  return ''
end
"""


def fases(primeira):
    return [(1500, f"uvPrimeira = {primeira} if not uvC then uvC = C or CLUAConsole:new() end"), (9000, "uvC:MoveToArea('BD2000')"), (1500, E("ActionOverride(Player1,JumpToPoint([2990.1490]))")),
            (500, LE % "chegou"), (4000, "uvLog('rende') " + E(f'SetGlobal("{PLOT}","GLOBAL",6)')), (8000, LE % "aceita"),
            (12000, E("ActionOverride(Player1,JumpToPoint([3000.1990]))")), (12000, LE % "saida"), (4000, LE % "depois"), (500, "uvLog('fim')")]


def julgar(linhas, caso):
    v = [(a, int(n)) for a, _, n in (x.partition(" ") for x in linhas) if n.isdigit() and a in ("chegou", "conversa", "aceita", "saida", "depois")]
    vistos = {n for _, n in v}
    if "rende" not in linhas or not vistos & {10, 11, 12, 13}:
        return 2, f"SEM PROVA: a rendicao nao comecou {v}"
    if caso == "revelado" and 12 not in vistos and "fim" in linhas:
        return 2, f"SEM PROVA: o Oloneiros nao atacou {v}"
    if "fim" not in linhas:
        return 1, f"PRESA: o controle nao voltou {v}"
    fim = dict(v).get("depois")
    return (0, "a equipe sai e o jogo segue") if fim in (13, 15) else (1, f"PRESA: {PLOT} parou em {fim}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=p.BASE)
    ap.add_argument("--casos", default=",".join(CASOS))
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    casos = {k: n for k, n in CASOS.items() if k in a.casos.split(",")}
    if not a.so_comparar:
        p.rodar(a.copia.resolve(), a.destino, {k: fases(n) for k, n in casos.items()}, {k: "log:UVREF.fim " * 6 + "espera:1 foto:fim" for k in casos}, base=a.base, juntos=2, extra=FALA,
                ganchos={"name 'WORLD_DIALOG_CONFIRM'": "uvFala()", **p.CAPITULO})
    saidas = []
    for k in casos:
        log = a.destino / k / "jogo.log"
        linhas = [x.split("UVREF ", 1)[1].strip() for x in log.read_text(errors="replace").splitlines() if "UVREF " in x] if log.is_file() else []
        s, texto = julgar(linhas, k)
        print(f"{k:9} {texto}")
        saidas.append(s)
    return 1 if 1 in saidas else max(saidas, default=2)


if __name__ == "__main__":
    sys.exit(main())
