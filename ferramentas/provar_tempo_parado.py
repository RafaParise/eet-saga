#!/usr/bin/env python3
"""Parar o Tempo acaba sempre? Partida de 3 contra 3, um caso por partida (P180, telemetria).

  python3 provar_tempo_parado.py ~/Jogos/_prova-X DESTINO [--casos so morre ...] [--so-comparar]

Na multidao de 90 (26/12), nas duas partes que tinham Parar o Tempo a equipe nao andou nem com a ordem repetida por 150 s, e recarregando andava.
Aqui se separa o que o jogador pode encontrar (o dono morre com o tempo parado; dois magos o lancam quase juntos) do que so a prova faz (o relogio
salta 9000 s). Em todo caso alguem recebe um feitico que vence, para ver se ele sai da ficha.

Saida 0 = em todo caso a equipe voltou a agir e nada vencido ficou; 1 = algum caso prendeu; 2 = sem prova: a partida nao acabou, ou um dos
controles falhou (sem o feitico a equipe tem de agir logo; com ele, tem de ficar parada).
"""
import argparse
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_cancoes as can  # noqa: E402
import provar_estresse_feiticos as ef  # noqa: E402
import provar_estresse_itens as pe  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E, GENTE, PARA = p.r.eval_, 3, "SPWI909"
LANCA = lambda q, s: f"uvA('ActionOverride(\"{q}\",ReallyForceSpellRES(\"{s}\",Myself))')"  # noqa: E731
SALTO = [(5000, E("AdvanceTime(9000)")), (5000, E("AdvanceTime(9000)"))]
MORRE = [(1000, E('ActionOverride("UVB000",Kill(Myself))'))]
# caso: (o feitico e lancado?, o que acontece com o tempo parado)
CASOS = {
    "sem": (False, []),
    "sem-salto": (False, SALTO),
    "so": (True, []),
    "salto": (True, SALTO),
    "morre": (True, MORRE),
    "dois": (True, [(1000, LANCA("UVB001", PARA))]),
    "morre-salto": (True, MORRE + SALTO),
}
# a ordem nao pode ter espera no meio: com SmallWait antes do SetGlobal ela sumiu 3 de 3 vezes, sem Parar o Tempo nenhum; direta, cumpriu 3 de 3 (sonda de 26/12, 12h51)
# a ordem se cumpre no lugar: andar dependia do caminho livre, e a 1a rodada (26/12, 12h13) reprovou o controle sem feitico, com dois colegas a 30 pontos do destino
AGE = '''uvA('ActionOverride("UVT1",ClearActions(Myself))') uvA('ActionOverride("UVT1",SetGlobal("UVAGIU","GLOBAL",1))')'''
LUA = f"""
uvVez = 0
function uvPoe(nome, x) uvA('SetGlobal("' .. nome .. '","GLOBAL",' .. x .. ')') end
function uvAge()  -- true = ainda nao cumpriu: a fase volta para a vez dela, por ate 150 s
  if uvLe('UVAGIU') > 0 then uvLog('agiu em ' .. uvVez) return false end
  if uvVez >= 50 then uvLog('nao agiu') return false end
  if uvVez % 8 == 0 then {AGE} end
  uvVez = uvVez + 1
  uvN, uvQ = uvN - 1, Infinity_GetClockTicks() + 3000
  return true
end
"""


def fases(caso):
    lanca, meio = CASOS[caso]
    salva = E("SaveGame(1)")
    fs = [(3000, "uvA('ClearActions(Player1)')"), (4000, LANCA("UVA001", "SPWI524") + " " + LANCA("UVT2", "SPWI524")), (1500, LANCA("UVA002", "SPPR950"))]
    fs += [(4000, LANCA("UVB000", PARA) if lanca else "")]
    fs += [(12000, AGE), (500, "uvLog('cedo ' .. uvLe('UVAGIU'))"), *meio]
    # 80 s: dois Parar o Tempo de 36 s, um depois do outro, ja teriam acabado; ai a ordem nova, e a uvAge insiste por 150 s
    fs += [(20000, "")] * 4 + [(500, "uvPoe('UVAGIU', 0)"), (3000, "if uvAge() then return end"), (5000, salva), (500, "uvLog('fim')")]
    return [(ms, pe.SOLTA + x) for ms, x in fs]


def julgar(caso, log, vencidos):
    """(sem prova?, [problema]) de uma partida"""
    cedo = re.search(r"UVREF cedo (\d+)", log)
    if not cedo or "UVREF fim" not in log or vencidos is None:
        return True, ["a partida nao chegou ao fim"]
    lancou, agiu_cedo = CASOS[caso][0], cedo[1] != "0"
    if lancou and agiu_cedo:
        return True, ["o tempo nao parou: a equipe agiu com o feitico no ar"]
    if not lancou and not agiu_cedo:
        return True, ["a equipe nao agiu nem sem o feitico"]
    ruim = [] if "UVREF agiu em" in log else ["a equipe nao cumpriu mais ordem nenhuma, repetida por 150 s"]
    return False, ruim + [f"{r or '(sem nome)'} efeito {op} vencido na ficha de {n}" for (r, op), n in sorted(vencidos.items())]


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path)
    a.add_argument("--base", type=Path, default=can.BASE)
    a.add_argument("--casos", nargs="+", choices=CASOS, default=list(CASOS))
    a.add_argument("--so-comparar", action="store_true")
    o = a.parse_args(argv)
    if not o.so_comparar:
        arquivos, partida = ef.montar(o.base, Leitor(o.copia), GENTE, random.Random(909)), o.destino / "partida"
        partida.mkdir(parents=True, exist_ok=True)
        for x in o.base.iterdir():
            (partida / x.name).write_bytes(arquivos.get(x.name) or x.read_bytes())
        casos = {c: fases(c) for c in o.casos}
        passos = {c: "log:UVREF.cedo foto:parado " + "log:UVREF.fim " * 8 + "saves:fim,1 foto:fim" for c in o.casos}
        p.rodar(o.copia, o.destino, casos, passos, base=partida, extra=LUA, juntos=1, prazo=600)
    saida = 0
    for c in o.casos:
        arq, d = o.destino / c / "jogo.log", o.destino / c / "fim"
        s = pe.novo_em(d, None) if d.is_dir() else None
        sem, ruim = julgar(c, arq.read_text(errors="replace") if arq.is_file() else "", ef.presos(ef.ler(s)) if s else None)
        print(f"{c:12}", "SEM PROVA:" if sem else "PRESO:" if ruim else "ok", "; ".join(ruim))
        saida = 2 if sem or saida == 2 else 1 if ruim or saida else 0
    return saida


if __name__ == "__main__":
    sys.exit(main())
