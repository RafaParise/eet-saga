#!/usr/bin/env python3
"""provar_descanso.py - o botão de descansar é recusado por causa do giro dos talentos (UVQGIRO)? numa CÓPIA (P234; pc-linux, 26/12/2026)

Em 26/12, na candidata, duas casas vazias responderam "Você não pode descansar agora" e na montagem anterior a mesma casa dormiu, com a área igual byte a byte.
Aqui, numa casa de Beregost, a equipe clica em descansar 30 vezes em instantes variados. "ligado" = o jogo como está; "parado" = o relógio UVQGIRO adiantado, para os blocos não rodarem.
Medido em 26/12: 5 recusas em 26 com ele e 4 em 26 sem ele: não é o giro. "semguia" = parado, e sem o bloco do guia (UVLUGAR): vindo de Candelária pelo
console, a área de lá segue carregada e as duas gravam a variável sem parar. "rua" = como quem joga: passa por Beregost e entra na casa, com tudo ligado.
Medido em 26/12: rua 0 recusas em 23; pelo console 14 em 76 (semguia 5 em 24, então também não é o guia). O jogador não vê isso: é da prova que chega pelo console.
Clique que dormiu anda 8 horas; o recusado não anda. A hora sai do log do jogo (SetGlobalTimer guarda a hora do momento).
Uso: ~/.cache/eet-vaga.sh python3 provar_descanso.py COPIA DESTINO [--casos ligado,parado,semguia,rua] [--so-comparar]      ~5 min por caso
Saída 0 = nenhuma recusa em nenhum caso; 1 = houve recusa; 2 = faltou clique medido
"""
import argparse
import re
import sys
import tempfile
from pathlib import Path

import provar_saidas as q
import roteiro_consertado as rc

p, E = q.p, q.E
CASA, VEZES, HORA = "BG3344", 22, 4500
INICIO, RUA = "bg2600", "BG3300"  # Candelária, onde o save começa; Beregost
CASOS = ("ligado", "parado", "semguia", "rua")
MUDO = """ACTION_FOR_EACH uv_a IN %s BEGIN
  COPY_EXISTING ~%%uv_a%%.bcs~ ~override~
    DECOMPILE_AND_PATCH BEGIN
      REPLACE_TEXTUALLY ~!Global("UVLUGAR","GLOBAL",[0-9]+)~ ~False()~
    END
END
"""


def fases(caso):
    out = [(1500, "if not uvC then uvC = C or CLUAConsole:new() end"), (3000, f"game:SelectAll() uvC:MoveToArea('{CASA}')"), (9000, "uvLog('chegou.')")]
    if caso == "rua":
        out.insert(1, (9000, f"game:SelectAll() uvC:MoveToArea('{RUA}')"))
    if caso in ("parado", "semguia"):
        out += [(1500, E('SetGlobalTimer("UVQGIRO","GLOBAL",9999999)'))]
    for i in range(VEZES):  # o intervalo muda 70 ms por vez, para o clique correr por todo o segundo do giro
        out += [(6000 + 70 * i, E(f'SetGlobalTimer("UVR{i:02d}","GLOBAL",1)')), (500, "e:GetActiveEngine():OnRestButtonClick()")]
    return out + [(9000, E(f'SetGlobalTimer("UVR{VEZES:02d}","GLOBAL",1)')), (2000, "uvLog('fim')")]


def passos(caso):
    """uma espera por fase: o foto_jogo.py encerra a partida se uma linha do log demora mais de 40 s (26/12, parou no 3º clique)"""
    n = len(fases(caso))
    return "log:UVREF.chegou[.] foto:casa " + " ".join(f"log:UVREF.fase.{i}[.]" + " foto:meio" * (i == n // 2) for i in range(4, n + 1)) + " log:UVREF.fim foto:fim"


def sem_guia(copia, areas):
    """{arquivo: bytes} dos roteiros com o bloco do guia desligado"""
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "mudo.tph"
        f.write_text(MUDO % " ".join(f"~{a}~" for a in areas))
        return {f"{n}.bcs": b for n, (b, _t) in rc.consertar(copia, f, areas).items()}


def ler(log):
    """[dormiu?] de cada clique medido, na ordem"""
    h = {int(i): int(v) for i, v in re.findall(r"m_sGlobalName=UVR(\d\d),m_nValue=(\d+)", log)}
    return [h[i + 1] - h[i] >= 7 * HORA for i in range(VEZES) if i in h and i + 1 in h]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--casos", default=",".join(CASOS))
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    if not o.copia.resolve().name.startswith("_prova"):
        ap.error("só em cópia _prova-*")
    casos = o.casos.split(",")
    for c in casos if not o.so_comparar else ():
        troca = sem_guia(o.copia, [CASA.lower(), INICIO]) if c == "semguia" else {}
        onde = {n: next(x for x in (o.copia / "override").iterdir() if x.name.lower() == n) for n in troca}
        velhos = {n: x.read_bytes() for n, x in onde.items()}
        try:
            for n, x in onde.items():
                x.write_bytes(troca[n])
            for z in p.rodar(o.copia.resolve(), o.destino, {c: fases(c)}, {c: passos(c)}, base={c: p.BASE}, juntos=1, extra=q.TELA, ganchos=p.CAPITULO).values():
                print(f"== {c}", *(y[:200] for y in z if y.startswith(("ERRO", "nao"))), sep="\n   ")
        finally:
            for n, x in onde.items():
                x.write_bytes(velhos[n])
    for c in casos:
        registro = o.destino / c / "jogo.log"
        if not registro.is_file():
            print(f"SEM PROVA: não há jogo.log em {registro.parent}")
            return 2
    r = {c: ler((o.destino / c / "jogo.log").read_text(encoding="utf-8", errors="replace")) for c in casos}
    for c, x in r.items():
        print(f"{c}: {len(x)} cliques medidos, {x.count(False)} recusados | {''.join('.' if y else 'R' for y in x)}")
    return 2 if any(len(x) < VEZES for x in r.values()) else int(any(False in x for x in r.values()))


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
