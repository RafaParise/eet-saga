#!/usr/bin/env python3
"""provar_guello.py - 1570, numa COPIA: mortos os 3 monstros da umbria da ID8003, o Guello agradece e da as botas? (pc-linux, 26/12/2026)

  antes    o jogo como esta (a conta pede 15 mortes, e so ha 3): Beorn_Quest tem de parar em 4
  depois   com o consertos_guello.tph (pede 3): Beorn_Quest chega a 6, e as Botas dos Esquecidos entram na mochila
A partida comeca com o Guello ja resgatado (Beorn_Quest 3), conversa com ele, mata os tres na ID8003, volta e conversa de novo.
Uso: ~/.cache/eet-vaga.sh python3 provar_guello.py COPIA DESTINO [--original JOGO] [--so-comparar]      2 partidas de ~3 min. OLHAR AS FOTOS.
Saida 0 = certo nos dois; 1 = errado; 2 = falta prova.
"""
import argparse
import sys
from pathlib import Path

import provar_escolha
import provar_kuldahar
import provar_saidas as q
import roteiro_consertado

p, E = q.p, q.E
CASOS, ROTEIROS, MORTOS = ("antes", "depois"), ("id8004", "ldguello"), "SPRITE_IS_DEAD8004_HULKS_DEAD"
LUA = """
local uvPrefere = {'Obrigado, Guello. Ficamos felizes', 'Sim, claro', 'Oh, nada.', 'Verei o que consigo'}  -- a que aceita o presente, e as que nao abrem a loja dele
function uvGuello()
  for _, b in ipairs(uvPrefere) do for i, c in ipairs(worldPlayerDialogChoices or {}) do if string.find(c.text, b, 1, true) then uvLog('escolhe ' .. b) worldScreen:OnDialogReplyClick(c.marker) return end end end
  uvSegue(true)
end
"""


def conversa(nome):
    """seis passos fecham qualquer das conversas dele. Dialogue() dado ao heroi nao abre nada (visto em jogo): quem puxa e ele, ja com uma conversa na conta"""
    return [(6000, q.eu("guello", "SetNumTimesTalkedTo(1)", "StartDialogNoSet(Player1)")), (2500, f"uvVe('{nome}')"), (300, f"uvLog('{nome}.')")] + [(2000, "uvGuello()")] * 6


def fases():
    perto = E("ActionOverride(Player1,JumpToPoint([1540.600]))")
    out = [(1500, "if not uvC then uvC = C or CLUAConsole:new() end"),
           (12000, " ".join(E(x) for x in ('SetGlobal("BEORN_QUEST","GLOBAL",3)', 'SetGlobal("SPRITE_IS_DEADSHIKATA","GLOBAL",1)', 'SetGlobal("SPRITE_IS_DEAD8008_SALAMANDERS","GLOBAL",12)')) + " uvC:MoveToArea('ID8004')"),
           (4000, perto), (2000, "game:SelectAll() game:CenterOnGroupLeader() uvLog('chegou')")]
    out += conversa("um") + conversa("dois") + [(5000, E("SaveGame(1)")), (500, "uvLog('salvo1')")]
    out += [(12000, "game:SelectAll() uvC:MoveToArea('ID8003')")] + [(1500, "uvGuello()")] * 10 + [(500, "uvLog('tarnelm')")]  # o velho Tarnelm puxa conversa na chegada, e conversa aberta para o jogo
    out += [(4000, provar_kuldahar.BATE)] * 3 + [(500, "uvLog('mortos')")]
    out += [(12000, "game:SelectAll() uvC:MoveToArea('ID8004')"), (4000, perto), (2000, "game:SelectAll() game:CenterOnGroupLeader() uvLog('voltou')")]
    return out + conversa("tres") + [(5000, E("SaveGame(1)")), (500, "uvLog('salvo2')"), (8000, "uvLog('fim')")]


PASSOS = ("log:UVREF.chegou foto:chegou log:UVREF.um[.] foto:um log:UVREF.dois[.] foto:dois log:UVREF.salvo1 log:UVREF.tarnelm foto:tarnelm log:UVREF.mortos foto:mortos "
          "log:UVREF.voltou foto:voltou log:UVREF.tres[.] foto:tres log:UVREF.salvo2 foto:fim saves:fim,0 log:UVREF.fim")


def ler(pasta):
    """(Beorn_Quest, mortos, tem as botas?) do ultimo save; None = nao ha"""
    g = max((x for x in pasta.rglob("*") if x.name.lower() == "baldur.gam"), key=lambda x: x.stat().st_mtime, default=None)
    if not g:
        return None
    d = g.read_bytes()
    v = {k.upper(): n for k, n in provar_escolha.globais(d).items()}
    return v.get("BEORN_QUEST", 0), v.get(MORTOS, 0), b"bootfor\0" in d.lower()


def julgar(r):
    """(saida, linhas); r = {caso: ler()}"""
    linhas = [f"{c}: " + ("falta o save" if r[c] is None else "Beorn_Quest {}, mortos {}, botas {}".format(*r[c])) for c in CASOS]
    if any(r[c] is None or r[c][1] != 3 for c in CASOS):
        return 2, linhas
    return int(not (r["antes"][0] == 4 and not r["antes"][2] and r["depois"][0] == 6 and r["depois"][2])), linhas


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--original", type=Path, default=Path.home() / "Jogos/_prova-helm", help="jogo sem o conserto, so lido")
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    copia = o.copia.resolve()
    if not copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    if not o.so_comparar:
        novo = roteiro_consertado.consertar(o.original, Path(__file__).with_name("consertos_guello.tph"), ROTEIROS)
        arqs = {n: q.achar(copia / "override", f"{n}.bcs") for n in ROTEIROS}
        antes = {n: f.read_bytes() for n, f in arqs.items()}
        magia = provar_kuldahar.golpe("comum")  # pega todo inimigo da area: os tres tem o mesmo nome, e a ordem pelo nome so acha o primeiro
        try:
            for n, b in magia.items():
                (copia / "override" / n).write_bytes(b)
            for c in CASOS:
                for n, f in arqs.items():
                    f.write_bytes(novo[n][0] if c == "depois" else antes[n])
                for z in p.rodar(copia, o.destino, {c: fases()}, {c: PASSOS}, base={c: p.BASE}, juntos=1, extra=q.TELA + LUA).values():
                    print(f"== {c}", *(y[:200] for y in z if y.startswith(("FALA", "ERRO", "nao", "escolhe"))), sep="\n   ")
        finally:
            for n in magia:
                (copia / "override" / n).unlink(missing_ok=True)
            for n, f in arqs.items():
                f.write_bytes(antes[n])
    saida, linhas = julgar({c: ler(o.destino / c / "fim") for c in CASOS})
    print(*linhas, sep="\n")
    print({0: "certo", 1: "ERRADO", 2: "SEM PROVA"}[saida])
    return saida


if __name__ == "__main__":
    sys.exit(main())
