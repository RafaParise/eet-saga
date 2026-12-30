#!/usr/bin/env python3
"""provar_registro_primeiro.py - o registro_primeiro.d em partida: 12 conversas com cinco moradores do Baldur's Gate 1 poem 12 registros no diario (P306; parise-linux, 30/12/2026)

As conversas DE VERDADE do jogo (bart2, chilna, bandit, mtowba, pnashk), ditas pelo Minsc. A chilna da uma linha que o bart2 ja deu: ela tem de pular direto para a dela (P307).
O gerador compila sobre a copia; os .dlg entram so durante a prova e saem no fim. Depois das 12, mais 6 vezes com o bandit: ele tem de continuar respondendo.
Uso: ~/.cache/eet-vaga.sh python3 provar_registro_primeiro.py COPIA DESTINO [--como-hoje] [--so-comparar]      ~2 min; --como-hoje = sem o conserto, para ver que a prova reprova
Saida 0 = os 12 no diario e o bandit respondeu as 6; 1 = falta algum; 2 = sem prova
"""
import argparse
import re
import struct
import sys
from pathlib import Path

VEZES = (("BART2", 3), ("CHILNA", 1), ("BANDIT", 4), ("MTOWBA", 1), ("PNASHK", 3))
DEVE = {205815: "bart2", 226864: "bart2", 205816: "bart2", 226912: "chilna", 226859: "bandit", 226860: "bandit", 226861: "bandit", 226862: "bandit", 227282: "mtowba", 227367: "pnashk", 227368: "pnashk", 227369: "pnashk"}
MAIS = 6
FALA = """
uvVez, uvFim = 0, 0
function uvFala()
  local t = Infinity_GetClockTicks()
  if t - uvVez < 500 then return '' end
  uvVez = t
  local n = #worldPlayerDialogChoices
  if n == 0 then worldScreen:StepDialog() else worldScreen:OnDialogReplyClick(worldPlayerDialogChoices[n].marker) end
  uvFim = uvFim + 1
  uvLog('passo ' .. uvFim)
  return ''
end
"""


def cena(E):
    calada = " ".join(E(f'ActionOverride("MINSC",{a})') for a in ("SetNumTimesTalkedTo(1)", "MakeGlobalOverride()", *(f'ChangeAIScript("",{k})' for k in ("OVERRIDE", "CLASS", "RACE", "GENERAL", "DEFAULT"))))
    diz = lambda c: (3500, f"uvLog('diz {c.lower()}') " + E(f'ActionOverride("MINSC",StartDialogOverride("{c}",Player1))'))  # noqa: E731
    return [(800, "uvLog('comeca')"), (300, E('ActionOverride("imoen2",DestroySelf())') + " " + E('SetGlobal("TalkedToGorion","GLOBAL",1)')), (2500, E('ActionOverride(Player1,CreateCreature("MINSC4",[1010.730],0))')), (1500, calada),
            *(diz(c) for c, n in VEZES for _ in range(n)), (2500, E("SaveGame(1)")), (4500, "uvLog('salvou.')"), *(diz("BANDIT") for _ in range(MAIS)), (400, "uvLog('fim')")]


def diario(gam):
    """[numeros] das linhas do diario de um GAM"""
    n, o = struct.unpack_from("<II", gam, 0x4C)
    return [struct.unpack_from("<I", gam, o + 12 * i)[0] for i in range(n)]


def linhas_do_log(log):
    """as linhas UVREF na ordem, com as repetidas: o prova_rapida.rodar junta as iguais, e o bandit "respondeu 0 de 6" tendo respondido (30/12, 07h17)"""
    return re.findall(r"UVREF (.*)", log)


def julgar(antes, depois, linhas):
    novos = [x for x in depois if x in DEVE and x not in antes]
    falta = [x for x in DEVE if x not in depois]
    if any(x in antes for x in DEVE):
        return ["SEM PROVA: o save-base ja tem registro da lista"], 2
    k = next((i for i, x in enumerate(linhas) if x.startswith("salvou")), len(linhas))
    respondeu, espera = 0, False
    for x in linhas[k:]:
        if x.startswith("diz "):
            espera = True
        elif x.startswith("passo ") and espera:
            respondeu, espera = respondeu + 1, False
    out = [f"registros no diario: {len(set(novos))} de {len(DEVE)}" + (f"; faltam {', '.join(f'{x} ({DEVE[x]})' for x in falta)}" if falta else ""), f"depois das {sum(n for _, n in VEZES)}, o bandit respondeu {respondeu} de {MAIS}"]
    if len(novos) != len(set(novos)):
        out.append("ha registro em dobro no diario")
    return out, int(bool(falta) or respondeu != MAIS or len(novos) != len(set(novos)))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--como-hoje", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    import provar_talentos_dados as d
    from sondar_arma_de_longe import no_override, t
    if not a.so_comparar:
        a.destino.mkdir(parents=True, exist_ok=True)
        arq = {}
        if not a.como_hoje:
            import gerar_registro_primeiro as g
            novas, saida = g.compilar(a.copia, g.montar(a.copia)[0])
            if not novas:
                print("SEM PROVA: nao compilou", saida)
                return 2
            arq = {f"{n}.dlg": b for n, b in novas.items()}
        t.por_base(d, a.destino / "base")
        d.p.rodar(a.copia, a.destino, {"diz": cena(d.E)}, {"diz": "log:UVREF.salvou[.] " * 3 + "espera:2 foto:falou saves:depois,1 " + "log:UVREF.fim " * 2}, base=a.destino / "base", juntos=1,
                           ganchos={"name 'WORLD_DIALOG_CONFIRM'": "uvFala()"}, extra=FALA, postos=lambda: no_override(a.copia, arq), prazo=300)
    s = d.v.ultimo(a.destino / "diz/depois")
    if not s:
        print("SEM PROVA: a partida nao gravou o save")
        return 2
    texto, saida = julgar(diario(d.v.gam_de(a.destino / "base").read_bytes()), diario(d.v.gam_de(s).read_bytes()), linhas_do_log((a.destino / "diz/jogo.log").read_text(encoding="utf-8", errors="replace")))
    print(*texto, sep="\n")
    return saida


if __name__ == "__main__":
    sys.exit(main())
